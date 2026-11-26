import json
from datetime import datetime

import pandas as pd
import streamlit as st

from finance_tracker.exceptions import FinanceError, InsufficientFundsError
from finance_tracker.models import Budget, Expense, Income
from finance_tracker.reports import CSVReport, ExcelReport
from finance_tracker.storage import (
    load_budgets,
    load_transactions,
    save_budgets,
    save_transactions,
)

st.set_page_config(page_title="💰 Finance Tracker", page_icon="💰", layout="wide")

# Session state
if "transactions" not in st.session_state:
    st.session_state.transactions = load_transactions()
if "budgets" not in st.session_state:
    st.session_state.budgets = load_budgets()


def persist():
    save_transactions(st.session_state.transactions)
    save_budgets(st.session_state.budgets)


def totals(txs):
    inc = sum(t.amount for t in txs if isinstance(t, Income))
    exp = sum(t.amount for t in txs if isinstance(t, Expense))
    return inc, exp, inc - exp


tab1, tab2, tab3, tab4 = st.tabs(["➕ Add", "📋 View", "🎯 Budgets", "📤 Export"])

# TAB 1: Add
with tab1:
    st.header("Add a transaction")
    with st.form("add_form", clear_on_submit=True):
        c1, c2, c3 = st.columns(3)
        with c1:
            ttype = st.radio("Type", ["Expense", "Income"], horizontal=True)
        with c2:
            amount = st.number_input(
                "Amount (Rs.)", min_value=1.0, step=1.0, value=1000.0
            )
        with c3:
            category = st.text_input("Category", value="Food")
        note = st.text_input("Note (optional)")
        date = st.date_input("Date", value=datetime.now())
        submitted = st.form_submit_button("Add transaction", type="primary")

        if submitted:
            try:
                cls = Income if ttype == "Income" else Expense
                t = cls(amount, category, note, date.strftime("%Y-%m-%d"))

                # Always check for expenses
                if isinstance(t, Expense):
                    _, _, current_bal = totals(st.session_state.transactions)
                    if t.amount > current_bal:
                        raise InsufficientFundsError(
                            f"Expense Rs.{t.amount:,.2f} exceeds balance Rs.{current_bal:,.2f}"
                        )

                st.session_state.transactions.append(t)
                persist()
                st.success(f"Added: {t}")
            except FinanceError as e:
                st.error(f"❌ {e}")
            except Exception as e:
                st.error(f"Unexpected error: {e}")

# TAB 2: View
with tab2:
    st.header("Transactions")
    if not st.session_state.transactions:
        st.info("No transactions yet — add one in the ➕ Add tab.")
    else:
        c1, c2 = st.columns(2)
        with c1:
            all_cats = sorted({t.category for t in st.session_state.transactions})
            cat_filter = st.multiselect("Category", all_cats, default=all_cats)
        with c2:
            type_filter = st.selectbox("Type", ["All", "Income", "Expense"])

        filtered = [
            t
            for t in st.session_state.transactions
            if t.category in cat_filter
            and (type_filter == "All" or type(t).__name__ == type_filter)
        ]
        filtered.sort(key=lambda x: x.amount, reverse=True)

        if filtered:
            df = pd.DataFrame([t.to_dict() for t in filtered])
            st.dataframe(df, width="stretch", hide_index=True)

            st.subheader("Delete a transaction")
            ids = [t.id for t in filtered]
            del_id = st.selectbox("Transaction id", ids)
            if st.button("🗑️ Delete", type="secondary"):
                st.session_state.transactions = [
                    t for t in st.session_state.transactions if t.id != del_id
                ]
                persist()
                st.rerun()

            f_inc, f_exp, f_bal = totals(filtered)
            m1, m2, m3 = st.columns(3)
            m1.metric("Income", f"Rs.{f_inc:,.2f}")
            m2.metric("Expense", f"Rs.{f_exp:,.2f}")
            m3.metric("Net", f"Rs.{f_bal:,.2f}")
        else:
            st.warning("No transactions match the filters.")

# TAB 3: Budgets
with tab3:
    st.header("Budgets")
    with st.form("budget_form"):
        c1, c2 = st.columns(2)
        with c1:
            bcat = st.text_input("Category", value="Food")
        with c2:
            blimit = st.number_input(
                "Limit (Rs.)", min_value=100.0, step=100.0, value=20000.0
            )
        if st.form_submit_button("Save budget", type="primary"):
            try:
                existing = {b.category.lower(): b for b in st.session_state.budgets}
                if bcat.lower() in existing:
                    existing[bcat.lower()].limit = blimit
                    st.success(f"Updated budget for {bcat}")
                else:
                    st.session_state.budgets.append(Budget(bcat, blimit))
                    st.success(f"Added {Budget(bcat, blimit)}")
                persist()
            except FinanceError as e:
                st.error(f"❌ {e}")

    if st.session_state.budgets:
        rows, over = [], []
        for b in st.session_state.budgets:
            spent = sum(
                t.amount
                for t in st.session_state.transactions
                if isinstance(t, Expense) and t.category.lower() == b.category.lower()
            )
            rem = b.remaining(spent)
            pct = (spent / b.limit * 100) if b.limit else 0.0
            if rem < 0:
                over.append(b.category)
            rows.append(
                {
                    "Category": b.category,
                    "Limit": f"Rs.{b.limit:,.2f}",
                    "Spent": f"Rs.{spent:,.2f}",
                    "Remaining": f"Rs.{rem:,.2f}",
                    "% Used": f"{pct:.1f}%",
                    "Status": "✅" if rem >= 0 else "❌",
                }
            )
        st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)

        if over:
            st.warning(f"⚠️ Over budget on: {', '.join(over)}")
        else:
            st.success("All budgets on track!")
    else:
        st.info("No budgets yet.")

# TAB 4: Export
with tab4:
    st.header("Export")

    if st.session_state.transactions:
        c1, c2 = st.columns(2)
        with c1:
            csv_data = CSVReport().render(st.session_state.transactions)
            st.download_button(
                "⬇️ Download CSV",
                data=csv_data,
                file_name=f"transactions_{datetime.now():%Y%m%d}.csv",
                mime="text/csv",
                key="dl_csv",
            )
        with c2:
            xlsx_data = ExcelReport().render(st.session_state.transactions)
            st.download_button(
                "⬇️ Download Excel",
                data=xlsx_data,
                file_name=f"transactions_{datetime.now():%Y%m%d}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key="dl_xlsx",
            )
    else:
        st.info("Add a transaction first.")

    st.subheader("Raw JSON preview")
    st.code(
        json.dumps([t.to_dict() for t in st.session_state.transactions], indent=2),
        language="json",
    )

    st.divider()
    st.subheader("⚠️ Danger zone")
    confirm = st.checkbox("I understand this cannot be undone.", key="confirm_reset")
    if st.button("🗑️ Delete ALL data", type="secondary", disabled=not confirm):
        st.session_state.transactions = []
        st.session_state.budgets = []
        persist()
        st.success("All data deleted.")
        st.rerun()

# Sidebar
with st.sidebar:
    st.title("💰 Finance Tracker")
    inc, exp, bal = totals(st.session_state.transactions)
    st.metric("Balance", f"Rs.{bal:,.2f}")
    st.metric("Total Income", f"Rs.{inc:,.2f}")
    st.metric("Total Expenses", f"Rs.{exp:,.2f}")
    st.divider()
    st.caption(f"Transactions stored: {len(st.session_state.transactions)}")
