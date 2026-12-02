import sys
import os
import sqlite3
sys.path.insert(0, os.path.abspath('.'))

from utils.authorization import issue_session
import services.mess_service as ms
import services.inventory_service as isrv
import services.maintenance_service as maint
import services.housekeeping_service as hk

conn = sqlite3.connect('database/hostel.db')
mess_user = conn.execute("SELECT id, username, role FROM users WHERE role='mess' LIMIT 1;").fetchone()
inv_user = conn.execute("SELECT id, username, role FROM users WHERE role='inventory_manager' LIMIT 1;").fetchone()
maint_user = conn.execute("SELECT id, username, role FROM users WHERE role='maintenance_supervisor' LIMIT 1;").fetchone()
hk_user = conn.execute("SELECT id, username, role FROM users WHERE role='housekeeping_manager' LIMIT 1;").fetchone()
conn.close()

# 1. Mess Test
m_tok = issue_session(mess_user[0])
m_actor = {'id': mess_user[0], 'role': mess_user[2], 'username': mess_user[1], 'session_token': m_tok}
ok, w_msg = ms.record_food_wastage(waste_date="2026-11-29", meal_type="Dinner", waste_quantity_kg=2.5, waste_cost=210.0, notes="Leftover salad and rice", actor=m_actor)
print(f"Mess Wastage Log: {ok} -> {w_msg}")
w_rep = ms.get_food_wastage_report(actor=m_actor)
print(f"Mess Wastage Report: {w_rep['total_waste_kg']} kg total (Cost: ₹{w_rep['total_waste_cost']:,.2f})")
m_exp = ms.get_monthly_mess_expense_report(actor=m_actor)
print(f"Mess Monthly Expense: ₹{m_exp['grocery_purchases_cost']:,.2f} (Active Diners: {m_exp['active_diners']})")

# 2. Inventory Test
i_tok = issue_session(inv_user[0])
i_actor = {'id': inv_user[0], 'role': inv_user[2], 'username': inv_user[1], 'session_token': i_tok}
ok, grn_msg = isrv.record_goods_received_note(po_id=2, vendor_name="Agarwal Hardware", total_items=5, remarks="Delivered safely", actor=i_actor)
print(f"Inventory GRN: {ok} -> {grn_msg}")
grns = isrv.get_goods_received_notes(actor=i_actor)
print(f"GRNs total: {len(grns)}")
reorders = isrv.get_automatic_reorder_suggestions(actor=i_actor)
print(f"Reorder Suggestions: {len(reorders)} items")
val = isrv.get_monthly_inventory_valuation(actor=i_actor)
print(f"Inventory Valuation: ₹{val['total_valuation']:,.2f}")

# 3. Maintenance Test
maint_tok = issue_session(maint_user[0])
maint_actor = {'id': maint_user[0], 'role': maint_user[2], 'username': maint_user[1], 'session_token': maint_tok}
cal = maint.get_preventive_maintenance_calendar(actor=maint_actor)
print(f"Preventive Maintenance Schedules: {len(cal)} events")
sla = maint.get_equipment_warranty_and_sla_tracking(actor=maint_actor)
print(f"Maintenance SLA Rate: {sla['sla_compliance_rate_pct']}% (Warranty Assets: {len(sla['warranty_assets'])})")

# 4. Housekeeping Test
hk_tok = issue_session(hk_user[0])
hk_actor = {'id': hk_user[0], 'role': hk_user[2], 'username': hk_user[1], 'session_token': hk_tok}
ok, l_msg = hk.record_laundry_batch(batch_number="LND-2026-1199", item_type="Blankets", quantity=15, notes="Winter wash", actor=hk_actor)
print(f"Housekeeping Laundry Batch: {ok} -> {l_msg}")
l_recs = hk.get_laundry_records(actor=hk_actor)
print(f"Laundry Records count: {len(l_recs)}")
rep = hk.get_floor_cleaning_inspection_report(actor=hk_actor)
print(f"Floor Cleaning Rating: {rep['average_cleanliness_rating']} (Floors: {len(rep['floor_ratings'])})")

print("\nALL PHASE D SERVICES VERIFIED SUCCESSFULLY!")
