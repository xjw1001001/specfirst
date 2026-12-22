"""real-4, found while writing S-lab2 (2026-12-16): csr.judge refuses a proof kind it does
not know (ADR-032, amendment of 2026-12-16 by real-4).

csr.judge, called directly, classified a differing cell whose proof names a kind of none of
csr.PROOFS: a rule_choice entry with any proof held. load_exceptions refused such an entry
already, and a kit's entries reach the judge only through it, so no kit was affected. The
cell, its values and its texts are invented.
"""

from __future__ import annotations

from specfirst.machine import csr, grid

CELL = "cell:Out1/r3/c2"
MEAN = grid.Shown("m", "ard:A_M/M_mean/G_2", "X.X", "A_M")


def test_judge_refuses_a_proof_kind_it_does_not_know():
    found = csr.Comparison("Out1", "9-6.01", differing={CELL: ("1.2", "1.3")})
    entry = {"cell": CELL, "csr": "1.3", "class": "rule_choice", "decision": "custom:d",
             "proof": {"kind": "no_such_proof"}}
    csr.judge(found, [entry], {CELL: ("{m}", (MEAN,))}, {MEAN.ard: 1.25}, {"custom:d"})
    assert found.classified == {}
    assert found.problems and "no proof of a cell is called no_such_proof" in found.problems[0]
