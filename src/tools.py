"""The tools the agent can use. Each works without any AI, so each can be tested alone."""
import json
import re
import sqlite3
import time

from config import DB, ROOT, TAXONOMY

QUEUE = ROOT / "data/human_review_queue.db"
ROW_LIMIT, SECONDS_LIMIT = 50, 5
READABLE = {"reviews", "tags"}

SCHEMA_TEXT = f"""Table reviews (one row per hair dryer review):
  review_id TEXT, product_parent INTEGER (one id per product), title TEXT (lower case product name), brand TEXT,
  star_rating INTEGER 1-5, helpful_votes INTEGER, verified INTEGER 0/1, vine INTEGER 0/1,
  headline TEXT, body TEXT, review_date TEXT 'YYYY-MM-DD' (2002 to August 2015)
Table tags (complaints found in reviews of 1 to 3 stars; a review can have several):
  review_id TEXT, tag TEXT, source TEXT ('rules' = keyword rules; always filter on source = 'rules')
Tags: {'; '.join(f'{k} = {v}' for k, v in TAXONOMY.items())}"""

TOOLS = [
    {"name": "run_sql",
     "description": "Run one read-only SQLite SELECT for counts, averages, rankings and trends. "
                    f"Returns at most {ROW_LIMIT} rows.\n{SCHEMA_TEXT}",
     "input_schema": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]}},
    {"name": "search_reviews",
     "description": "Full-text search over review text, best match first. Use it to find what customers said and to get "
                    "review ids to cite. Matching is by word, so include synonyms: 'sparks smoke fire burning'.",
     "input_schema": {"type": "object", "properties": {
         "words": {"type": "string"},
         "product_parent": {"type": "integer"},
         "max_stars": {"type": "integer", "minimum": 1, "maximum": 5},
         "verified_only": {"type": "boolean"},
         "limit": {"type": "integer", "minimum": 1, "maximum": 15}}, "required": ["words"]}},
    {"name": "check_verified",
     "description": "For one product and one complaint tag, compare the complaint rate in verified and unverified reviews, "
                    "and against all other products. Use it before calling any product worse than others.",
     "input_schema": {"type": "object", "properties": {
         "product_parent": {"type": "integer"}, "tag": {"type": "string", "enum": list(TAXONOMY)}},
         "required": ["product_parent", "tag"]}},
    {"name": "flag_for_human",
     "description": "Put reviews describing fire, smoke, sparks, shock or injury in a queue for a person to read. "
                    "Use it only for reviews you found with another tool, and only when the user asks for triage or flagging.",
     "input_schema": {"type": "object", "properties": {
         "review_ids": {"type": "array", "items": {"type": "string"}}, "reason": {"type": "string"}},
         "required": ["review_ids", "reason"]}},
    {"name": "submit_answer",
     "description": "Give the final answer. Always finish with this tool.",
     "input_schema": {"type": "object", "properties": {
         "answer": {"type": "string", "description": "A short, plain answer. Cite reviews as [REVIEW_ID]."},
         "citations": {"type": "array", "items": {"type": "string"}, "description": "Every review id cited in the answer."},
         "can_answer": {"type": "boolean", "description": "False if this data cannot answer the question."}},
         "required": ["answer", "citations", "can_answer"]}},
]


class ToolError(Exception):
    """A mistake the model can fix. The message is sent back to it."""


def build_index():
    """Create the full-text index (SQLite FTS5, ranked with BM25)."""
    with sqlite3.connect(DB) as con:
        con.execute("DROP TABLE IF EXISTS review_index")
        con.execute("CREATE VIRTUAL TABLE review_index USING fts5(review_id UNINDEXED, headline, body, tokenize='porter')")
        con.execute("INSERT INTO review_index SELECT review_id, headline, body FROM reviews")


def _allow(action, arg1, _arg2, _db, _trigger):
    if action in (sqlite3.SQLITE_SELECT, sqlite3.SQLITE_FUNCTION, getattr(sqlite3, "SQLITE_RECURSIVE", 33)):
        return sqlite3.SQLITE_OK
    if action == sqlite3.SQLITE_READ and (arg1 in READABLE or not arg1):
        return sqlite3.SQLITE_OK
    return sqlite3.SQLITE_DENY


def run_sql(query):
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    try:
        con.set_authorizer(_allow)          # only SELECT, only the two tables above
        deadline = time.monotonic() + SECONDS_LIMIT
        con.set_progress_handler(lambda: time.monotonic() > deadline, 10_000)
        cursor = con.execute(query)
        rows = cursor.fetchmany(ROW_LIMIT + 1)
        if cursor.description is None:
            raise ToolError("Only SELECT queries are allowed.")
        return {"columns": [c[0] for c in cursor.description], "rows": rows[:ROW_LIMIT],
                "more_rows_not_shown": len(rows) > ROW_LIMIT}
    except (sqlite3.Error, sqlite3.Warning) as error:
        raise ToolError(f"SQL error: {error}") from error
    finally:
        con.close()


def search_reviews(words, product_parent=None, max_stars=5, verified_only=False, limit=8):
    terms = re.findall(r"\w+", words)
    if not terms:
        raise ToolError("Give at least one word to search for.")
    sql = """SELECT r.review_id, r.product_parent, r.title, r.star_rating, r.verified, r.review_date, r.headline,
                    SUBSTR(r.body, 1, 500) AS body
             FROM review_index JOIN reviews r USING (review_id)
             WHERE review_index MATCH ? AND r.star_rating <= ?"""
    params = [" OR ".join(f'"{t}"' for t in terms), max_stars]
    if product_parent is not None:
        sql, params = sql + " AND r.product_parent = ?", params + [product_parent]
    if verified_only:
        sql += " AND r.verified = 1"
    with sqlite3.connect(DB) as con:
        con.row_factory = sqlite3.Row
        rows = con.execute(sql + " ORDER BY bm25(review_index) LIMIT ?", params + [max(1, min(int(limit), 15))]).fetchall()
    return {"reviews": [dict(r) for r in rows]}


def check_verified(product_parent, tag):
    if tag not in TAXONOMY:
        raise ToolError(f"Unknown tag. Use one of: {', '.join(TAXONOMY)}")
    with sqlite3.connect(DB) as con:
        rows = con.execute(
            """SELECT r.product_parent = ? AS this, r.verified, COUNT(*), SUM(EXISTS (SELECT 1 FROM tags t
                      WHERE t.review_id = r.review_id AND t.tag = ? AND t.source = 'rules'))
               FROM reviews r GROUP BY 1, 2""", [product_parent, tag]).fetchall()
    groups = {(this, verified): (n, k) for this, verified, n, k in rows}

    def rate(*keys):
        n, k = (sum(groups.get(key, (0, 0))[i] for key in keys) for i in (0, 1))
        return {"reviews": n, "mentions": k, "percent": round(100 * k / n, 1) if n else None}

    if not rate((1, 0), (1, 1))["reviews"]:
        raise ToolError(f"No product with product_parent {product_parent}.")
    return {"tag": tag,
            "this_product": {"all": rate((1, 0), (1, 1)), "verified": rate((1, 1)), "unverified": rate((1, 0))},
            "other_products": {"all": rate((0, 0), (0, 1)), "verified": rate((0, 1)), "unverified": rate((0, 0))}}


def flag_for_human(review_ids, reason):
    with sqlite3.connect(DB) as con:
        known = [i for i in dict.fromkeys(review_ids) if con.execute("SELECT 1 FROM reviews WHERE review_id = ?", [i]).fetchone()]
    if not known:
        raise ToolError("None of those review ids exist.")
    with sqlite3.connect(QUEUE) as con:
        con.execute("CREATE TABLE IF NOT EXISTS queue (review_id TEXT PRIMARY KEY, reason TEXT, status TEXT DEFAULT 'waiting')")
        con.executemany("INSERT OR IGNORE INTO queue (review_id, reason) VALUES (?, ?)", [(i, reason) for i in known])
    return {"flagged": known, "unknown_ids": [i for i in review_ids if i not in known]}


FUNCTIONS = {f.__name__: f for f in (run_sql, search_reviews, check_verified, flag_for_human)}


def call(name, arguments):
    """Run a tool. Returns (JSON text, is_error)."""
    try:
        if name not in FUNCTIONS:
            raise ToolError(f"There is no tool called {name}.")
        return json.dumps(FUNCTIONS[name](**arguments)), False
    except (ToolError, TypeError, ValueError, sqlite3.Error) as error:
        return str(error), True


if __name__ == "__main__":
    build_index()
    print("Built the search index")
