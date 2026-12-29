"""Two sets of low-star reviews, kept apart.

development: read while the keyword rules were being written. Use it to adjust rules and prompts.
held-out:    drawn at random from everything else. Use it only to score the taggers.
"""
import sqlite3

import pandas as pd

from config import DB, EVAL, LOW_STAR_MAX, SAMPLE_SIZE, TEST_SEED


def dev_ids():
    return set(pd.read_csv(EVAL / "dev_ids.csv").review_id)


def draw(which="test"):
    with sqlite3.connect(DB) as con:
        low = pd.read_sql("SELECT review_id, star_rating, headline, body FROM reviews "
                          "WHERE star_rating <= ? ORDER BY review_id", con, params=[LOW_STAR_MAX])
    seen = low.review_id.isin(dev_ids())
    if which == "dev":
        return low[seen].reset_index(drop=True)
    return low[~seen].sample(SAMPLE_SIZE, random_state=TEST_SEED).reset_index(drop=True)
