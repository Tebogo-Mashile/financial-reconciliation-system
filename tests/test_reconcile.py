import sys
from pathlib import Path
import unittest
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from reconcile import reconcile

class ReconciliationTests(unittest.TestCase):
    def test_match_and_exceptions(self):
        bank = pd.DataFrame([
            {"transaction_id":"B1","reference":"A","date":"2026-01-01","amount":100.00},
            {"transaction_id":"B2","reference":"B","date":"2026-01-02","amount":50.00},
        ])
        ledger = pd.DataFrame([
            {"transaction_id":"L1","reference":"A","date":"2026-01-01","amount":100.00},
            {"transaction_id":"L2","reference":"B","date":"2026-01-02","amount":55.00},
            {"transaction_id":"L3","reference":"C","date":"2026-01-03","amount":20.00},
        ])
        matched, exceptions = reconcile(bank, ledger)
        self.assertEqual(len(matched), 1)
        self.assertEqual(set(exceptions.issue), {"AMOUNT_MISMATCH", "MISSING_FROM_BANK"})

if __name__ == "__main__":
    unittest.main()
