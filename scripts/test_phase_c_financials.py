import sys
import os
import sqlite3
sys.path.insert(0, os.path.abspath('.'))

from utils.authorization import issue_session
import services.fee_service as fs
import services.owner_service as os_service

conn = sqlite3.connect('database/hostel.db')
acc_user = conn.execute("SELECT id, username, role FROM users WHERE role='accountant' LIMIT 1;").fetchone()
owner_user = conn.execute("SELECT id, username, role FROM users WHERE role='owner' LIMIT 1;").fetchone()
conn.close()

# 1. Test Accountant
acc_token = issue_session(acc_user[0])
acc_actor = {'id': acc_user[0], 'role': acc_user[2], 'username': acc_user[1], 'session_token': acc_token}

created, b_msg = fs.generate_monthly_fees_batch(actor=acc_actor, month_year="2027-01", amount=12500.0)
print(f"Batch Fee Generation: {created} records -> {b_msg}")

penalties = fs.calculate_late_fees(actor=acc_actor)
print(f"Calculated Late Fee Defaulters: {len(penalties)}")

rec_res = fs.reconcile_bank_and_cash(actor=acc_actor, bank_balance=250000.0, cash_balance=15000.0, notes="Month-end cash & bank audit")
print(f"Bank Reconciliation Status: {rec_res['status']} (Variance: ₹{rec_res['variance']:,.2f})")

budget_res = fs.get_budget_vs_actual_analysis(actor=acc_actor)
print(f"Budget vs Actual Categories: {len(budget_res['categories'])} (Total Budget: ₹{budget_res['total_budget']:,.0f})")

# 2. Test Owner
owner_token = issue_session(owner_user[0])
owner_actor = {'id': owner_user[0], 'role': owner_user[2], 'username': owner_user[1], 'session_token': owner_token}

forecast = os_service.get_financial_forecasting(months_ahead=3, actor=owner_actor)
print(f"Financial Forecast: {len(forecast['forecast_months'])} months projected. Base Revenue: ₹{forecast['base_monthly_revenue']:,.0f}")

pnl = os_service.get_monthly_profit_and_loss(actor=owner_actor)
print(f"P&L History: {len(pnl)} months analyzed.")

alerts = os_service.get_smart_unusual_expense_alerts(actor=owner_actor)
print(f"Smart Unusual Expense Alerts: {len(alerts)}")

rankings = os_service.get_department_performance_ranking(actor=owner_actor)
print(f"Department Performance Rankings: {len(rankings)} departments (Top: {rankings[0]['department']})")

print("\nALL PHASE C FINANCIAL SERVICES VERIFIED SUCCESSFULLY!")
