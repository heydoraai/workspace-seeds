# Personal Ledger

A simple command-line tool for tracking daily expenses.

## Usage

```bash
# Add a transaction
python main.py add 25.5 food -n "lunch"
python main.py add 100 transport -n "taxi"

# List all transactions
python main.py list

# Delete a transaction
python main.py delete 1
```

## Data Storage

All data is stored in `~/.ledger_data.json`.
