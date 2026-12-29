"""Download the raw file if needed, clean it, and load it into SQLite."""
import hashlib
import html
import re
import sqlite3
import ssl
import urllib.error
import urllib.request

import pandas as pd

from config import DATA_SHA256, DATA_URL, DB, RAW

BRANDS = ["andis", "conair", "revlon", "remington", "xtava", "elchim", "t3", "oster",
          "john frieda", "vidal sassoon", "babyliss", "turbo power", "salon sundry",
          "onei", "proversa", "jerdon", "sunbeam", "helen of troy", "hot tools", "chi", "solano"]


def download():
    if not RAW.exists():
        RAW.parent.mkdir(parents=True, exist_ok=True)
        print("Downloading raw data ...")
        try:
            data = urllib.request.urlopen(DATA_URL, timeout=60).read()
        except urllib.error.URLError as error:
            if not isinstance(error.reason, ssl.SSLCertVerificationError):
                raise
            # Python from python.org on a Mac has no certificates until you install them. certifi supplies a set.
            import certifi
            context = ssl.create_default_context(cafile=certifi.where())
            data = urllib.request.urlopen(DATA_URL, timeout=60, context=context).read()
        RAW.write_bytes(data)
    digest = hashlib.sha256(RAW.read_bytes()).hexdigest()
    if digest != DATA_SHA256:
        raise SystemExit(f"{RAW} is not the expected file. Delete it and run again.")


def clean_text(value):
    """Undo HTML: Amazon stored line breaks as <br /> and quotes as &#34;."""
    if pd.isna(value):
        return ""
    text = re.sub(r"<br\s*/?>", " ", str(value))
    text = html.unescape(text)
    text = re.sub(r"\[\[(VIDEOID|ASIN):[^\]]*\]\]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def brand_of(title):
    for brand in BRANDS:
        if re.search(rf"\b{re.escape(brand)}\b", title):
            return brand.title()
    return "Other"


def clean(raw):
    """Return (clean table, dict of row counts for the data-quality log)."""
    log = {"raw_rows": len(raw)}
    df = raw.drop_duplicates("review_id").copy()
    df["title"] = df["product_title"].map(clean_text).str.lower()

    # The source file is labelled "hair dryer" but holds other products too.
    is_dryer = df["title"].str.contains(r"dryer|drier|blow\s?dry", regex=True)
    log["dropped_not_a_dryer"] = int((~is_dryer).sum())
    df = df[is_dryer]

    df["headline"] = df["review_headline"].map(clean_text)
    df["body"] = df["review_body"].map(clean_text)
    # "Three Stars" is Amazon's placeholder headline, not the customer's words.
    df["headline"] = df["headline"].str.replace(
        r"^(One|Two|Three|Four|Five) Stars?$", "", regex=True)
    empty = (df["headline"] + df["body"]).str.len() == 0
    log["dropped_empty"] = int(empty.sum())
    df = df[~empty]

    df["review_date"] = pd.to_datetime(df["review_date"]).dt.strftime("%Y-%m-%d")
    df["brand"] = df["title"].map(brand_of)
    df["verified"] = (df["verified_purchase"].str.upper() == "Y").astype(int)
    df["vine"] = (df["vine"].str.upper() == "Y").astype(int)
    log["clean_rows"] = len(df)
    # customer_id is left out on purpose: nothing here needs it.
    cols = ["review_id", "product_parent", "title", "brand", "star_rating", "helpful_votes",
            "verified", "vine", "headline", "body", "review_date"]
    return df[cols], log


def main():
    download()
    df, log = clean(pd.read_csv(RAW, sep="\t"))
    with sqlite3.connect(DB) as con:
        df.to_sql("reviews", con, if_exists="replace", index=False)
        pd.DataFrame(log.items(), columns=["step", "rows"]).to_sql(
            "quality_log", con, if_exists="replace", index=False)
    print(log)


if __name__ == "__main__":
    main()
