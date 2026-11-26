from datetime import datetime

from finance_tracker.exceptions import InvalidAmountError


class Transaction:
    """Base class. Shared class attribute counts every instance."""

    count = 0

    def __init__(self, amount, category, note="", date=None):
        if not Transaction.validate_amount(amount):
            raise InvalidAmountError(
                f"Amount must be a positive number, got: {amount!r}"
            )
        self.amount = float(amount)
        self.category = str(category).strip().title() or "Uncategorized"
        self.note = str(note).strip() if note else ""
        self.date = date or datetime.now().strftime("%Y-%m-%d")
        self.id = Transaction.count
        Transaction.count += 1

    @staticmethod
    def validate_amount(x):
        try:
            return float(x) > 0
        except (TypeError, ValueError):
            return False

    # Method overriding
    def signed_amount(self):
        raise NotImplementedError

    def to_dict(self):
        return {
            "id": self.id,
            "type": type(self).__name__,
            "amount": self.amount,
            "category": self.category,
            "note": self.note,
            "date": self.date,
        }

    @classmethod
    def from_dict(cls, d):
        sub = Income if d.get("type") == "Income" else Expense
        obj = sub(d["amount"], d["category"], d.get("note", ""), d.get("date"))
        loaded_id = int(d.get("id", obj.id))
        obj.id = loaded_id
        if loaded_id >= Transaction.count:
            Transaction.count = loaded_id + 1
        return obj

    # Polymorphism
    def __str__(self):
        sign = "+" if self.signed_amount() > 0 else "-"
        return f"[{self.id}] {self.date} | {sign}Rs.{self.amount:,.2f} | {self.category} | {self.note}"

    def __repr__(self):
        return f"<{type(self).__name__} id={self.id} amount={self.amount}>"

    def __eq__(self, other):
        return isinstance(other, Transaction) and self.id == other.id

    def __hash__(self):
        return hash(self.id)

    def __lt__(self, other):
        return self.amount < other.amount

    def __add__(self, other):
        if isinstance(other, Transaction) and other.category == self.category:
            return type(self)(
                self.amount + other.amount,
                self.category,
                f"combined({self.note}, {other.note})",
                self.date,
            )
        raise TypeError(
            f"Cannot add transactions of different categories: "
            f"{self.category!r} vs {getattr(other, 'category', '?')!r}"
        )


class Income(Transaction):
    def signed_amount(self):
        return self.amount


class Expense(Transaction):
    def signed_amount(self):
        return -self.amount


class Budget:
    """Encapsulation: uses protected `_limit` + @property setter."""

    def __init__(self, category, limit):
        self.category = str(category).strip().title() or "Uncategorized"
        self._limit = 0.0
        self.limit = limit  # goes through setter

    @property
    def limit(self):
        return self._limit

    @limit.setter
    def limit(self, value):
        if not Transaction.validate_amount(value):
            raise InvalidAmountError(f"Budget limit must be positive, got: {value!r}")
        self._limit = float(value)

    def remaining(self, spent):
        return self._limit - spent

    def __str__(self):
        return f"Budget({self.category}: Rs.{self._limit:,.2f})"
