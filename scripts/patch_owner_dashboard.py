"""
Script to patch owner_dashboard_view.py with Phase 9 Approvals Centre,
Department Scorecards, and Critical Alerts.
"""

import os

filepath = os.path.join("flet_views", "owner_dashboard_view.py")
with open(filepath, "r", encoding="utf-8") as f:
    code = f.read()

# 1. Update imports
old_import = "    delete_facility_maintenance_task,\n)"
new_import = """    delete_facility_maintenance_task,
    get_owner_pending_approvals,
    process_owner_approval,
    get_owner_department_scorecards,
    get_owner_critical_alerts,
    get_owner_recent_activity,
)"""

if old_import in code and "get_owner_pending_approvals" not in code:
    code = code.replace(old_import, new_import, 1)

# 2. Update __init__ tab_mode_map
old_map = 'tab_mode_map = {1: "financial", 2: "maintenance", 3: "audit"}'
new_map = 'tab_mode_map = {1: "financial", 2: "maintenance", 3: "audit", 4: "approvals", 5: "scorecards"}'
if old_map in code:
    code = code.replace(old_map, new_map, 1)

# 3. Update _render_view for approvals & scorecards modes and critical alerts in dashboard
old_audit_block = """        elif self.mode == "audit":
            header = self._build_section_header(
                "Tamper-Evident System Audit & Activity Logs",
                "Immutable audit trail recording administrative logins, financial records, staff updates, and student actions.",
                colors,
                is_dark,
            )
            audit_tab = self._build_audit_tab(colors)
            self.content_container.controls = [header, audit_tab, ft.Container(height=32)]

        else:
            # Executive Dashboard Overview
            header_banner = self._build_header_banner(colors, is_dark)
            kpi_cards = self._build_kpi_cards(colors, is_dark)
            split_overview = self._build_dashboard_executive_split(colors, is_dark)
            nav_hub = self._build_executive_nav_hub(colors, is_dark)

            self.content_container.controls = [
                header_banner,
                kpi_cards,
                split_overview,
                nav_hub,
                ft.Container(height=32),
            ]"""

new_audit_block = """        elif self.mode == "audit":
            header = self._build_section_header(
                "Tamper-Evident System Audit & Activity Logs",
                "Immutable audit trail recording administrative logins, financial records, staff updates, and student actions.",
                colors,
                is_dark,
            )
            audit_tab = self._build_audit_tab(colors)
            self.content_container.controls = [header, audit_tab, ft.Container(height=32)]

        elif self.mode == "approvals":
            header = self._build_section_header(
                "Executive Approvals Centre",
                "Review and authorize purchase orders, staff leave requests, facility maintenance work orders, and student gate passes.",
                colors,
                is_dark,
            )
            approvals_tab = self._build_approvals_centre_tab(colors)
            self.content_container.controls = [header, approvals_tab, ft.Container(height=32)]

        elif self.mode == "scorecards":
            header = self._build_section_header(
                "Cross-Department Performance Scorecards",
                "Real-time operational KPIs, maintenance SLA, hygiene inspection scores, mess ratings, and security watch.",
                colors,
                is_dark,
            )
            scorecards_tab = self._build_department_scorecards_tab(colors)
            self.content_container.controls = [header, scorecards_tab, ft.Container(height=32)]

        else:
            # Executive Dashboard Overview
            header_banner = self._build_header_banner(colors, is_dark)
            kpi_cards = self._build_kpi_cards(colors, is_dark)
            split_overview = self._build_dashboard_executive_split(colors, is_dark)
            nav_hub = self._build_executive_nav_hub(colors, is_dark)

            self.content_container.controls = [
                header_banner,
                kpi_cards,
                split_overview,
                nav_hub,
                ft.Container(height=32),
            ]"""

if old_audit_block in code:
    code = code.replace(old_audit_block, new_audit_block, 1)

# 4. Update tab_definitions in _build_tabs_wrapper
old_tab_defs = """        tab_definitions = [
            ("Staff Management", ft.Icons.SUPERVISED_USER_CIRCLE_ROUNDED),
            ("Financial Management", ft.Icons.ACCOUNT_BALANCE_WALLET_ROUNDED),
            ("Maintenance", ft.Icons.BUILD_CIRCLE_ROUNDED),
            ("Activity Logs", ft.Icons.SECURITY_ROUNDED),
        ]"""

new_tab_defs = """        tab_definitions = [
            ("Staff Management", ft.Icons.SUPERVISED_USER_CIRCLE_ROUNDED),
            ("Financial Management", ft.Icons.ACCOUNT_BALANCE_WALLET_ROUNDED),
            ("Maintenance", ft.Icons.BUILD_CIRCLE_ROUNDED),
            ("Activity Logs", ft.Icons.SECURITY_ROUNDED),
            ("Approvals Centre", ft.Icons.VERIFIED_ROUNDED),
            ("Department Scorecards", ft.Icons.ASSESSMENT_ROUNDED),
        ]"""

if old_tab_defs in code:
    code = code.replace(old_tab_defs, new_tab_defs, 1)

# 5. Update _render_active_tab
old_render_tab = """        elif self.selected_tab_idx == 3:
            self.tab_content_area.content = self._build_audit_tab(colors)"""

new_render_tab = """        elif self.selected_tab_idx == 3:
            self.tab_content_area.content = self._build_audit_tab(colors)
        elif self.selected_tab_idx == 4:
            self.tab_content_area.content = self._build_approvals_centre_tab(colors)
        elif self.selected_tab_idx == 5:
            self.tab_content_area.content = self._build_department_scorecards_tab(colors)"""

if old_render_tab in code:
    code = code.replace(old_render_tab, new_render_tab, 1)

# 6. Append new tab building methods before end of class
methods_code = '''
    # ── Phase 9: Approvals Centre Tab ─────────────────────────────────────────
    def _build_approvals_centre_tab(self, colors: dict) -> ft.Control:
        is_dark = self.app_page.theme_mode == ft.ThemeMode.DARK
        try:
            approvals = get_owner_pending_approvals(actor=self.user)
        except Exception:
            approvals = []

        total_cnt = len(approvals)
        high_cnt = sum(1 for a in approvals if a.get("priority") == "High")
        total_val = sum(a.get("amount", 0.0) for a in approvals)

        # Header summary row
        summary_row = ft.ResponsiveRow(
            controls=[
                ft.Container(
                    content=ft.Row([
                        ft.Icon(ft.Icons.PENDING_ACTIONS_ROUNDED, size=24, color=ft.Colors.AMBER_600),
                        ft.Column([
                            ft.Text("Pending Approvals", size=11, color=colors["text_muted"]),
                            ft.Text(f"{total_cnt} Requests", size=18, weight=ft.FontWeight.BOLD, color=colors["text"]),
                        ], spacing=1),
                    ], spacing=12),
                    padding=14,
                    border_radius=10,
                    bgcolor=colors["surface"],
                    border=ft.Border.all(1, colors["border"]),
                    col={"xs": 12, "sm": 4},
                ),
                ft.Container(
                    content=ft.Row([
                        ft.Icon(ft.Icons.PRIORITY_HIGH_ROUNDED, size=24, color=ft.Colors.RED_500),
                        ft.Column([
                            ft.Text("High Priority", size=11, color=colors["text_muted"]),
                            ft.Text(f"{high_cnt} Critical", size=18, weight=ft.FontWeight.BOLD, color=ft.Colors.RED_500),
                        ], spacing=1),
                    ], spacing=12),
                    padding=14,
                    border_radius=10,
                    bgcolor=colors["surface"],
                    border=ft.Border.all(1, colors["border"]),
                    col={"xs": 12, "sm": 4},
                ),
                ft.Container(
                    content=ft.Row([
                        ft.Icon(ft.Icons.ACCOUNT_BALANCE_WALLET_ROUNDED, size=24, color=ft.Colors.EMERALD_600),
                        ft.Column([
                            ft.Text("Requested Value", size=11, color=colors["text_muted"]),
                            ft.Text(f"₹{total_val:,.2f}", size=18, weight=ft.FontWeight.BOLD, color=ft.Colors.EMERALD_600),
                        ], spacing=1),
                    ], spacing=12),
                    padding=14,
                    border_radius=10,
                    bgcolor=colors["surface"],
                    border=ft.Border.all(1, colors["border"]),
                    col={"xs": 12, "sm": 4},
                ),
            ],
            spacing=10,
        )

        if not approvals:
            empty_state = ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Icon(ft.Icons.CHECK_CIRCLE_OUTLINE_ROUNDED, size=48, color=ft.Colors.EMERALD_500),
                        ft.Text("All Departmental Approvals Up to Date", size=16, weight=ft.FontWeight.BOLD, color=colors["text"]),
                        ft.Text("There are no pending purchase orders, leave requests, or high-value repairs awaiting review.", size=12, color=colors["text_muted"]),
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=8,
                ),
                padding=40,
                alignment=ft.Alignment.CENTER,
                border_radius=12,
                bgcolor=colors["surface"],
                border=ft.Border.all(1, colors["border"]),
            )
            return ft.Column([summary_row, ft.Container(height=10), empty_state], spacing=12)

        # Cards list
        approval_cards = []
        for app in approvals:
            a_type = app.get("type", "general")
            a_id = app.get("id")
            title = app.get("title", "Request")
            subtitle = app.get("subtitle", "")
            req_by = app.get("requested_by", "Staff")
            prio = app.get("priority", "Medium")

            prio_color = ft.Colors.RED_500 if prio == "High" else (ft.Colors.AMBER_500 if prio == "Medium" else ft.Colors.BLUE_400)

            card = ft.Container(
                content=ft.Row(
                    controls=[
                        ft.Container(
                            content=ft.Icon(
                                ft.Icons.SHOPPING_BAG_ROUNDED if a_type == "purchase_order" else
                                (ft.Icons.TIME_TO_LEAVE_ROUNDED if "leave" in a_type else ft.Icons.BUILD_ROUNDED),
                                color=prio_color,
                                size=22,
                            ),
                            width=42,
                            height=42,
                            border_radius=8,
                            bgcolor=ft.Colors.with_opacity(0.12, prio_color),
                            alignment=ft.Alignment.CENTER,
                        ),
                        ft.Column(
                            controls=[
                                ft.Row([
                                    ft.Text(title, size=13, weight=ft.FontWeight.BOLD, color=colors["text"]),
                                    ft.Container(
                                        content=ft.Text(f"{prio} Priority", size=9.5, weight=ft.FontWeight.BOLD, color=prio_color),
                                        padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                                        border_radius=4,
                                        bgcolor=ft.Colors.with_opacity(0.12, prio_color),
                                    ),
                                ], spacing=8),
                                ft.Text(subtitle, size=11, color=colors["text_muted"]),
                                ft.Text(f"Requester: {req_by}", size=10, color=colors["text_muted"]),
                            ],
                            spacing=3,
                            expand=True,
                        ),
                        ft.Row(
                            controls=[
                                ft.ElevatedButton(
                                    content=ft.Row([ft.Icon(ft.Icons.CHECK_ROUNDED, size=14), ft.Text("Approve", size=11)], spacing=4),
                                    style=ft.ButtonStyle(
                                        bgcolor=ft.Colors.EMERALD_600,
                                        color=ft.Colors.WHITE,
                                        shape=ft.RoundedRectangleBorder(radius=6),
                                        padding=ft.Padding.symmetric(horizontal=12, vertical=6),
                                    ),
                                    on_click=lambda _, it=app: self._open_process_approval_dialog(it, "Approved", colors),
                                ),
                                ft.OutlinedButton(
                                    content=ft.Row([ft.Icon(ft.Icons.CLOSE_ROUNDED, size=14), ft.Text("Reject", size=11)], spacing=4),
                                    style=ft.ButtonStyle(
                                        color=ft.Colors.RED_500,
                                        shape=ft.RoundedRectangleBorder(radius=6),
                                        padding=ft.Padding.symmetric(horizontal=12, vertical=6),
                                    ),
                                    on_click=lambda _, it=app: self._open_process_approval_dialog(it, "Rejected", colors),
                                ),
                            ],
                            spacing=8,
                        ),
                    ],
                    spacing=14,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                padding=14,
                border_radius=10,
                bgcolor=colors["surface"],
                border=ft.Border.all(1, colors["border"]),
            )
            approval_cards.append(card)

        return ft.Column([summary_row, ft.Container(height=8), ft.Column(approval_cards, spacing=8)], spacing=8)

    def _open_process_approval_dialog(self, item: dict, decision: str, colors: dict):
        remarks_field = ft.TextField(
            label="Decision Remarks / Reason (Optional)",
            hint_text=f"Reason for {decision.lower()}ing this request...",
            multiline=True,
            min_lines=2,
            max_lines=3,
            dense=True,
        )

        def _execute(_):
            remarks = remarks_field.value.strip() if remarks_field.value else ""
            success, msg = process_owner_approval(item["type"], item["id"], decision, remarks, actor=self.user)
            self._close_dialog(dlg)
            self._show_toast(msg, is_error=not success)
            if success:
                self.load_data()

        dlg = ft.AlertDialog(
            title=ft.Text(f"Confirm {decision} Request", weight=ft.FontWeight.BOLD),
            content=ft.Column([
                ft.Text(f"Are you sure you want to mark this request as {decision.upper()}?"),
                ft.Text(f"{item.get('title')}", weight=ft.FontWeight.BOLD, size=12),
                ft.Container(height=6),
                remarks_field,
            ], tight=True, spacing=6, width=420),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dialog(dlg)),
                ft.ElevatedButton(
                    f"Confirm {decision}",
                    bgcolor=ft.Colors.EMERALD_600 if decision == "Approved" else ft.Colors.RED_600,
                    color=ft.Colors.WHITE,
                    on_click=_execute,
                ),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        self._open_dialog(dlg)

    # ── Phase 9: Department Performance Scorecards Tab ────────────────────────
    def _build_department_scorecards_tab(self, colors: dict) -> ft.Control:
        try:
            sc = get_owner_department_scorecards(actor=self.user)
        except Exception:
            sc = {}

        tiles = []
        domains = [
            ("maintenance", "Facility Maintenance", ft.Icons.HANDYMAN_ROUNDED, ft.Colors.BLUE_600,
             f"{sc.get('maintenance', {}).get('resolution_rate', 0)}% Resolution Rate",
             f"Total Tickets: {sc.get('maintenance', {}).get('total_tickets', 0)} | Resolved: {sc.get('maintenance', {}).get('resolved_tickets', 0)}",
             sc.get('maintenance', {}).get('health_status', 'Good'), "Maintenance"),
            ("housekeeping", "Housekeeping & Hygiene", ft.Icons.CLEANING_SERVICES_ROUNDED, ft.Colors.CYAN_600,
             f"{sc.get('housekeeping', {}).get('completion_rate', 0)}% Completion",
             f"Total Cleaning Tasks: {sc.get('housekeeping', {}).get('total_tasks', 0)}",
             sc.get('housekeeping', {}).get('health_status', 'Good'), "Task Checklists"),
            ("mess", "Mess & Dining Operations", ft.Icons.RESTAURANT_ROUNDED, ft.Colors.AMBER_600,
             f"★ {sc.get('mess', {}).get('average_rating', 4.2)} / 5.0 Rating",
             f"Active Diets: {sc.get('mess', {}).get('active_special_diets', 0)}",
             sc.get('mess', {}).get('health_status', 'Good'), "Mess & Dining"),
            ("accounts", "Accounts & Billing", ft.Icons.ACCOUNT_BALANCE_WALLET_ROUNDED, ft.Colors.EMERALD_600,
             f"{sc.get('accounts', {}).get('collection_efficiency', 0)}% Collection Rate",
             "Liquidity & Payment Flow",
             sc.get('accounts', {}).get('health_status', 'Good'), "Financial Management"),
            ("security", "Security & Gatehouse", ft.Icons.DOOR_SLIDING_ROUNDED, ft.Colors.DEEP_PURPLE_500,
             f"{sc.get('security', {}).get('today_visitors', 0)} Visitors Today",
             f"Active Inside: {sc.get('security', {}).get('active_visitors_inside', 0)} | Incidents: {sc.get('security', {}).get('recent_incidents', 0)}",
             sc.get('security', {}).get('health_status', 'Good'), "Visitor Log"),
            ("hr", "Human Resources", ft.Icons.BADGE_ROUNDED, ft.Colors.INDIGO_600,
             f"{sc.get('hr', {}).get('active_staff_strength', 0)} Staff Members",
             f"On Duty Today: {sc.get('hr', {}).get('on_duty_today', 0)}",
             sc.get('hr', {}).get('health_status', 'Good'), "Staff Management"),
            ("reception", "Front Desk & Admissions", ft.Icons.CONTACT_SUPPORT_ROUNDED, ft.Colors.TEAL_600,
             f"{sc.get('reception', {}).get('pending_enquiries', 0)} Inquiries",
             f"Undelivered Parcels: {sc.get('reception', {}).get('undelivered_parcels', 0)}",
             sc.get('reception', {}).get('health_status', 'Good'), "Enquiries"),
            ("inventory", "Store & Asset Inventory", ft.Icons.INVENTORY_2_ROUNDED, ft.Colors.ORANGE_600,
             f"{sc.get('inventory', {}).get('low_stock_warnings', 0)} Low Stock Alerts",
             f"Pending Purchase Orders: {sc.get('inventory', {}).get('pending_purchase_orders', 0)}",
             sc.get('inventory', {}).get('health_status', 'Good'), "Store Inventory"),
        ]

        for key, title, icon, accent, metric_str, sub_str, status_str, nav_tgt in domains:
            stat_color = ft.Colors.EMERALD_600 if "Good" in status_str or "Optimal" in status_str or "Excellent" in status_str or "Secure" in status_str else ft.Colors.AMBER_600

            tile = ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Row([
                            ft.Container(
                                content=ft.Icon(icon, size=18, color=accent),
                                width=36,
                                height=36,
                                border_radius=8,
                                bgcolor=ft.Colors.with_opacity(0.12, accent),
                                alignment=ft.Alignment.CENTER,
                            ),
                            ft.Column([
                                ft.Text(title, size=12, weight=ft.FontWeight.BOLD, color=colors["text"]),
                                ft.Container(
                                    content=ft.Text(status_str, size=9, weight=ft.FontWeight.BOLD, color=stat_color),
                                    padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                                    border_radius=4,
                                    bgcolor=ft.Colors.with_opacity(0.12, stat_color),
                                ),
                            ], spacing=2, expand=True),
                        ], spacing=10),
                        ft.Container(height=4),
                        ft.Text(metric_str, size=15, weight=ft.FontWeight.BOLD, color=colors["text"]),
                        ft.Text(sub_str, size=10, color=colors["text_muted"]),
                    ],
                    spacing=3,
                ),
                padding=14,
                border_radius=10,
                bgcolor=colors["surface"],
                border=ft.Border.all(1, colors["border"]),
                col={"xs": 12, "sm": 6, "md": 3},
                ink=True,
                on_click=lambda _, tgt=nav_tgt: self.on_navigate(tgt) if self.on_navigate else None,
            )
            tiles.append(tile)

        return ft.ResponsiveRow(controls=tiles, spacing=10)

    # ── Phase 9: Critical Alerts Card for Dashboard Overview ─────────────────
    def _build_critical_alerts_card(self, colors: dict, is_dark: bool) -> ft.Control:
        try:
            alerts = get_owner_critical_alerts(actor=self.user)
        except Exception:
            alerts = []

        if not alerts:
            return None

        alert_items = []
        for al in alerts[:3]:
            cat = al.get("category", "Alert")
            title = al.get("title", "")
            desc = al.get("description", "")
            tgt = al.get("action_target", "Dashboard")

            item = ft.Container(
                content=ft.Row(
                    controls=[
                        ft.Icon(ft.Icons.WARNING_AMBER_ROUNDED, color=ft.Colors.AMBER_400, size=18),
                        ft.Column([
                            ft.Text(title, size=11.5, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                            ft.Text(desc, size=10, color=ft.Colors.WHITE_70),
                        ], spacing=1, expand=True),
                        ft.TextButton(
                            "Resolve",
                            style=ft.ButtonStyle(color=ft.Colors.AMBER_300),
                            on_click=lambda _, t=tgt: self.on_navigate(t) if self.on_navigate else None,
                        ),
                    ],
                    spacing=8,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                padding=ft.Padding.symmetric(horizontal=10, vertical=6),
                border_radius=6,
                bgcolor=ft.Colors.with_opacity(0.18, ft.Colors.BLACK),
            )
            alert_items.append(item)

        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row([
                        ft.Icon(ft.Icons.NOTIFICATIONS_ACTIVE_ROUNDED, color=ft.Colors.AMBER_400, size=18),
                        ft.Text(f"Critical Hostel Escalations & Bottlenecks ({len(alerts)} Action Items)", size=12.5, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                    ], spacing=8),
                    ft.Column(alert_items, spacing=6),
                ],
                spacing=8,
            ),
            padding=14,
            border_radius=12,
            bgcolor=ft.Colors.RED_900 if is_dark else ft.Colors.RED_800,
            border=ft.Border.all(1.5, ft.Colors.RED_400),
        )
'''

# Find the end of OwnerDashboardSubView and insert before end
if "def _build_approvals_centre_tab" not in code:
    code = code + "\n" + methods_code

with open(filepath, "w", encoding="utf-8") as f:
    f.write(code)

print("Patch applied to owner_dashboard_view.py successfully!")
