# Financial Reconciliation System

A Python portfolio project that compares bank transactions with an internal ledger, identifies matched and unmatched records, and produces reconciliation reports.

## Features
- Loads bank and ledger CSV files
- Matches transactions using reference and amount
- Flags amount mismatches and unmatched transactions
- Exports matched, exception, and summary CSV reports
- Includes sample data and automated tests

## Requirements
- Python 3.10+
- pip

## Run locally
```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
python src/reconcile.py
```

Reports are written to `output/`. You can supply different files:
```bash
python src/reconcile.py --bank data/bank_transactions.csv --ledger data/ledger_transactions.csv --output output
```

## Run tests
```bash
python -m unittest discover -s tests -v
```

## Data format
Both CSV files require `transaction_id`, `reference`, `date`, and `amount`. Amounts are decimal currency values. The sample data is synthetic and contains no personal or real customer information.

## Matching approach
The program groups records by reference. A record is considered matched when the reference occurs once in each source and the amounts agree to two decimal places. Duplicate references, amount differences, and missing records are reported as exceptions.

## Limitations
This is a demonstration project, not a production banking reconciliation platform. Production use would require access controls, audit logging, secure data handling, currency and timezone rules, and integration testing.
