import csv
import io
from abc import ABC, abstractmethod

import pandas as pd
from openpyxl.styles import Font, PatternFill

COLUMNS = ["id", "type", "amount", "category", "note", "date"]


class Report(ABC):
    @property
    @abstractmethod
    def extension(self): ...

    @abstractmethod
    def render(self, transactions): ...


class CSVReport(Report):
    @property
    def extension(self):
        return ".csv"

    def render(self, transactions):
        buf = io.StringIO()
        w = csv.writer(buf)
        w.writerow(COLUMNS)
        for t in transactions:
            w.writerow([t.id, type(t).__name__, t.amount, t.category, t.note, t.date])
        return buf.getvalue()


class ExcelReport(Report):
    @property
    def extension(self):
        return ".xlsx"

    def render(self, transactions):
        df = (
            pd.DataFrame([t.to_dict() for t in transactions])
            if transactions
            else pd.DataFrame(columns=COLUMNS)
        )
        buf = io.BytesIO()
        with pd.ExcelWriter(buf, engine="openpyxl") as writer:
            df.to_excel(writer, index=False, sheet_name="Transactions")
            if not df.empty:
                summary = (
                    df.groupby(["category", "type"])["amount"]
                    .sum()
                    .reset_index()
                    .sort_values("amount", ascending=False)
                )
                summary.to_excel(writer, index=False, sheet_name="Summary")
            ws = writer.book["Transactions"]
            for cell in ws[1]:
                cell.fill = PatternFill("solid", fgColor="4472C4")
                cell.font = Font(color="FFFFFF", bold=True)
        buf.seek(0)
        return buf.getvalue()
