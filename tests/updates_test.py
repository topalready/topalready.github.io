"""Run: python tests/updates_test.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
from updates import changes, snapshot

A = {"est": "2028-01", "top": "", "blocks": [9, 11]}
D = "2027-01-02"
assert changes(A, A, D) == []
assert changes(A, {**A, "blocks": [10, 11]}, D) == [[D, "blocks", [9, 11], [10, 11]]]
assert changes(A, {**A, "est": "2028-04"}, D) == [[D, "est", "2028-01", "2028-04"]]
assert changes(A, {"est": "2028-01", "top": "2027", "blocks": [11, 11]}, D) == [[D, "top", "2027"]]
assert changes({**A, "top": "2027"}, {**A, "top": "2027", "est": "2029-01"}, D) == []
s = snapshot({"bto": [["X", 1, "2021-01", "2026-01", "2027-01", "", "", "1 2", "", None]], "condo": [["Y", "2023-01", "2027-01", "", None]], "hdb": {"X": [2, 2, 2026]}}, {"Condo:Y": {"est": "2026-06"}})
assert s["BTO:X"] == {"est": "2027-01", "top": "2026", "blocks": [2, 2]} and s["Condo:Y"]["est"] == "2026-06"
print("updates checks passed")
