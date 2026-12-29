"""Run the SQL, then write the dashboard, the memo and CSVs for Tableau or Power BI."""
import argparse
import html
import re
import sqlite3

import pandas as pd

from config import DB, REPORTS, ROOT, TAXONOMY
from lifespan import months_to_failure

LABELS = {"failure": "Broke or stopped working", "safety": "Safety (smoke, sparks, burns)", "weak": "Weak heat or airflow",
          "too_hot": "Too hot or overheats", "noise": "Noise", "size_weight": "Size or weight",
          "design": "Controls, cord, attachments", "hair_result": "Hair result", "service_listing": "Service or listing"}
BUCKETS = [("Under 1 month", 0, 1), ("1 to under 3", 1, 3), ("3 to under 6", 3, 6), ("6 to under 12", 6, 12),
           ("12 to under 24", 12, 24), ("24 or more", 24, 999)]


def wilson(k, n, z=1.96):
    """95% interval for a share. Behaves well for small counts, unlike p +/- 2 SE."""
    p = k / n
    mid = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * ((p * (1 - p) + z * z / (4 * n)) / n) ** 0.5 / (1 + z * z / n)
    return max(0.0, mid - half), min(1.0, mid + half)


def queries():
    text = (ROOT / "sql/analysis.sql").read_text()
    return {name: body for name, body in re.findall(r"-- name: (\w+)\n(.*?)(?=-- name:|\Z)", text, re.S)}


def load(source):
    with sqlite3.connect(DB) as con:
        q = {name: pd.read_sql(sql, con, params={"source": source} if ":source" in sql else None)
             for name, sql in queries().items()}
        failed = pd.read_sql("SELECT r.headline, r.body FROM reviews r JOIN tags t USING (review_id) "
                             "WHERE t.tag = 'failure' AND t.source = ? AND r.star_rating <= 3", con, params=[source])
    months = pd.Series([months_to_failure(f"{r.headline}. {r.body}") for r in failed.itertuples()], dtype=float).dropna()
    q["months"], q["failure_reviews"] = months, len(failed)
    p = q["products"]
    p["name"] = [short(t) for t in p.title]
    for col in ("failure", "safety"):
        p[f"{col}_rate"] = p[f"{col}_n"] / p.reviews
        bounds = [wilson(k, n) for k, n in zip(p[f"{col}_n"], p.reviews)]
        p[f"{col}_low"], p[f"{col}_high"] = zip(*bounds)
    p["low_share"] = p.low_star / p.reviews
    return q


def short(title, limit=52):
    title = re.sub(r"\(r\)", "", title)
    if len(title) > limit:
        title = title[:limit].rsplit(" ", 1)[0].rstrip(",- ") + "…"
    return title.capitalize()


def facts(q):
    o, c, p, m = q["overview"].iloc[0], q["complaints"].set_index("tag"), q["products"], q["months"]
    top = p.sort_values("safety_rate", ascending=False).iloc[0]
    rest_n = int(p.reviews.sum() - top.reviews)
    rest = p[p.product_parent != top.product_parent]
    return {"o": o, "c": c, "top": top,
            "top_verified": top.safety_verified_n / top.verified, "top_unverified_share": 1 - top.safety_verified_n / top.safety_n,
            "rest_verified": rest.safety_verified_n.sum() / rest.verified.sum(),
            "rest_safety": (p.safety_n.sum() - top.safety_n) / rest_n,
            "timed": len(m), "under12": (m < 12).mean(), "under3": (m < 3).mean(), "median": m.median()}


def memo(q, source):
    f = facts(q)
    o, c, t = f["o"], f["c"], f["top"]
    ranked = c.index.tolist()
    note = ("Complaints were tagged by keyword rules, a baseline that makes mistakes. See `eval/results.md`."
            if source == "rules" else "Complaints were tagged by an LLM. See `eval/results.md` for its accuracy.")
    return f"""# Hair dryer reviews: what to fix first

**Recommendation:** put first-year reliability and electrical safety ahead of new features.

- **Base:** {o.reviews:,} Amazon hair dryer reviews, {o.first_date[:4]} to {o.last_date[:4]}. {o.low_star:,} of them ({o.low_star / o.reviews:.0%}) gave 1 to 3 stars.

## What the reviews show

1. **{LABELS[ranked[0]]}** and **{LABELS[ranked[1]].lower()}** are the two most common complaints, in {c.share.iloc[0]:.0%} and {c.share.iloc[1]:.0%} of low-star reviews. Reviews that mention failure average {c.avg_stars['failure']:.1f} stars, against {c.avg_stars['design']:.1f} for controls, cord and attachments.
2. **Failures come early.** {f['timed']} of {q['failure_reviews']} failure reviews say how long the dryer lasted. In {f['under12']:.0%} of those it was under 12 months, and in {f['under3']:.0%} under 3 months.
3. **Safety mentions are rarer but the most damaging.** They appear in {c.share['safety']:.0%} of low-star reviews, which average {c.avg_stars['safety']:.1f} stars, the lowest of any complaint.
4. **One product stands out, with a catch.** {t.safety_n} of {t.reviews} reviews ({t.safety_rate:.0%}, 95% interval {t.safety_low:.0%} to {t.safety_high:.0%}) of "{t['name']}" are low-star reviews that mention smoke, sparks, melting or burns. Across the other products with 100 or more reviews it is {f['rest_safety']:.1%}.
   **But check it before acting:** {f['top_unverified_share']:.0%} of those mentions come from reviews Amazon did not mark as verified purchases. Counting verified purchases only, the rate is {f['top_verified']:.1%} ({t.safety_verified_n} of {t.verified}), against {f['rest_verified']:.1%} for the others.

## What I would do

1. **Set a first-year failure target** and test switches, cords and heating first. Each comes up in roughly 15% of failure reviews.
2. **Flag every safety mention for a person to read** the day it is posted, and alert when a product's rate rises above its category.
3. **Fix the irritations that cost little:** switches that get bumped off and attachments that fall off.

## Limits

- People who write reviews are not a random sample of buyers, so these are shares of reviews, not failure rates.
- A review that mentions smoke is a customer's account, not a confirmed defect.
- The data ends in {o.last_date[:4]}. Use it to show the method, not to judge products on sale today.
- Few customers say when the dryer failed, and "a year" is often rounded.
- {note}
"""


CSS = """:root{color-scheme:light dark;--bg:#fff;--ink:#191919;--mute:#5f5f5f;--line:#dedede;--bar:#257de0;--soft:#f5f5f5}
@media(prefers-color-scheme:dark){:root{--bg:#191919;--ink:#efefef;--mute:#a8a8a8;--line:#3a3a3a;--bar:#338ced;--soft:#242424}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif}
main{max-width:960px;margin:auto;padding:2rem 1rem 4rem}h1{font-size:1.7rem;line-height:1.25;margin:0 0 .4rem}h2{font-size:1.2rem;margin:2.6rem 0 .2rem}
p{margin:.3rem 0;max-width:70ch}.note{color:var(--mute);font-size:.9rem}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:1rem;margin:1.6rem 0}.tile{border-top:1px solid var(--line);padding-top:.6rem}
.tile b{display:block;font-size:1.8rem;font-weight:600;line-height:1.2}.tile span{color:var(--mute);font-size:.9rem}
.row{display:grid;grid-template-columns:minmax(110px,260px) 1fr 104px;gap:.8rem;align-items:center;padding:.28rem 0;font-size:.93rem}
.row:hover{background:var(--soft)}.track{position:relative;height:16px}.bar{height:16px;background:var(--bar);border-radius:0 4px 4px 0}
.ci{position:absolute;top:7px;height:2px;background:var(--mute)}.dot{position:absolute;top:3px;width:10px;height:10px;margin-left:-5px;border-radius:50%;background:var(--bar)}
.val{font-variant-numeric:tabular-nums}.wrap{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:.9rem;margin-top:.6rem}
th,td{padding:.4rem .6rem;border-bottom:1px solid var(--line);text-align:right;font-variant-numeric:tabular-nums}th:first-child,td:first-child{text-align:left;min-width:220px}
th button{all:unset;cursor:pointer;font-weight:600}th button:focus-visible{outline:2px solid var(--bar)}
@media(max-width:560px){.row{grid-template-columns:110px 1fr 84px;gap:.5rem;font-size:.85rem}}"""

SORT = """document.querySelectorAll("th button").forEach((b,i)=>b.onclick=()=>{const t=b.closest("table"),h=b.closest("th"),
up=h.getAttribute("aria-sort")==="descending";t.querySelectorAll("th").forEach(x=>x.removeAttribute("aria-sort"));
h.setAttribute("aria-sort",up?"ascending":"descending");const v=r=>r.cells[i].dataset.v||r.cells[i].textContent,
c=(a,b)=>isNaN(v(a))?v(a).localeCompare(v(b)):v(a)-v(b);
const rows=[...t.tBodies[0].rows].sort((a,b)=>up?c(a,b):c(b,a));t.tBodies[0].append(...rows)})"""


def bars(items, digits=0):
    top = max(share for _, share, _ in items)
    return "".join(f'<div class="row" title="{html.escape(f"{label}: {n:,} reviews")}"><div>{html.escape(label)}</div>'
                   f'<div class="track"><div class="bar" style="width:{share / top:.1%}"></div></div>'
                   f'<div class="val">{share:.{digits}%} ({n:,})</div></div>' for label, share, n in items)


def dashboard(q, source):
    f, p, m = facts(q), q["products"], q["months"]
    o, c, t = f["o"], q["complaints"], f["top"]
    esc = html.escape
    tiles = [(f"{o.reviews:,}", "reviews analysed"), (f"{o.low_star / o.reviews:.0%}", "gave 1 to 3 stars"),
             (f"{f['under12']:.0%}", "of dated failures came in under 12 months"),
             (f"{f['c'].share['safety']:.0%}", "of low-star reviews mention a safety problem")]
    risky = p.sort_values("safety_rate", ascending=False).head(10)
    top = risky.safety_high.max()
    dots = "".join(
        f'<div class="row" title="{r.safety_n} of {r.reviews} reviews. 95% interval {r.safety_low:.1%} to {r.safety_high:.1%}">'
        f'<div>{esc(r.name_)}</div><div class="track"><div class="ci" style="left:{r.safety_low / top:.1%};width:{(r.safety_high - r.safety_low) / top:.1%}"></div>'
        f'<div class="dot" style="left:{r.safety_rate / top:.1%}"></div></div><div class="val">{r.safety_rate:.1%} ({r.safety_n})</div></div>'
        for r in risky.rename(columns={"name": "name_"}).itertuples())
    ages = [(label, ((m >= lo) & (m < hi)).mean(), int(((m >= lo) & (m < hi)).sum())) for label, lo, hi in BUCKETS]
    heads = ["Product", "Reviews", "Average stars", "1 to 3 stars", "Mentions failure", "Mentions safety"]
    rows = "".join(
        f'<tr><td>{esc(r.name_)}</td><td data-v="{r.reviews}">{r.reviews}</td><td>{r.avg_stars:.2f}</td>'
        f'<td data-v="{r.low_share}">{r.low_share:.0%}</td><td data-v="{r.failure_rate}">{r.failure_rate:.1%}</td>'
        f'<td data-v="{r.safety_rate}">{r.safety_rate:.1%}</td></tr>' for r in p.rename(columns={"name": "name_"}).itertuples())
    how = "keyword rules" if source == "rules" else "an LLM"
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Hair Dryer Review Analytics | Customer Complaint Intelligence</title><style>{CSS}</style></head><body><main>
<h1>Breaking early is the top complaint about hair dryers</h1>
<p>What {o.low_star:,} low-star Amazon reviews complain about, {o.first_date[:4]} to {o.last_date[:4]}. Tags come from {how}.</p>
<div class="tiles">{"".join(f'<div class="tile"><b>{a}</b><span>{b}</span></div>' for a, b in tiles)}</div>
<h2>Breaking leads, ahead of awkward controls and cords</h2>
<p class="note">Share of 1 to 3 star reviews that mention each problem. One review can mention several.</p>
{bars([(LABELS[r.tag], r.share, r.reviews) for r in c.itertuples()])}
<h2>Most dated failures happen in the first year</h2>
<p class="note">Months of use before failure, from the {f['timed']} of {q['failure_reviews']} failure reviews that say.</p>
{bars(ages)}
<h2>One product draws far more safety mentions, mostly in unverified reviews</h2>
<p class="note">Share of all the product's reviews that are low-star and mention smoke, sparks, melting or burns. Lines are 95% intervals. Ten highest of {len(p)} products with 100 or more reviews.</p>
{dots}
<p>For {esc(t["name"])}, {f["top_unverified_share"]:.0%} of these mentions are in reviews Amazon did not mark as verified purchases. Among verified purchases the rate is {f["top_verified"]:.1%} ({t.safety_verified_n} of {t.verified}), against {f["rest_verified"]:.1%} for the other products.</p>
<h2>All products with 100 or more reviews</h2><p class="note">Select a column heading to sort.</p>
<div class="wrap"><table><thead><tr>{"".join(f'<th scope="col"><button>{h}</button></th>' for h in heads)}</tr></thead><tbody>{rows}</tbody></table></div>
<h2>How to read this</h2>
<p>These are shares of reviews, not failure rates: people with a problem are more likely to write. A safety mention is a customer's account, not a confirmed defect. The data ends in {o.last_date[:4]}, so it says nothing about products on sale today.</p>
</main><script>{SORT}</script></body></html>"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", choices=["rules", "llm"], default="rules")
    source = parser.parse_args().source
    if source == "llm":
        with sqlite3.connect(DB) as con:
            has_cache = con.execute("SELECT 1 FROM sqlite_master WHERE name = 'llm_cache'").fetchone()
            tagged = con.execute("SELECT COUNT(*) FROM (SELECT version, COUNT(*) n FROM llm_cache GROUP BY version "
                                 "HAVING n >= 0.98 * (SELECT COUNT(*) FROM reviews WHERE star_rating <= 3))"
                                 ).fetchone()[0] if has_cache else 0
        if not tagged:
            raise SystemExit("Run `python src/tag_llm.py --all` first: the LLM has not tagged every low-star review.")
    q = load(source)
    REPORTS.mkdir(exist_ok=True)
    (REPORTS / "dashboard.html").write_text(dashboard(q, source), encoding="utf-8")
    (REPORTS / "memo.md").write_text(memo(q, source), encoding="utf-8")
    q["complaints"].to_csv(REPORTS / "complaints.csv", index=False)
    q["products"].drop(columns="title").to_csv(REPORTS / "products.csv", index=False)
    q["by_year"].to_csv(REPORTS / "by_year.csv", index=False)
    print(f"Wrote dashboard.html, memo.md and 3 CSVs to {REPORTS} using {source} tags")


if __name__ == "__main__":
    main()
