""" Personal Finance Management System for Students

Project Overview:
-----------------
A Tkinter-based desktop application designed for students to manage their personal finances.
This system helps track income, expenses, and loans (borrowed/lent) with friends.

Technologies Used:
------------------
- Python 3.x (core programming language)
- tkinter / ttk (GUI)
- pandas (data manipulation and analysis)
- numpy (numerical computations and statistics)
- matplotlib (data visualization and plotting)
- Text files (.txt) for data persistence (pipe-separated, in same folder)"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime
import os
import sys
import tkinter as tk
from tkinter import ttk, messagebox

TRANSACTIONS_FILE = "transactions.txt"
FRIENDS_LOANS_FILE = "friends_loans.txt"
REPORT_FILE = "summary_report.txt"

DELIMITER = "|"


# =========================
# Data / File Handling
# =========================

def initialize_files():
    """Check if required data files exist. If not, create them with headers."""
    if not os.path.exists(TRANSACTIONS_FILE):
        with open(TRANSACTIONS_FILE, "w", encoding="utf-8") as f:
            f.write("id|date|type|category|amount|description\n")

    if not os.path.exists(FRIENDS_LOANS_FILE):
        with open(FRIENDS_LOANS_FILE, "w", encoding="utf-8") as f:
            f.write("id|date|direction|friend_name|amount|purpose|status\n")


def load_data():
    """Load data from text files into pandas DataFrames."""
    try:
        transactions_df = pd.read_csv(TRANSACTIONS_FILE, sep=DELIMITER)
        if transactions_df.empty:
            transactions_df = pd.DataFrame(
                columns=["id", "date", "type", "category", "amount", "description"]
            )
    except Exception:
        transactions_df = pd.DataFrame(
            columns=["id", "date", "type", "category", "amount", "description"]
        )

    try:
        friends_loans_df = pd.read_csv(FRIENDS_LOANS_FILE, sep=DELIMITER)
        if friends_loans_df.empty:
            friends_loans_df = pd.DataFrame(
                columns=["id", "date", "direction", "friend_name", "amount", "purpose", "status"]
            )
    except Exception:
        friends_loans_df = pd.DataFrame(
            columns=["id", "date", "direction", "friend_name", "amount", "purpose", "status"]
        )

    return transactions_df, friends_loans_df


def get_next_id(df):
    """Generate next ID."""
    if df.empty:
        return 1
    return int(df["id"].max()) + 1


def save_transaction(trans_type, category, amount, description):
    """Append a transaction row to file."""
    transactions_df, _ = load_data()
    new_id = get_next_id(transactions_df)
    current_date = datetime.now().strftime("%Y-%m-%d")

    with open(TRANSACTIONS_FILE, "a", encoding="utf-8") as f:
        f.write(f"{new_id}|{current_date}|{trans_type}|{category}|{amount}|{description}\n")

    return new_id


def save_friend_loan(direction, friend_name, amount, purpose):
    """Append a friend loan row to file."""
    _, friends_loans_df = load_data()
    new_id = get_next_id(friends_loans_df)
    current_date = datetime.now().strftime("%Y-%m-%d")
    status = "unpaid"

    with open(FRIENDS_LOANS_FILE, "a", encoding="utf-8") as f:
        f.write(f"{new_id}|{current_date}|{direction}|{friend_name}|{amount}|{purpose}|{status}\n")

    return new_id


def mark_friend_transaction_settled_by_id(loan_id):
    """Set status=paid for given loan id, return (ok, msg)."""
    _, friends_loans_df = load_data()

    if friends_loans_df.empty:
        return False, "No loan records found."

    if loan_id not in friends_loans_df["id"].values:
        return False, "Invalid loan ID."

    if friends_loans_df[friends_loans_df["id"] == loan_id]["status"].values[0] == "paid":
        return False, "This loan is already marked as paid."

    friends_loans_df.loc[friends_loans_df["id"] == loan_id, "status"] = "paid"
    friends_loans_df.to_csv(FRIENDS_LOANS_FILE, sep=DELIMITER, index=False)
    return True, f"Loan ID {loan_id} marked as PAID."


# =========================
# Calculations / Reports
# =========================

def compute_overall_summary():
    tx, _ = load_data()
    if tx.empty:
        return None

    total_income = tx[tx["type"] == "income"]["amount"].sum()
    total_expense = tx[tx["type"] == "expense"]["amount"].sum()
    savings = total_income - total_expense
    return total_income, total_expense, savings


def compute_friend_summary():
    _, fl = load_data()
    if fl.empty:
        return None, None, None

    unpaid = fl[fl["status"] == "unpaid"]
    if unpaid.empty:
        return pd.Series(dtype=float), pd.Series(dtype=float), set()

    borrowed = unpaid[unpaid["direction"] == "borrowed"].groupby("friend_name")["amount"].sum()
    lent = unpaid[unpaid["direction"] == "lent"].groupby("friend_name")["amount"].sum()
    all_friends = set(borrowed.index).union(set(lent.index))
    return borrowed, lent, all_friends


def compute_monthly_summary(year_month):
    tx, _ = load_data()
    if tx.empty:
        return None

    month_data = tx[tx["date"].astype(str).str.startswith(year_month)]
    if month_data.empty:
        return None

    monthly_income = month_data[month_data["type"] == "income"]["amount"].sum()
    monthly_expense = month_data[month_data["type"] == "expense"]["amount"].sum()
    monthly_net = monthly_income - monthly_expense
    return monthly_income, monthly_expense, monthly_net


def compute_monthly_analytics(year_month):
    tx, _ = load_data()
    if tx.empty:
        return None, None, None

    month_data = tx[tx["date"].astype(str).str.startswith(year_month)]
    if month_data.empty:
        return None, None, None

    expenses = month_data[month_data["type"] == "expense"]
    if expenses.empty:
        return None, None, None

    category_totals = expenses.groupby("category")["amount"].sum().sort_values(ascending=False)
    daily = expenses.groupby("date")["amount"].sum()
    avg_daily = float(np.mean(daily.values)) if len(daily) > 0 else 0.0
    return category_totals, avg_daily, len(daily)


def export_text_summary_report():
    tx, fl = load_data()

    with open(REPORT_FILE, "w", encoding="utf-8") as f:
        f.write("=" * 70 + "\n")
        f.write("PERSONAL FINANCE MANAGEMENT SYSTEM - SUMMARY REPORT\n")
        f.write(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("=" * 70 + "\n\n")

        if not tx.empty:
            total_income = tx[tx["type"] == "income"]["amount"].sum()
            total_expense = tx[tx["type"] == "expense"]["amount"].sum()
            savings = total_income - total_expense

            f.write("OVERALL FINANCIAL SUMMARY\n")
            f.write("-" * 70 + "\n")
            f.write(f"Total Income:     ₹{total_income:,.2f}\n")
            f.write(f"Total Expenses:   ₹{total_expense:,.2f}\n")
            f.write(f"Current Savings:  ₹{savings:,.2f}\n\n")
        else:
            f.write("No transactions recorded yet.\n\n")

        if not fl.empty:
            f.write("FRIENDS LOAN SUMMARY\n")
            f.write("-" * 70 + "\n")
            unpaid = fl[fl["status"] == "unpaid"]

            if not unpaid.empty:
                borrowed = unpaid[unpaid["direction"] == "borrowed"].groupby("friend_name")["amount"].sum()
                lent = unpaid[unpaid["direction"] == "lent"].groupby("friend_name")["amount"].sum()

                f.write("\nYou Owe:\n")
                if not borrowed.empty:
                    for friend, amount in borrowed.items():
                        f.write(f"  {friend}: ₹{amount:,.2f}\n")
                else:
                    f.write("  None\n")

                f.write("\nFriends Owe You:\n")
                if not lent.empty:
                    for friend, amount in lent.items():
                        f.write(f"  {friend}: ₹{amount:,.2f}\n")
                else:
                    f.write("  None\n")
            else:
                f.write("No unpaid loans.\n")
            f.write("\n")
        else:
            f.write("No loan records.\n\n")

        if not tx.empty:
            f.write("RECENT TRANSACTIONS (Last 10)\n")
            f.write("-" * 70 + "\n")
            recent = tx.tail(10)
            f.write(recent.to_string(index=False))
            f.write("\n\n")

        f.write("=" * 70 + "\n")
        f.write("END OF REPORT\n")
        f.write("=" * 70 + "\n")

    return REPORT_FILE


# =========================
# Plotting
# =========================

def plot_expenses_by_category_month(year_month):
    tx, _ = load_data()
    if tx.empty:
        return False, "No transactions found."

    month_data = tx[tx["date"].astype(str).str.startswith(year_month)]
    expenses = month_data[month_data["type"] == "expense"]

    if expenses.empty:
        return False, f"No expenses for {year_month}."

    category_totals = expenses.groupby("category")["amount"].sum().sort_values(ascending=False)

    plt.figure(figsize=(10, 6))
    plt.bar(category_totals.index, category_totals.values, color='steelblue', edgecolor='black')
    plt.xlabel('Category', fontsize=12, fontweight='bold')
    plt.ylabel('Amount (₹)', fontsize=12, fontweight='bold')
    plt.title(f'Expenses by Category - {year_month}', fontsize=14, fontweight='bold')
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    plt.grid(axis='y', alpha=0.3)
    plt.show()
    return True, "Plotted."


def plot_daily_expenses_month(year_month):
    tx, _ = load_data()
    if tx.empty:
        return False, "No transactions found."

    month_data = tx[tx["date"].astype(str).str.startswith(year_month)]
    expenses = month_data[month_data["type"] == "expense"]

    if expenses.empty:
        return False, f"No expenses for {year_month}."

    daily_expenses = expenses.groupby("date")["amount"].sum().sort_index()

    plt.figure(figsize=(12, 6))
    plt.plot(
        daily_expenses.index,
        daily_expenses.values,
        marker='o',
        linestyle='-',
        color='crimson',
        linewidth=2,
        markersize=6
    )
    plt.xlabel('Date', fontsize=12, fontweight='bold')
    plt.ylabel('Amount (₹)', fontsize=12, fontweight='bold')
    plt.title(f'Daily Expenses - {year_month}', fontsize=14, fontweight='bold')
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    plt.grid(True, alpha=0.3)
    plt.show()
    return True, "Plotted."


# =========================
# GUI (Tkinter)
# =========================

class FinanceApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Personal Finance Management System - Student")
        self.root.geometry("950x600")
        self.root.resizable(False, False)

        # Main frames: left buttons, right content (inputs + output text)
        self.create_widgets()

    def create_widgets(self):
        # Left panel for actions
        left_frame = ttk.Frame(self.root, padding=10)
        left_frame.pack(side=tk.LEFT, fill=tk.Y)

        title_label = ttk.Label(
            left_frame,
            text="Finance Manager",
            font=("Segoe UI", 14, "bold")
        )
        title_label.pack(pady=(0, 10))

        btn_cfg = {"width": 26}

        ttk.Button(left_frame, text="Add Income", command=self.open_add_income, **btn_cfg).pack(pady=2)
        ttk.Button(left_frame, text="Add Expense", command=self.open_add_expense, **btn_cfg).pack(pady=2)
        ttk.Button(left_frame, text="Borrow from Friend", command=self.open_borrow_friend, **btn_cfg).pack(pady=2)
        ttk.Button(left_frame, text="Lend to Friend", command=self.open_lend_friend, **btn_cfg).pack(pady=2)
        ttk.Button(left_frame, text="Mark Loan as Settled", command=self.open_mark_loan_settled, **btn_cfg).pack(pady=8)

        ttk.Separator(left_frame, orient=tk.HORIZONTAL).pack(fill="x", pady=8)

        ttk.Button(left_frame, text="Overall Summary", command=self.show_overall_summary_ui, **btn_cfg).pack(pady=2)
        ttk.Button(left_frame, text="Friends Loan Summary", command=self.show_friend_summary_ui, **btn_cfg).pack(pady=2)
        ttk.Button(left_frame, text="Monthly Summary", command=self.open_monthly_summary, **btn_cfg).pack(pady=2)
        ttk.Button(left_frame, text="Analytics", command=self.open_analytics, **btn_cfg).pack(pady=2)

        ttk.Separator(left_frame, orient=tk.HORIZONTAL).pack(fill="x", pady=8)

        ttk.Button(left_frame, text="Plot Category Bar Chart", command=self.open_plot_category, **btn_cfg).pack(pady=2)
        ttk.Button(left_frame, text="Plot Daily Line Chart", command=self.open_plot_daily, **btn_cfg).pack(pady=2)

        ttk.Separator(left_frame, orient=tk.HORIZONTAL).pack(fill="x", pady=8)

        ttk.Button(left_frame, text="Export Summary Report", command=self.export_report_ui, **btn_cfg).pack(pady=2)
        ttk.Button(left_frame, text="Exit", command=self.root.quit, **btn_cfg).pack(pady=(10, 0))

        # Right panel: input area (top) + output text (bottom)
        right_frame = ttk.Frame(self.root, padding=10)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.form_frame = ttk.LabelFrame(right_frame, text="Action / Inputs")
        self.form_frame.pack(fill=tk.X)

        output_frame = ttk.LabelFrame(right_frame, text="Output / Details")
        output_frame.pack(fill=tk.BOTH, expand=True, pady=(8, 0))

        self.output_text = tk.Text(output_frame, wrap="word", font=("Consolas", 10))
        self.output_text.pack(fill=tk.BOTH, expand=True)
        self.output_text.insert("1.0", "Welcome! Select an option from the left panel.\n")

    # -------------
    # Utilities
    # -------------

    def clear_form(self):
        for widget in self.form_frame.winfo_children():
            widget.destroy()

    def write_output(self, text, clear=False):
        if clear:
            self.output_text.delete("1.0", tk.END)
        self.output_text.insert(tk.END, text + "\n")
        self.output_text.see(tk.END)

    # -------------
    # Form windows
    # -------------

    def open_add_income(self):
        self.clear_form()

        ttk.Label(self.form_frame, text="Add Income", font=("Segoe UI", 11, "bold")).grid(
            row=0, column=0, columnspan=2, pady=(5, 5)
        )

        ttk.Label(self.form_frame, text="Category:").grid(row=1, column=0, sticky="e", padx=5, pady=3)
        category_entry = ttk.Entry(self.form_frame, width=30)
        category_entry.grid(row=1, column=1, padx=5, pady=3)

        ttk.Label(self.form_frame, text="Amount (₹):").grid(row=2, column=0, sticky="e", padx=5, pady=3)
        amount_entry = ttk.Entry(self.form_frame, width=30)
        amount_entry.grid(row=2, column=1, padx=5, pady=3)

        ttk.Label(self.form_frame, text="Description:").grid(row=3, column=0, sticky="e", padx=5, pady=3)
        desc_entry = ttk.Entry(self.form_frame, width=30)
        desc_entry.grid(row=3, column=1, padx=5, pady=3)

        def submit():
            category = category_entry.get().strip()
            desc = desc_entry.get().strip()
            try:
                amount = float(amount_entry.get().strip())
                if amount <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Invalid Input", "Amount must be a positive number.")
                return
            if not category:
                category = "Income"

            new_id = save_transaction("income", category, amount, desc)
            messagebox.showinfo("Success", f"Income saved (ID: {new_id}).")
            self.write_output(f"Added income: ID={new_id}, Category={category}, Amount=₹{amount:.2f}", clear=False)

        ttk.Button(self.form_frame, text="Save Income", command=submit).grid(
            row=4, column=0, columnspan=2, pady=8
        )

    def open_add_expense(self):
        self.clear_form()

        ttk.Label(self.form_frame, text="Add Expense", font=("Segoe UI", 11, "bold")).grid(
            row=0, column=0, columnspan=2, pady=(5, 5)
        )

        ttk.Label(self.form_frame, text="Category:").grid(row=1, column=0, sticky="e", padx=5, pady=3)
        category_entry = ttk.Entry(self.form_frame, width=30)
        category_entry.grid(row=1, column=1, padx=5, pady=3)

        ttk.Label(self.form_frame, text="Amount (₹):").grid(row=2, column=0, sticky="e", padx=5, pady=3)
        amount_entry = ttk.Entry(self.form_frame, width=30)
        amount_entry.grid(row=2, column=1, padx=5, pady=3)

        ttk.Label(self.form_frame, text="Description:").grid(row=3, column=0, sticky="e", padx=5, pady=3)
        desc_entry = ttk.Entry(self.form_frame, width=30)
        desc_entry.grid(row=3, column=1, padx=5, pady=3)

        def submit():
            category = category_entry.get().strip()
            desc = desc_entry.get().strip()
            try:
                amount = float(amount_entry.get().strip())
                if amount <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Invalid Input", "Amount must be a positive number.")
                return
            if not category:
                category = "Misc"

            new_id = save_transaction("expense", category, amount, desc)
            messagebox.showinfo("Success", f"Expense saved (ID: {new_id}).")
            self.write_output(f"Added expense: ID={new_id}, Category={category}, Amount=₹{amount:.2f}", clear=False)

        ttk.Button(self.form_frame, text="Save Expense", command=submit).grid(
            row=4, column=0, columnspan=2, pady=8
        )

    def open_borrow_friend(self):
        self.clear_form()

        ttk.Label(self.form_frame, text="Borrow from Friend", font=("Segoe UI", 11, "bold")).grid(
            row=0, column=0, columnspan=2, pady=(5, 5)
        )

        ttk.Label(self.form_frame, text="Friend Name:").grid(row=1, column=0, sticky="e", padx=5, pady=3)
        friend_entry = ttk.Entry(self.form_frame, width=30)
        friend_entry.grid(row=1, column=1, padx=5, pady=3)

        ttk.Label(self.form_frame, text="Amount (₹):").grid(row=2, column=0, sticky="e", padx=5, pady=3)
        amount_entry = ttk.Entry(self.form_frame, width=30)
        amount_entry.grid(row=2, column=1, padx=5, pady=3)

        ttk.Label(self.form_frame, text="Purpose:").grid(row=3, column=0, sticky="e", padx=5, pady=3)
        purpose_entry = ttk.Entry(self.form_frame, width=30)
        purpose_entry.grid(row=3, column=1, padx=5, pady=3)

        def submit():
            friend_name = friend_entry.get().strip()
            purpose = purpose_entry.get().strip()
            if not friend_name:
                messagebox.showerror("Invalid Input", "Friend name is required.")
                return
            try:
                amount = float(amount_entry.get().strip())
                if amount <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Invalid Input", "Amount must be a positive number.")
                return

            new_id = save_friend_loan("borrowed", friend_name, amount, purpose)
            messagebox.showinfo("Success", f"Borrow record saved (ID: {new_id}).")
            self.write_output(
                f"Borrowed from {friend_name}: ID={new_id}, Amount=₹{amount:.2f}, Purpose={purpose}",
                clear=False,
            )

        ttk.Button(self.form_frame, text="Save Borrow Record", command=submit).grid(
            row=4, column=0, columnspan=2, pady=8
        )

    def open_lend_friend(self):
        self.clear_form()

        ttk.Label(self.form_frame, text="Lend to Friend", font=("Segoe UI", 11, "bold")).grid(
            row=0, column=0, columnspan=2, pady=(5, 5)
        )

        ttk.Label(self.form_frame, text="Friend Name:").grid(row=1, column=0, sticky="e", padx=5, pady=3)
        friend_entry = ttk.Entry(self.form_frame, width=30)
        friend_entry.grid(row=1, column=1, padx=5, pady=3)

        ttk.Label(self.form_frame, text="Amount (₹):").grid(row=2, column=0, sticky="e", padx=5, pady=3)
        amount_entry = ttk.Entry(self.form_frame, width=30)
        amount_entry.grid(row=2, column=1, padx=5, pady=3)

        ttk.Label(self.form_frame, text="Purpose:").grid(row=3, column=0, sticky="e", padx=5, pady=3)
        purpose_entry = ttk.Entry(self.form_frame, width=30)
        purpose_entry.grid(row=3, column=1, padx=5, pady=3)

        def submit():
            friend_name = friend_entry.get().strip()
            purpose = purpose_entry.get().strip()
            if not friend_name:
                messagebox.showerror("Invalid Input", "Friend name is required.")
                return
            try:
                amount = float(amount_entry.get().strip())
                if amount <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Invalid Input", "Amount must be a positive number.")
                return

            new_id = save_friend_loan("lent", friend_name, amount, purpose)
            messagebox.showinfo("Success", f"Lend record saved (ID: {new_id}).")
            self.write_output(
                f"Lent to {friend_name}: ID={new_id}, Amount=₹{amount:.2f}, Purpose={purpose}",
                clear=False,
            )

        ttk.Button(self.form_frame, text="Save Lend Record", command=submit).grid(
            row=4, column=0, columnspan=2, pady=8
        )

    def open_mark_loan_settled(self):
        self.clear_form()

        ttk.Label(self.form_frame, text="Mark Loan as Settled", font=("Segoe UI", 11, "bold")).grid(
            row=0, column=0, columnspan=2, pady=(5, 5)
        )

        ttk.Label(self.form_frame, text="Loan ID:").grid(row=1, column=0, sticky="e", padx=5, pady=3)
        id_entry = ttk.Entry(self.form_frame, width=20)
        id_entry.grid(row=1, column=1, padx=5, pady=3)

        def submit():
            try:
                loan_id = int(id_entry.get().strip())
            except ValueError:
                messagebox.showerror("Invalid Input", "Loan ID must be an integer.")
                return
            ok, msg = mark_friend_transaction_settled_by_id(loan_id)
            if ok:
                messagebox.showinfo("Success", msg)
            else:
                messagebox.showerror("Error", msg)
            self.write_output(msg, clear=False)

        ttk.Button(self.form_frame, text="Mark as Paid", command=submit).grid(
            row=2, column=0, columnspan=2, pady=8
        )

        # Also show current unpaid loans in output
        _, fl = load_data()
        unpaid = fl[fl["status"] == "unpaid"]
        self.write_output("UNPAID LOANS:\n" + unpaid.to_string(index=False), clear=True)

    def open_monthly_summary(self):
        self.clear_form()

        ttk.Label(self.form_frame, text="Monthly Summary", font=("Segoe UI", 11, "bold")).grid(
            row=0, column=0, columnspan=2, pady=(5, 5)
        )

        ttk.Label(self.form_frame, text="Year-Month (YYYY-MM):").grid(
            row=1, column=0, sticky="e", padx=5, pady=3
        )
        ym_entry = ttk.Entry(self.form_frame, width=20)
        ym_entry.grid(row=1, column=1, padx=5, pady=3)

        def submit():
            ym = ym_entry.get().strip()
            try:
                datetime.strptime(ym, "%Y-%m")
            except ValueError:
                messagebox.showerror("Invalid Input", "Use format YYYY-MM.")
                return

            res = compute_monthly_summary(ym)
            if res is None:
                messagebox.showinfo("Info", f"No data for {ym}.")
                self.write_output(f"No transactions for {ym}.", clear=True)
                return

            inc, exp, net = res
            txt = (
                f"Monthly Summary for {ym}\n"
                f"  Income:   ₹{inc:,.2f}\n"
                f"  Expenses: ₹{exp:,.2f}\n"
                f"  Net:      ₹{net:,.2f}\n"
            )
            self.write_output(txt, clear=True)

        ttk.Button(self.form_frame, text="Show Summary", command=submit).grid(
            row=2, column=0, columnspan=2, pady=8
        )

    def open_analytics(self):
        self.clear_form()

        ttk.Label(self.form_frame, text="Analytics", font=("Segoe UI", 11, "bold")).grid(
            row=0, column=0, columnspan=2, pady=(5, 5)
        )

        ttk.Label(self.form_frame, text="Year-Month (YYYY-MM):").grid(
            row=1, column=0, sticky="e", padx=5, pady=3
        )
        ym_entry = ttk.Entry(self.form_frame, width=20)
        ym_entry.grid(row=1, column=1, padx=5, pady=3)

        def submit():
            ym = ym_entry.get().strip()
            try:
                datetime.strptime(ym, "%Y-%m")
            except ValueError:
                messagebox.showerror("Invalid Input", "Use format YYYY-MM.")
                return

            category_totals, avg_daily, days = compute_monthly_analytics(ym)
            if category_totals is None:
                messagebox.showinfo("Info", f"No expenses found for {ym}.")
                self.write_output(f"No expenses for {ym}.", clear=True)
                return

            lines = [f"Analytics for {ym}", "-" * 40, "Top Categories:"]
            for i, (cat, amt) in enumerate(category_totals.head(3).items(), 1):
                lines.append(f"  {i}. {cat}: ₹{amt:,.2f}")
            lines.append("")
            lines.append(f"Average Daily Spending: ₹{avg_daily:,.2f}")
            lines.append(f"Total Days with Expenses: {days}")
            self.write_output("\n".join(lines), clear=True)

        ttk.Button(self.form_frame, text="Show Analytics", command=submit).grid(
            row=2, column=0, columnspan=2, pady=8
        )

    def open_plot_category(self):
        self.clear_form()

        ttk.Label(self.form_frame, text="Plot: Expenses by Category", font=("Segoe UI", 11, "bold")).grid(
            row=0, column=0, columnspan=2, pady=(5, 5)
        )

        ttk.Label(self.form_frame, text="Year-Month (YYYY-MM):").grid(
            row=1, column=0, sticky="e", padx=5, pady=3
        )
        ym_entry = ttk.Entry(self.form_frame, width=20)
        ym_entry.grid(row=1, column=1, padx=5, pady=3)

        def submit():
            ym = ym_entry.get().strip()
            try:
                datetime.strptime(ym, "%Y-%m")
            except ValueError:
                messagebox.showerror("Invalid Input", "Use format YYYY-MM.")
                return

            ok, msg = plot_expenses_by_category_month(ym)
            if not ok:
                messagebox.showinfo("Info", msg)
                self.write_output(msg, clear=True)

        ttk.Button(self.form_frame, text="Show Bar Chart", command=submit).grid(
            row=2, column=0, columnspan=2, pady=8
        )

    def open_plot_daily(self):
        self.clear_form()

        ttk.Label(self.form_frame, text="Plot: Daily Expenses", font=("Segoe UI", 11, "bold")).grid(
            row=0, column=0, columnspan=2, pady=(5, 5)
        )

        ttk.Label(self.form_frame, text="Year-Month (YYYY-MM):").grid(
            row=1, column=0, sticky="e", padx=5, pady=3
        )
        ym_entry = ttk.Entry(self.form_frame, width=20)
        ym_entry.grid(row=1, column=1, padx=5, pady=3)

        def submit():
            ym = ym_entry.get().strip()
            try:
                datetime.strptime(ym, "%Y-%m")
            except ValueError:
                messagebox.showerror("Invalid Input", "Use format YYYY-MM.")
                return

            ok, msg = plot_daily_expenses_month(ym)
            if not ok:
                messagebox.showinfo("Info", msg)
                self.write_output(msg, clear=True)

        ttk.Button(self.form_frame, text="Show Line Chart", command=submit).grid(
            row=2, column=0, columnspan=2, pady=8
        )

    # -------------
    # Summary views
    # -------------

    def show_overall_summary_ui(self):
        res = compute_overall_summary()
        if res is None:
            self.write_output("No transactions recorded yet.", clear=True)
            messagebox.showinfo("Info", "No transactions recorded yet.")
            return

        inc, exp, sav = res
        txt = (
            "OVERALL SUMMARY\n"
            "----------------\n"
            f"Total Income:   ₹{inc:,.2f}\n"
            f"Total Expenses: ₹{exp:,.2f}\n"
            f"Current Savings:₹{sav:,.2f}\n"
        )
        self.write_output(txt, clear=True)

    def show_friend_summary_ui(self):
        borrowed, lent, all_friends = compute_friend_summary()
        if borrowed is None:
            self.write_output("No loan records found.", clear=True)
            messagebox.showinfo("Info", "No loan records found.")
            return

        lines = ["FRIENDS LOAN SUMMARY", "---------------------"]
        lines.append("\nYou Owe:")
        if borrowed is not None and not borrowed.empty:
            for friend, amt in borrowed.items():
                lines.append(f"  {friend}: ₹{amt:,.2f}")
        else:
            lines.append("  None")

        lines.append("\nFriends Owe You:")
        if lent is not None and not lent.empty:
            for friend, amt in lent.items():
                lines.append(f"  {friend}: ₹{amt:,.2f}")
        else:
            lines.append("  None")

        lines.append("\nNet Position with Each Friend:")
        if all_friends:
            for friend in sorted(all_friends):
                b = borrowed.get(friend, 0) if borrowed is not None else 0
                l = lent.get(friend, 0) if lent is not None else 0
                net = l - b
                if net > 0:
                    lines.append(f"  {friend}: They owe you ₹{net:,.2f}")
                elif net < 0:
                    lines.append(f"  {friend}: You owe them ₹{abs(net):,.2f}")
                else:
                    lines.append(f"  {friend}: Balanced (₹0)")
        else:
            lines.append("  No active loans.")

        self.write_output("\n".join(lines), clear=True)

    def export_report_ui(self):
        path = export_text_summary_report()
        messagebox.showinfo("Report Exported", f"Summary report saved to:\n{os.path.abspath(path)}")
        self.write_output(f"Report exported to {os.path.abspath(path)}", clear=False)


def main():
    initialize_files()
    root = tk.Tk()
    app = FinanceApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
