"""Baseline tagger: keyword rules, no AI. The LLM has to beat this to be worth paying for."""
import re
import sqlite3

import pandas as pd

from config import DB, LOW_STAR_MAX, TAXONOMY

PART = r"\b(?:switch|switches|buttons?|controls?|settings|cord|attachments?|diffuser|nozzle|hose|bonnet|hood|filter)\b"
TROUBLE = (r"\b(?:hard|difficult|awkward|annoying|accidental\w*|flimsy|cheap\w*|poor\w*|short|tight|loose|stiff|small|problem|"
           r"(?:does|do|did|would|will|wo|is|are|was|ca)(?: not|n't|nnot)|too|never|only|issue|hate|dislike|wrong|bad\w*|falls?|unfortunately)\b")
NEAR = r"[^.!?]{0,60}?"

RULES = {
    "failure": [
        r"stop(ped|s)? (working|blowing|heating|producing|turning)", r"quit\b", r"\bdied\b", r"\bdead\b", r"\bbroken?\b",
        r"\bbreaks\b", r"(fell|falls|falling) apart", r"burn(ed|t|s)? (out|up)", r"\bcracked\b",
        r"(won'?t|wouldn'?t|would not|does ?n[o']t|will not|didn'?t) (even )?(turn|come|power) (back )?on",
        r"(only|just|barely) lasted", r"lasted (only|about|less|for|a|one|two|three|four|five|six|\d)",
        r"(didn'?t|did not|doesn'?t|does not) last", r"short(s|ed|ing)? out", r"no longer (works?|retract)",
        r"doesn'?t work( any ?more)?\b", r"defective", r"while it lasted", r"kaput", r"crapped out", r"malfunction"],
    "safety": [
        r"\bsmok(e|ed|ing|y)\b", r"\bspark(s|ed|ing)?\b", r"(caught|catch|on|started a|start a) fire", r"\bflames?\b",
        r"fire hazard", r"\bmelt(s|ed|ing)?\b", r"burn(ing|t)? (\w+ )?smell", r"smell\w* (like )?(\w+ )?burn",
        r"\bshock(ed)? me|electric(al)? shock", r"burn(ed|t|s)? my (hand|scalp|head|finger|skin|neck|face|ear)",
        r"explo(de|ded|sion)", r"blew up", r"dangerous"],
    "weak": [
        r"(not|n'?t) (\w+ ){0,3}(hot|warm|powerful|strong|power) ?(enough)?", r"(not|n'?t) (\w+ ){0,2}enough (heat|power|air)",
        r"\bweak\b", r"under ?powered", r"no power", r"(takes|took|taking) (\w+ ){0,3}(forever|longer|long time|so long|too long)",
        r"luke ?warm", r"low air ?flow", r"(not|n'?t) (\w+ ){0,3}(dry|dries) (\w+ ){0,4}(fast|quick|well)", r"(more|lacks?) power"],
    "too_hot": [
        r"(too|way too|very|extremely|incredibly|really) hot", r"over ?heat", r"shuts? (itself )?off", r"high is too high"],
    "noise": [r"\bloud(er|est)?\b", r"\bnois(e|y|ier)\b", r"high[- ]pitch", r"\bshrill\b"],
    "size_weight": [
        r"\bheav(y|ier)\b", r"\bbulky\b", r"too (big|large|small|long)", r"not (\w+ ){0,2}light ?weight",
        r"so (large|big)", r"larger than", r"bigger than"],
    # Many happy sentences mention a cord or a button, so a part only counts next to a problem word.
    "design": [
        rf"{PART}{NEAR}{TROUBLE}", rf"{TROUBLE}{NEAR}{PART}", r"poorly designed|bad design|design flaw",
        r"(falls?|fell|pops?|popping|comes?|came) (right )?off", r"off the wall"],
    "hair_result": [
        r"\bfrizz", r"\btangl", r"(damag\w+|fr(y|ied)|burn(ed|t|s)?|dr(y|ies) out|dried out) (my |your |her )?hair", r"hair (\w+ ){0,3}(damaged|dry and|limp|flat)"],
    "service_listing": [
        r"customer service", r"\bwarrant", r"\brefund", r"not (as )?(described|pictured|advertised)", r"\bdescription\b",
        r"wrong (item|color|product|one)", r"\bused (item|product|dryer)", r"previously used", r"counterfeit|\bfake\b",
        r"\bpackag", r"(it'?s|is|was|very) (pink|red|purple|green)", r"\bshipping\b"],
}
COMPILED = {tag: re.compile("|".join(patterns), re.I) for tag, patterns in RULES.items()}
# "never too loud", "no smoke": a negation just before the match cancels it.
NEGATION = re.compile(r"\b(no|not|never|without|isn'?t|wasn'?t|less|quieter than)\s+(\w+\s+){0,2}$", re.I)
NEGATABLE = {"safety", "too_hot", "noise", "size_weight"}


def tag_text(text):
    text = text.replace("\u2019", "'")
    tags = []
    for tag, pattern in COMPILED.items():
        for match in pattern.finditer(text):
            if tag in NEGATABLE and NEGATION.search(text[:match.start()]):
                continue
            tags.append(tag)
            break
    return tags


def main():
    with sqlite3.connect(DB) as con:
        df = pd.read_sql("SELECT review_id, headline, body FROM reviews WHERE star_rating <= ?",
                         con, params=[LOW_STAR_MAX])
        rows = [(r.review_id, tag, "rules") for r in df.itertuples()
                for tag in tag_text(f"{r.headline}. {r.body}")]
        tags = pd.DataFrame(rows, columns=["review_id", "tag", "source"])
        con.execute("CREATE TABLE IF NOT EXISTS tags (review_id TEXT, tag TEXT, source TEXT)")
        con.execute("DELETE FROM tags WHERE source = 'rules'")
        tags.to_sql("tags", con, if_exists="append", index=False)
    assert set(tags.tag) <= set(TAXONOMY)
    print(f"Rules: tagged {tags.review_id.nunique()} of {len(df)} low-star reviews")


if __name__ == "__main__":
    main()
