"""Compare bank and ledger CSV transactions and export reconciliation results."""
from __future__ import annotations
import argparse
from pathlib import Path
import pandas as pd

REQUIRED = {"transaction_id", "reference", "date", "amount"}

def load_transactions(path: str | Path, source: str) -> pd.DataFrame:
    df = pd.read_csv(path, dtype={"transaction_id": "string", "reference": "string"})
    missing = REQUIRED - set(df.columns)
    if missing:
        raise ValueError(f"{source} file is missing required columns: {', '.join(sorted(missing))}")
    df["reference"] = df["reference"].fillna("").str.strip()
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce").round(2)
    if df["amount"].isna().any():
        raise ValueError(f"{source} file contains a blank or invalid amount.")
    if (df["reference"] == "").any():
        raise ValueError(f"{source} file contains a blank reference.")
    return df

def reconcile(bank: pd.DataFrame, ledger: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    bank_counts = bank["reference"].value_counts()
    ledger_counts = ledger["reference"].value_counts()
    all_refs = sorted(set(bank["reference"]) | set(ledger["reference"]))
    matched, exceptions = [], []
    for ref in all_refs:
        b = bank[bank.reference == ref]
        l = ledger[ledger.reference == ref]
        if len(b) > 1 or len(l) > 1:
            exceptions.append({"reference": ref, "issue": "DUPLICATE_REFERENCE",
                               "bank_amount": round(b.amount.sum(), 2),
                               "ledger_amount": round(l.amount.sum(), 2),
                               "details": f"Bank records: {len(b)}; ledger records: {len(l)}"})
        elif b.empty:
            exceptions.append({"reference": ref, "issue": "MISSING_FROM_BANK",
                               "bank_amount": 0.0, "ledger_amount": float(l.amount.iloc[0]),
                               "details": "Reference exists in ledger only"})
        elif l.empty:
            exceptions.append({"reference": ref, "issue": "MISSING_FROM_LEDGER",
                               "bank_amount": float(b.amount.iloc[0]), "ledger_amount": 0.0,
                               "details": "Reference exists in bank only"})
        elif round(float(b.amount.iloc[0]), 2) != round(float(l.amount.iloc[0]), 2):
            exceptions.append({"reference": ref, "issue": "AMOUNT_MISMATCH",
                               "bank_amount": float(b.amount.iloc[0]),
                               "ledger_amount": float(l.amount.iloc[0]),
                               "details": f"Difference: {round(float(b.amount.iloc[0] - l.amount.iloc[0]), 2):.2f}"})
        else:
            matched.append({"reference": ref, "bank_transaction_id": b.transaction_id.iloc[0],
                            "ledger_transaction_id": l.transaction_id.iloc[0],
                            "amount": float(b.amount.iloc[0]), "status": "MATCHED"})
    return pd.DataFrame(matched, columns=["reference","bank_transaction_id","ledger_transaction_id","amount","status"]), \
           pd.DataFrame(exceptions, columns=["reference","issue","bank_amount","ledger_amount","details"])

def run(bank_path: str, ledger_path: str, output_dir: str) -> dict:
    bank = load_transactions(bank_path, "Bank")
    ledger = load_transactions(ledger_path, "Ledger")
    matched, exceptions = reconcile(bank, ledger)
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    matched.to_csv(out / "matched_transactions.csv", index=False)
    exceptions.to_csv(out / "reconciliation_exceptions.csv", index=False)
    summary = {
        "bank_records": len(bank), "ledger_records": len(ledger),
        "matched_records": len(matched), "exception_records": len(exceptions),
        "bank_total": round(float(bank.amount.sum()), 2),
        "ledger_total": round(float(ledger.amount.sum()), 2),
        "bank_minus_ledger": round(float(bank.amount.sum() - ledger.amount.sum()), 2)
    }
    pd.DataFrame([summary]).to_csv(out / "reconciliation_summary.csv", index=False)
    return summary

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bank", default="data/bank_transactions.csv")
    parser.add_argument("--ledger", default="data/ledger_transactions.csv")
    parser.add_argument("--output", default="output")
    args = parser.parse_args()
    try:
        summary = run(args.bank, args.ledger, args.output)
    except (OSError, ValueError, pd.errors.ParserError) as exc:
        parser.error(str(exc))
    print("Reconciliation completed.")
    for key, value in summary.items():
        print(f"{key.replace('_', ' ').title()}: {value}")

if __name__ == "__main__":
    main()
