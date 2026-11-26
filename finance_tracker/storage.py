import json
import os
from pathlib import Path

from finance_tracker.exceptions import CorruptFileError
from finance_tracker.models import Budget, Transaction

# Override with the FINANCE_DATA_DIR environment variable if needed.
DATA_DIR = Path(os.environ.get("FINANCE_DATA_DIR", "finance_data"))
TX_FILE = DATA_DIR / "transactions.json"
BUDGET_FILE = DATA_DIR / "budgets.json"


def save_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, default=str)


def load_json(path, default):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return default
    except json.JSONDecodeError as e:
        raise CorruptFileError(f"Corrupt JSON in {path}: {e}") from e


def save_transactions(transactions, path=None):
    save_json(path or TX_FILE, [t.to_dict() for t in transactions])


def load_transactions(path=None):
    raw = load_json(path or TX_FILE, [])
    return [Transaction.from_dict(d) for d in raw]


def save_budgets(budgets, path=None):
    save_json(
        path or BUDGET_FILE,
        [{"category": b.category, "limit": b.limit} for b in budgets],
    )


def load_budgets(path=None):
    raw = load_json(path or BUDGET_FILE, [])
    out = []
    for d in raw:
        try:
            out.append(Budget(d["category"], d["limit"]))
        except Exception:
            continue
    return out
