"""Spike: which weeks the mean NPI-X total score of the reference ADaM takes.

Usage: python npix_mean_spike.py <adam_dir>

SAP section 10.2.1 of CDISCPILOT01 asks for the mean of all available NPI-X total scores
between Weeks 4 and 24, inclusive, and the Define-XML describes the parameter NPTOTMN of
ADQSNPIX the same way. This script reads the public ADQSNPIX of R Consortium Pilot 7
(adqsnpix.parquet) and compares each of its mean records (NPTOTMN at AVISITN 98) with the
mean of the subject's flagged total scores (NPTOT, ANL01FL = Y) over two windows: Weeks 6
to 12, and Weeks 4 to 24.

Every one of the 214 mean records is the mean of Weeks 6 to 12, and 39 of them are also that
of Weeks 4 to 24. 21 more subjects have a score between Weeks 4 and 24 and no mean record.
SAP section 8.2 numbers the visits of Weeks 4 and 24 as 5 and 12, so the likely cause is a
filter of visit numbers put on week numbers; the data do not show the cause.

specfirst's own mean is ADNPIMN (kits/cdiscpilot01/gold/adam/adnpimn.yaml, ADR-053). Nothing
here comes from the CSR, and nothing is sent to anybody.
"""
import sys
from pathlib import Path

import polars as pl

EXPECTED = {
    "mean records": 214,
    "equal the mean of Weeks 6 to 12": 214,
    "equal the mean of Weeks 4 to 24": 39,
    "subjects with a score of Weeks 6 to 12 and no mean record": 0,
    "subjects with a score of Weeks 4 to 24 and no mean record": 21,
}
NEAR = 1e-9


def findings(adam_dir):
    """The counts of EXPECTED, from <adam_dir>/adqsnpix.parquet."""
    data = pl.read_parquet(Path(adam_dir) / "adqsnpix.parquet")
    records = data.filter((pl.col("PARAMCD") == "NPTOTMN") & (pl.col("AVISITN") == 98)).select(
        "USUBJID", record="AVAL")
    scores = data.filter((pl.col("PARAMCD") == "NPTOT") & (pl.col("ANL01FL") == "Y")
                         & pl.col("AVAL").is_not_null())
    found, missing = {"mean records": records.height}, {}
    for first, last in ((6, 12), (4, 24)):
        window = f"Weeks {first} to {last}"
        means = scores.filter(pl.col("AVISITN").is_between(first, last)).group_by("USUBJID").agg(
            mean=pl.col("AVAL").mean())
        both = records.join(means, on="USUBJID")
        found[f"equal the mean of {window}"] = both.filter(
            (pl.col("record") - pl.col("mean")).abs() < NEAR).height
        missing[f"subjects with a score of {window} and no mean record"] = means.join(
            records, on="USUBJID", how="anti").height
    return {**found, **missing}


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__.split("\n\n")[1])
    found = findings(sys.argv[1])
    for name, count in found.items():
        print(f"{count:4d}  {name}")
    if found != EXPECTED:
        sys.exit("not the counts this script states")


if __name__ == "__main__":
    main()
