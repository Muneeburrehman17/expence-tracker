import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime, date
import json
import os

# File to store expenses
EXPENSES_FILE = "expenses.json"

def load_expenses():
    if os.path.exists(EXPENSES_FILE):
        with open(EXPENSES_FILE, 'r') as f:
            return json.load(f)
    return []

def save_expenses(expenses):
    with open(EXPENSES_FILE, 'w') as f:
        json.dump(expenses, f, indent=2)

def main():
    st.set_page_config(page_title="Expense Tracker", page_icon="💰", layout="wide")
    
    st.title("💰 Expense Tracker")
    st.markdown("---")
    
    # Load expenses
    expenses = load_expenses()
    
    # Sidebar for adding expenses
    with st.sidebar:
        st.header("Add New Expense")
        
        with st.form("expense_form"):
            amount = st.number_input("Amount (₹)", min_value=0.01, step=0.01)
            category = st.selectbox("Category", 
                ["Food", "Transportation", "Shopping", "Bills", "Entertainment", "Health", "Other"])
            description = st.text_input("Description")
            expense_date = st.date_input("Date", value=date.today())
            
            if st.form_submit_button("Add Expense"):
                new_expense = {
                    "amount": amount,
                    "category": category,
                    "description": description,
                    "date": expense_date.strftime("%Y-%m-%d"),
                    "timestamp": datetime.now().isoformat()
                }
                expenses.append(new_expense)
                save_expenses(expenses)
                st.success("Expense added successfully!")
                st.rerun()
    
    # Main content
    if not expenses:
        st.info("No expenses recorded yet. Add your first expense using the sidebar!")
        return
    
    # Convert to DataFrame
    df = pd.DataFrame(expenses)
    df['date'] = pd.to_datetime(df['date'])
    df['month'] = df['date'].dt.strftime('%Y-%m')
    
    # Summary metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_expenses = df['amount'].sum()
        st.metric("Total Expenses", f"₹{total_expenses:,.2f}")
    
    with col2:
        this_month = datetime.now().strftime('%Y-%m')
        month_expenses = df[df['month'] == this_month]['amount'].sum()
        st.metric("This Month", f"₹{month_expenses:,.2f}")
    
    with col3:
        avg_expense = df['amount'].mean()
        st.metric("Average Expense", f"₹{avg_expense:,.2f}")
    
    with col4:
        total_transactions = len(df)
        st.metric("Total Transactions", total_transactions)
    
    st.markdown("---")
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Expenses by Category")
        category_sum = df.groupby('category')['amount'].sum().reset_index()
        fig_pie = px.pie(category_sum, values='amount', names='category', 
                        title="Category Distribution")
        st.plotly_chart(fig_pie, use_container_width=True)
    
    with col2:
        st.subheader("Monthly Trend")
        monthly_sum = df.groupby('month')['amount'].sum().reset_index()
        fig_line = px.line(monthly_sum, x='month', y='amount', 
                          title="Monthly Expenses", markers=True)
        st.plotly_chart(fig_line, use_container_width=True)
    
    # Recent expenses table
    st.subheader("Recent Expenses")
    
    # Filter options
    col1, col2 = st.columns(2)
    with col1:
        selected_category = st.selectbox("Filter by Category", 
            ["All"] + list(df['category'].unique()))
    with col2:
        selected_month = st.selectbox("Filter by Month", 
            ["All"] + sorted(df['month'].unique(), reverse=True))
    
    # Apply filters
    filtered_df = df.copy()
    if selected_category != "All":
        filtered_df = filtered_df[filtered_df['category'] == selected_category]
    if selected_month != "All":
        filtered_df = filtered_df[filtered_df['month'] == selected_month]
    
    # Display table
    display_df = filtered_df[['date', 'category', 'description', 'amount']].copy()
    display_df['date'] = display_df['date'].dt.strftime('%Y-%m-%d')
    display_df['amount'] = display_df['amount'].apply(lambda x: f"₹{x:,.2f}")
    display_df = display_df.sort_values('date', ascending=False)
    
    st.dataframe(display_df, use_container_width=True, hide_index=True)
    
    # Delete expenses option
    if st.checkbox("Show Delete Options"):
        st.warning("⚠️ Delete expenses (this action cannot be undone)")
        expense_to_delete = st.selectbox("Select expense to delete", 
            range(len(expenses)), 
            format_func=lambda x: f"{expenses[x]['date']} - {expenses[x]['category']} - ₹{expenses[x]['amount']}")
        
        if st.button("Delete Selected Expense", type="secondary"):
            expenses.pop(expense_to_delete)
            save_expenses(expenses)
            st.success("Expense deleted!")
            st.rerun()

if __name__ == "__main__":
    main()