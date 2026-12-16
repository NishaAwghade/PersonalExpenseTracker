
import streamlit as st
import pandas as pd
import plotly.express as px

from datetime import date

from database import (
    create_table,
    add_transaction,
    get_transactions,
    delete_transaction,
    update_transaction,
    set_budget,
    get_budget
)

st.set_page_config(
    page_title="Personal Expense Tracker",
    layout="wide"
)

create_table()

st.title("Personal Expense Tracker")
st.caption("Manage and monitor your personal finances.")

categories = [
    "Salary", "Food", "Travel", "Shopping",
    "Education", "Bills", "Healthcare",
    "Entertainment", "Other"
]

menu = st.sidebar.selectbox(
    "Navigation",
    [
        "Dashboard",
        "Add Transaction",
        "Transaction History",
        "Edit Transaction",
        "Monthly Budget"
    ]
)

df = get_transactions()


# DASHBOARD
if menu == "Dashboard":

    st.header("Financial Dashboard")

    if df.empty:
        st.info("No transactions available.")

    else:
        income = df.loc[df["type"] == "Income", "amount"].sum()
        expenses = df.loc[df["type"] == "Expense", "amount"].sum()
        balance = income - expenses

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Income", f"Rs. {income:,.2f}")
        col2.metric("Total Expenses", f"Rs. {expenses:,.2f}")
        col3.metric("Current Balance", f"Rs. {balance:,.2f}")

        expense_df = df[df["type"] == "Expense"]

        if not expense_df.empty:
            category_data = (
                expense_df.groupby("category")["amount"]
                .sum()
                .reset_index()
            )

            fig = px.pie(
                category_data,
                names="category",
                values="amount",
                title="Expenses by Category"
            )

            st.plotly_chart(fig, use_container_width=True)


# ADD TRANSACTION
elif menu == "Add Transaction":

    st.header("Add New Transaction")

    with st.form("transaction_form"):

        transaction_type = st.selectbox(
            "Transaction Type", ["Income", "Expense"]
        )

        amount = st.number_input(
            "Amount (Rs.)", min_value=0.0, step=100.0
        )

        category = st.selectbox("Category", categories)

        transaction_date = st.date_input(
            "Transaction Date", value=date.today()
        )

        description = st.text_input("Description")

        submitted = st.form_submit_button("Save Transaction")

        if submitted:

            if amount <= 0:
                st.error("Enter an amount greater than zero.")

            else:
                add_transaction(
                    transaction_type,
                    amount,
                    category,
                    transaction_date,
                    description
                )

                st.success("Transaction saved successfully.")
                st.rerun()


# TRANSACTION HISTORY
elif menu == "Transaction History":

    st.header("Transaction History")

    if df.empty:
        st.info("No transactions found.")

    else:
        col1, col2 = st.columns(2)

        selected_type = col1.selectbox(
            "Filter by Type", ["All", "Income", "Expense"]
        )

        selected_category = col2.selectbox(
            "Filter by Category", ["All"] + categories
        )

        filtered_df = df.copy()

        if selected_type != "All":
            filtered_df = filtered_df[
                filtered_df["type"] == selected_type
            ]

        if selected_category != "All":
            filtered_df = filtered_df[
                filtered_df["category"] == selected_category
            ]

        st.dataframe(
            filtered_df,
            use_container_width=True,
            hide_index=True
        )

        st.subheader("Delete Transaction")

        transaction_id = st.number_input(
            "Transaction ID", min_value=1, step=1
        )

        if st.button("Delete Transaction"):

            if transaction_id in df["id"].values:
                delete_transaction(int(transaction_id))
                st.success("Transaction deleted.")
                st.rerun()

            else:
                st.error("Transaction ID not found.")


# EDIT TRANSACTION
elif menu == "Edit Transaction":

    st.header("Edit Existing Transaction")

    if df.empty:
        st.info("No transactions available to edit.")

    else:
        transaction_id = st.selectbox(
            "Select Transaction ID", df["id"].tolist()
        )

        selected = df[df["id"] == transaction_id].iloc[0]

        with st.form("edit_form"):

            new_type = st.selectbox(
                "Transaction Type",
                ["Income", "Expense"],
                index=["Income", "Expense"].index(selected["type"])
            )

            new_amount = st.number_input(
                "Amount (Rs.)",
                min_value=0.0,
                value=float(selected["amount"]),
                step=100.0
            )

            new_category = st.selectbox(
                "Category",
                categories,
                index=categories.index(selected["category"])
            )

            new_date = st.date_input(
                "Date",
                value=date.fromisoformat(selected["date"])
            )

            new_description = st.text_input(
                "Description",
                value=str(selected["description"] or "")
            )

            update_button = st.form_submit_button("Update Transaction")

            if update_button:

                if new_amount <= 0:
                    st.error("Amount must be greater than zero.")

                else:
                    update_transaction(
                        int(transaction_id),
                        new_type,
                        new_amount,
                        new_category,
                        new_date,
                        new_description
                    )

                    st.success("Transaction updated successfully.")
                    st.rerun()


# MONTHLY BUDGET
elif menu == "Monthly Budget":

    st.header("Monthly Budget Management")

    selected_month = st.date_input(
        "Select Month",
        value=date.today().replace(day=1)
    )

    month_key = selected_month.strftime("%Y-%m")

    current_budget = get_budget(month_key)

    with st.form("budget_form"):

        budget_amount = st.number_input(
            "Monthly Budget (Rs.)",
            min_value=0.0,
            value=float(current_budget),
            step=500.0
        )

        save_budget = st.form_submit_button("Save Budget")

        if save_budget:

            if budget_amount > 0:
                set_budget(month_key, budget_amount)
                st.success("Monthly budget saved successfully.")
                st.rerun()

            else:
                st.error("Budget must be greater than zero.")

    month_expenses = df[
        (df["type"] == "Expense") &
        (df["date"].str.startswith(month_key))
    ]

    total_expenses = month_expenses["amount"].sum()

    st.subheader("Budget Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric("Monthly Budget", f"Rs. {current_budget:,.2f}")
    col2.metric("Total Spent", f"Rs. {total_expenses:,.2f}")

    remaining = current_budget - total_expenses

    col3.metric("Remaining Budget", f"Rs. {remaining:,.2f}")

    if current_budget > 0:

        progress = min(total_expenses / current_budget, 1.0)

        st.progress(progress)

        if total_expenses > current_budget:
            st.error("You have exceeded your monthly budget.")

        elif total_expenses == current_budget:
            st.warning("You have used your entire monthly budget.")

        else:
            st.success("You are within your monthly budget.")

    else:
        st.info("Set a monthly budget to start tracking your spending.")

    if not month_expenses.empty:

        st.subheader("Monthly Expense Details")

        st.dataframe(
            month_expenses,
            use_container_width=True,
            hide_index=True
        )
