"""Core ledger logic — JSON file storage."""

import json
import os
from datetime import date

DATA_FILE = os.path.expanduser("~/.ledger_data.json")


class Ledger:
    def __init__(self, path=DATA_FILE):
        self.path = path
        self._data = self._load()

    def _load(self):
        if os.path.exists(self.path):
            with open(self.path) as f:
                return json.load(f)
        return {"next_id": 1, "transactions": []}

    def _save(self):
        with open(self.path, "w") as f:
            json.dump(self._data, f, indent=2, ensure_ascii=False)

    def add(self, amount: float, category: str, note: str = ""):
        txn = {
            "id": self._data["next_id"],
            "date": date.today().isoformat(),
            "amount": amount,
            "category": category,
            "note": note,
        }
        self._data["transactions"].append(txn)
        self._data["next_id"] += 1
        self._save()
        return txn

    def delete(self, txn_id: int):
        self._data["transactions"] = [
            t for t in self._data["transactions"] if t["id"] != txn_id
        ]
        self._save()

    def all(self):
        return self._data["transactions"]
