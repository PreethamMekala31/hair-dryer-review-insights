"""Read how long a dryer lasted out of the review text ("died after 8 months")."""
import re

WORDS = dict(zip("one two three four five six seven eight nine ten eleven twelve".split(), range(1, 13)))
WORDS.update({"a": 1, "an": 1, "couple": 2, "few": 3, "several": 4})
UNIT = {"day": 1 / 30.4, "week": 7 / 30.4, "month": 1, "year": 12, "yr": 12}

NUMBER = r"(?P<n>\d{1,2}(?:\.5)?|" + "|".join(WORDS) + r")"
DURATION = rf"(?:a )?{NUMBER}(?: of)?(?:[ -](?P<half>and a half|1/2))?[ -](?:short )?(?P<unit>day|week|month|year|yr)s?\b"
FAIL = (r"(?:died|dead|broke|broken|quit|stopp?ed|stops|failed|burn(?:ed|t) (?:out|up)|kaput|gave out|fell apart|"
        r"crapped out|smok\w+|spark\w*|(?:wouldn't|won't|doesn't|didn't) (?:even )?(?:turn on|work))")
GAP = r"(?:(?![.!?]).){0,45}?"
PATTERNS = [re.compile(p, re.I) for p in (
    rf"\blast(?:ed|s)? (?:me )?(?:for )?(?:only |just |about |maybe |less than |barely |exactly |over |under |almost ){{0,2}}{DURATION}",
    rf"\b{FAIL}\b{GAP}\b(?:after|within|in|at)(?: only| just| about| less than| under| over| almost| barely| the| exactly){{0,2}} {DURATION}",
    rf"\b(?:after|within|in)(?: only| just| about| less than| under| over| almost| barely| exactly){{0,2}} {DURATION}{GAP}\b{FAIL}\b",
    rf"\b{DURATION} (?:later|after (?:i |we )?(?:purchas|buy|bought)\w*){GAP}\b{FAIL}\b",
    rf"\b{FAIL}\b(?: working)? {DURATION} later",
)]


# The customer is often comparing with an older dryer ("my last one lasted 10 years").
OTHER_DRYER = re.compile(r"\b(old|older|previous(ly)?|used to|my last|before this|other|former|usually|expect\w*|should|years ago)\b", re.I)


def months_to_failure(text):
    """Months until failure as stated by the customer, or None. Capped at 10 years."""
    text = text.replace("\u2019", "'")
    for pattern in PATTERNS:
        for match in pattern.finditer(text):
            before = re.split(r"[.!?]", text[max(0, match.start() - 60):match.start()])[-1]
            if OTHER_DRYER.search(before + match.group()):
                continue
            raw = match["n"].lower()
            number = WORDS.get(raw) or float(raw)
            months = (number + (0.5 if match["half"] else 0)) * UNIT[match["unit"].lower()]
            return months if 0 < months <= 120 else None
    return None
