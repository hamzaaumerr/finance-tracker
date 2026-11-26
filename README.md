# 💰 Finance Tracker

A personal finance tracker built with **Python** and **Streamlit**. Track income and expenses, set category budgets and export your data to CSV or Excel.

### 🔗 Live demo: [https://finance-tracker-python.streamlit.app/](https://finance-tracker-python.streamlit.app/)

## Features

- Add income and expense transactions with category, note and date
- Insufficient-funds protection (an expense cannot exceed your balance)
- Filter and sort transactions, delete individual entries
- Per-category budgets with spent / remaining / over-budget warnings
- Export to CSV or Excel (with a summary sheet)
- Data persisted as JSON

## OOP concepts demonstrated

| Concept | Where |
|---|---|
| Inheritance | `Income` / `Expense` extend `Transaction` |
| Polymorphism | `signed_amount()` and `__str__` behave per subclass |
| Encapsulation | `Budget._limit` with a validated `@property` setter |
| Abstraction | `Report` ABC with `CSVReport` / `ExcelReport` |
| Custom exceptions | `FinanceError` hierarchy |
| Operator overloading | `__add__`, `__eq__`, `__lt__` on `Transaction` |

## Project structure

```
finance-tracker/
├── app.py                  # Streamlit UI (entry point)
├── finance_tracker/
│   ├── exceptions.py       # custom exceptions
│   ├── models.py           # Transaction, Income, Expense, Budget
│   ├── reports.py          # CSV / Excel report classes
│   └── storage.py          # JSON persistence
└── requirements.txt
```

## Run locally

```bash
git clone https://github.com/hamzaaumerr/finance-tracker.git
cd finance-tracker

python -m venv .venv
.venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

Open http://localhost:8501.

## Note on data storage

Data is saved to `finance_data/*.json` on the machine running the app. On the hosted demo, storage is temporary and shared by all visitors, and it resets when the app restarts. **Do not enter real financial data in the public demo.**