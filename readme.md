
💵💸👦->STUDENT PERSONAL FINANCE MANAGEMENT SYSTEM

A Python-based desktop application designed specifically for students to manage their day-to-day finances. This system goes beyond simple tracking by including a dedicated module for managing informal loans (borrowed and lent money) with friends—a common requirement in student life.

🚀 FEATURES
1. Income & Expense Tracking
Log daily transactions with categories and descriptions.

Separate tracking for income and expenditure to calculate real-time savings.

2. Social Loan Manager (Friends Ledger)
Borrow/Lend: Keep a record of money borrowed from or lent to specific friends.

Settlement System: Mark loans as "Paid" to update your net position with each friend.

Net Position: Automatically calculates whether you are in a "Net Owed" or "Net Lent" status per contact.

3. Data Analytics & Visualizations
Category Analysis: Bar charts showing spending distribution across different categories (e.g., Food, Transport, Books).

Daily Trends: Line charts visualizing spending patterns throughout the month.

Statistical Insights: View average daily spending and identify top spending categories.

4. DATA MANAGEMENT AND REPORTING
Persistent Storage: Data is stored in pipe-separated (|) text files for easy manual inspection if needed.

Exportable Reports: Generate a human-readable summary_report.txt containing a full financial audit.

🛠️ TECH STACK
GUI Framework: Tkinter / ttk (Standard Python GUI)

Data Processing: pandas (DataFrames), numpy (Statistical calculations)

Visualization: matplotlib (Plotting engine)

Storage: Flat-file system (.txt) using pipe delimiters.


📦 INSATALLATION & SETUP
Prerequisites: Ensure you have Python 3.x installed. You will also need to install the required libraries:

Bash

pip install pandas numpy matplotlib
Running the Application: Download the script and run it via the terminal:

Bash

python finance_manager.py


📂 PROJECT STRUCTURE

├── finance_manager.py      # Main application code
├── transactions.txt        # Stores all income and expense logs
├── friends_loans.txt       # Stores borrowed/lent records
└── summary_report.txt      # Generated text-based financial report

🖥️ HOW TO USE
Initialize: On the first run, the app automatically creates the necessary .txt files in the working directory.

Adding Data: Use the left sidebar to enter new income, expenses, or loan records.

Settling Debts: To mark a loan as paid, click "Mark Loan as Settled" and enter the unique Loan ID shown in the output area.

Visualizing: Enter the month in YYYY-MM format (e.g., 2025-12) in the Analytics/Plotting sections to generate charts.

Exporting: Click "Export Summary Report" to create a snapshot of your entire financial status.

