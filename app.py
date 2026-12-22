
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
    create_budget_table,
    set_budget,
    get_budget
)


# -----------------------------
# PAGE CONFIGURATION
# -----------------------------

st.set_page_config(
    page_title="Personal Expense Tracker",
    page_icon="💰",
    layout="wide"
)

# Create database tables
create_table()
create_budget_table()

st.title("💰 Personal Expense Tracker")
st.write("Manage your income and expenses easily.")

st.divider()


# -----------------------------
# SIDEBAR NAVIGATION
# -----------------------------

st.sidebar.title("Navigation")

page = st.sidebar.selectbox(
    "Select Page",
    [
        "Dashboard",
        "Add Transaction",
        "Transaction History",
        "Monthly Budget"
    ]
)


# -----------------------------
# CATEGORIES
# -----------------------------

categories = [
    "Food",
    "Travel",
    "Shopping",
    "Education",
    "Bills",
    "Health",
    "Salary",
    "Other"
]


# -----------------------------
# DASHBOARD
# -----------------------------

if page == "Dashboard":

    st.header("📊 Financial Dashboard")

    data = get_transactions()

    columns = [
        "ID", "Date", "Type",
        "Category", "Description", "Amount"
    ]

    df = pd.DataFrame(data, columns=columns)

    if not df.empty:

        income = df[
            df["Type"] == "Income"
        ]["Amount"].sum()

        expenses = df[
            df["Type"] == "Expense"
        ]["Amount"].sum()

        balance = income - expenses

        # Summary cards
        col1, col2, col3 = st.columns(3)

        col1.metric(
            "💰 Total Income",
            f"₹{income:,.2f}"
        )

        col2.metric(
            "💸 Total Expenses",
            f"₹{expenses:,.2f}"
        )

        col3.metric(
            "🏦 Remaining Balance",
            f"₹{balance:,.2f}"
        )

        st.divider()

        # Expense charts
        expense_df = df[
            df["Type"] == "Expense"
        ].copy()

        st.subheader("Expense Distribution")

        if not expense_df.empty:

            category_data = (
                expense_df.groupby("Category")["Amount"]
                .sum()
                .reset_index()
            )

            fig = px.pie(
                category_data,
                names="Category",
                values="Amount",
                hole=0.4,
                title="Category-wise Expenses"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            # Monthly expense analysis
            st.subheader("Monthly Expense Analysis")

            expense_df["Date"] = pd.to_datetime(
                expense_df["Date"]
            )

            expense_df["Month"] = (
                expense_df["Date"].dt.strftime("%Y-%m")
            )

            monthly_data = (
                expense_df.groupby("Month")["Amount"]
                .sum()
                .reset_index()
            )

            fig2 = px.bar(
                monthly_data,
                x="Month",
                y="Amount",
                title="Monthly Expenses",
                labels={
                    "Amount": "Expenses (₹)",
                    "Month": "Month"
                },
                text_auto=True
            )

            st.plotly_chart(
                fig2,
                use_container_width=True
            )

        else:

            st.info("No expenses available for charts.")

        # Recent transactions
        st.subheader("Recent Transactions")

        st.dataframe(
            df.head(5),
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info(
            "No transactions available. Start by adding one!"
        )


# -----------------------------
# ADD TRANSACTION
# -----------------------------

elif page == "Add Transaction":

    st.header("➕ Add New Transaction")

    with st.form("expense_form"):

        transaction_date = st.date_input(
            "Transaction Date",
            value=date.today()
        )

        transaction_type = st.selectbox(
            "Transaction Type",
            ["Expense", "Income"]
        )

        category = st.selectbox(
            "Category",
            categories
        )

        description = st.text_input(
            "Description"
        )

        amount = st.number_input(
            "Amount (₹)",
            min_value=0.01,
            step=10.0
        )

        submit = st.form_submit_button(
            "Save Transaction"
        )

        if submit:

            if not description.strip():

                st.error("Please enter a description.")

            else:

                add_transaction(
                    str(transaction_date),
                    transaction_type,
                    category,
                    description,
                    amount
                )

                st.success(
                    "Transaction saved successfully!"
                )

                st.rerun()


# -----------------------------
# TRANSACTION HISTORY
# -----------------------------

elif page == "Transaction History":

    st.header("📋 Transaction History")

    # Fetch transactions
    data = get_transactions()

    columns = [
        "ID",
        "Date",
        "Type",
        "Category",
        "Description",
        "Amount"
    ]

    df = pd.DataFrame(
        data,
        columns=columns
    )

    if not df.empty:

        df["Date"] = pd.to_datetime(df["Date"])

        # -----------------------------
        # TRANSACTION FILTERS
        # -----------------------------

        st.subheader("🔍 Filter Transactions")

        col1, col2 = st.columns(2)

        with col1:

            start_date = st.date_input(
                "Start Date",
                value=df["Date"].min().date(),
                key="start_date"
            )

        with col2:

            end_date = st.date_input(
                "End Date",
                value=df["Date"].max().date(),
                key="end_date"
            )

        selected_type = st.selectbox(
            "Transaction Type",
            ["All", "Income", "Expense"],
            key="filter_type"
        )

        available_categories = (
            ["All"] +
            sorted(df["Category"].unique().tolist())
        )

        selected_category = st.selectbox(
            "Select Category",
            available_categories,
            key="filter_category"
        )

        # Apply date filters
        if start_date > end_date:

            st.error(
                "Start Date cannot be after End Date."
            )

            filtered_df = df.iloc[0:0].copy()

        else:

            filtered_df = df[
                (df["Date"].dt.date >= start_date) &
                (df["Date"].dt.date <= end_date)
            ].copy()

        # Apply transaction type filter
        if selected_type != "All":

            filtered_df = filtered_df[
                filtered_df["Type"] == selected_type
            ]

        # Apply category filter
        if selected_category != "All":

            filtered_df = filtered_df[
                filtered_df["Category"] == selected_category
            ]

        # -----------------------------
        # DISPLAY FILTERED TRANSACTIONS
        # -----------------------------

        st.subheader("Filtered Transactions")

        st.dataframe(
            filtered_df,
            use_container_width=True,
            hide_index=True
        )

        st.write(
            f"Total transactions found: {len(filtered_df)}"
        )

        st.divider()

        # -----------------------------
        # EDIT TRANSACTION
        # -----------------------------

        st.subheader("✏️ Edit Transaction")

        if not filtered_df.empty:

            edit_ids = filtered_df["ID"].tolist()

            edit_id = st.selectbox(
                "Select ID to Edit",
                edit_ids,
                key="edit_id"
            )

            selected = filtered_df[
                filtered_df["ID"] == edit_id
            ].iloc[0]

            with st.form("edit_form"):

                edit_date = st.date_input(
                    "Date",
                    value=pd.to_datetime(
                        selected["Date"]
                    ).date(),
                    key="edit_date"
                )

                edit_type = st.selectbox(
                    "Type",
                    ["Expense", "Income"],
                    index=["Expense", "Income"].index(
                        selected["Type"]
                    ),
                    key="edit_type"
                )

                edit_category = st.selectbox(
                    "Category",
                    categories,
                    index=categories.index(
                        selected["Category"]
                    ),
                    key="edit_category"
                )

                edit_description = st.text_input(
                    "Description",
                    value=selected["Description"],
                    key="edit_description"
                )

                edit_amount = st.number_input(
                    "Amount",
                    min_value=0.01,
                    value=float(selected["Amount"]),
                    key="edit_amount"
                )

                update_button = st.form_submit_button(
                    "Update Transaction"
                )

                if update_button:

                    if not edit_description.strip():

                        st.error(
                            "Description cannot be empty."
                        )

                    else:

                        update_transaction(
                            int(edit_id),
                            str(edit_date),
                            edit_type,
                            edit_category,
                            edit_description,
                            edit_amount
                        )

                        st.success(
                            "Transaction updated successfully!"
                        )

                        st.rerun()

        else:

            st.info(
                "No matching transactions available to edit."
            )

        st.divider()

        # -----------------------------
        # DELETE TRANSACTION
        # -----------------------------

        st.subheader("🗑️ Delete Transaction")

        if not filtered_df.empty:

            delete_ids = filtered_df["ID"].tolist()

            delete_id = st.selectbox(
                "Select ID to Delete",
                delete_ids,
                key="delete_id"
            )

            if st.button("Delete Transaction"):

                delete_transaction(int(delete_id))

                st.success(
                    "Transaction deleted successfully!"
                )

                st.rerun()

        else:

            st.info(
                "No matching transactions available to delete."
            )

        st.divider()

        # -----------------------------
        # DOWNLOAD FILTERED CSV
        # -----------------------------

        st.subheader("📥 Export Transactions")

        csv_data = filtered_df.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            label="Download Transactions CSV",
            data=csv_data,
            file_name="expense_history.csv",
            mime="text/csv"
        )

    else:

        st.info(
            "No transactions available. Add your first transaction!"
        )


# -----------------------------
# MONTHLY BUDGET
# -----------------------------

elif page == "Monthly Budget":

    st.header("💰 Monthly Budget Management")

    # Select month
    selected_date = st.date_input(
        "Select Month",
        value=date.today(),
        key="budget_month"
    )

    month = selected_date.strftime("%Y-%m")

    # Get existing budget
    budget = get_budget(month)

    st.subheader("Set Your Monthly Budget")

    with st.form("budget_form"):

        new_budget = st.number_input(
            "Enter Budget Amount (₹)",
            min_value=0.0,
            value=float(budget),
            step=500.0
        )

        save_budget = st.form_submit_button(
            "Save Budget"
        )

        if save_budget:

            set_budget(month, new_budget)

            st.success(
                "Monthly budget saved successfully!"
            )

            st.rerun()

    st.divider()

    # Calculate monthly expenses
    data = get_transactions()

    columns = [
        "ID",
        "Date",
        "Type",
        "Category",
        "Description",
        "Amount"
    ]

    df = pd.DataFrame(
        data,
        columns=columns
    )

    if not df.empty:

        df["Date"] = pd.to_datetime(df["Date"])

        monthly_expenses = df[
            (df["Type"] == "Expense") &
            (df["Date"].dt.strftime("%Y-%m") == month)
        ]["Amount"].sum()

    else:

        monthly_expenses = 0

    # Calculate remaining budget
    remaining = budget - monthly_expenses

    # Display budget summary
    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Monthly Budget",
        f"₹{budget:,.2f}"
    )

    col2.metric(
        "Total Expenses",
        f"₹{monthly_expenses:,.2f}"
    )

    col3.metric(
        "Remaining Budget",
        f"₹{remaining:,.2f}"
    )

    # Budget progress
    if budget > 0:

        progress = min(
            monthly_expenses / budget,
            1.0
        )

        st.subheader("Budget Usage")

        st.progress(progress)

        st.write(
            f"You have used {progress * 100:.1f}% of your budget."
        )

        if monthly_expenses > budget:

            st.error(
                "⚠️ You have exceeded your monthly budget!"
            )

        else:

            st.success(
                "You are within your monthly budget!"
            )

    else:

        st.info(
            "Please set a monthly budget to track your spending."
        )
