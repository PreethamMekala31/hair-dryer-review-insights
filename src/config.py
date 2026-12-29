"""Paths and the complaint taxonomy, shared by every step."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data/raw/hair_dryer.tsv"
DB = ROOT / "data/reviews.db"
EVAL = ROOT / "eval"
REPORTS = ROOT / "reports"

DATA_URL = ("https://raw.githubusercontent.com/skuldYi/2020MCM/master/"
            "2020_Weekend2_Problems/Problem_C_Data/hair_dryer.tsv")
DATA_SHA256 = "aae9b20df9839a30b0fe7731bf92353b127a9e9b563dde7650ed2526ecaa99c2"

LOW_STAR_MAX = 3      # 1-3 star reviews are the ones we mine for complaints
SAMPLE_SIZE = 200     # held-out reviews used to score the taggers
TEST_SEED = 2027

# A review can have several tags. An empty list means "no product complaint".
TAXONOMY = {
    "failure": "The dryer or a part of it stopped working, broke or fell apart after purchase, or arrived dead.",
    "safety": "Smoke, sparks, fire, melting, a burning smell, electric shock, or a person was burned.",
    "weak": "Not enough heat or airflow, or drying takes too long.",
    "too_hot": "Runs too hot to use comfortably, or overheats and cuts out.",
    "noise": "Too loud, or an unpleasant sound.",
    "size_weight": "Too heavy, too big, too small or awkward to hold because of its size or weight.",
    "design": "Buttons, switches, cord, plug, attachments, mount or stand are badly designed or do not fit. Not for parts that broke.",
    "hair_result": "Leaves hair frizzy, tangled, dry, damaged or badly styled.",
    "service_listing": "Wrong or used item, misleading listing, shipping, returns, warranty or customer service.",
}
