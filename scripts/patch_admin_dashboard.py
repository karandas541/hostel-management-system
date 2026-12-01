"""
Script to patch dashboard_view.py with Phase 9 Admin/Warden Control Centre:
Operations Checklist, Department Tasks, Approvals Centre routing, and Scorecards routing.
"""

import os

filepath = os.path.join("flet_views", "dashboard_view.py")
with open(filepath, "r", encoding="utf-8") as f:
    code = f.read()

# 1. Update MENU_ICONS
old_icons_marker = '"Activity Logs": ft.Icons.HISTORY_ROUNDED,'
new_icons = """    "Activity Logs": ft.Icons.HISTORY_ROUNDED,
    # Phase 9 ERP Central Command
    "Approvals Centre": ft.Icons.VERIFIED_ROUNDED,
    "Department Scorecards": ft.Icons.ASSESSMENT_ROUNDED,
    "Operations Checklist": ft.Icons.CHECKLIST_RTL_ROUNDED,
    "Department Tasks": ft.Icons.ASSIGNMENT_ROUNDED,"""

if old_icons_marker in code and "Approvals Centre" not in code:
    code = code.replace(old_icons_marker, new_icons, 1)

# 2. Update load_view routing
old_routing_marker = 'elif view_name == "Quality Dashboard":'
new_routing = """elif view_name == "Approvals Centre":
            from flet_views.owner_dashboard_view import OwnerDashboardSubView
            self.content_area.content = OwnerDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme, mode="approvals")
        elif view_name == "Department Scorecards":
            from flet_views.owner_dashboard_view import OwnerDashboardSubView
            self.content_area.content = OwnerDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme, mode="scorecards")
        elif view_name == "Operations Checklist":
            self.content_area.content = self._build_operations_checklist_view()
        elif view_name == "Department Tasks":
            self.content_area.content = self._build_department_tasks_view()
        elif view_name == "Quality Dashboard":"""

if old_routing_marker in code and 'view_name == "Operations Checklist"' not in code:
    code = code.replace(old_routing_marker, new_routing, 1)

# 3. Update _build_dashboard_content for Admin
old_scroll_items = """        if self.user.get("role") == "admin":
            att_section = self._build_warden_attendance_movement_section(colors, is_dark)
            maint_section = self._build_warden_maintenance_financial_section(colors, is_dark)
            tqm_banner = self._build_tqm_banner(stats, colors)
            mess_banner = self._build_mess_preview_banner(colors)
            announcements_card = self._build_announcements_card(colors)
            scroll_items.extend([
                ft.Container(height=16),
                att_section,
                ft.Container(height=16),
                maint_section,
                ft.Container(height=16),
                tqm_banner,
                ft.Container(height=14),
                mess_banner,
            ])"""

new_scroll_items = """        if self.user.get("role") == "admin":
            checklist_card = self._build_warden_checklist_section(colors, is_dark)
            dept_tasks_card = self._build_warden_department_tasks_section(colors, is_dark)
            att_section = self._build_warden_attendance_movement_section(colors, is_dark)
            maint_section = self._build_warden_maintenance_financial_section(colors, is_dark)
            tqm_banner = self._build_tqm_banner(stats, colors)
            mess_banner = self._build_mess_preview_banner(colors)
            announcements_card = self._build_announcements_card(colors)
            scroll_items.extend([
                ft.Container(height=14),
                checklist_card,
                ft.Container(height=14),
                dept_tasks_card,
                ft.Container(height=16),
                att_section,
                ft.Container(height=16),
                maint_section,
                ft.Container(height=16),
                tqm_banner,
                ft.Container(height=14),
                mess_banner,
            ])"""

if old_scroll_items in code:
    code = code.replace(old_scroll_items, new_scroll_items, 1)

# 4. Append helper methods for checklist and department tasks
methods_code = '''
    # ── Phase 9: Warden Operations Checklist Section ──────────────────────────
    def _build_warden_checklist_section(self, colors: dict, is_dark: bool) -> ft.Control:
        from services.erp_integration_service import get_daily_checklist, toggle_daily_checklist_item

        try:
            items = get_daily_checklist(actor=self.user)
        except Exception:
            items = []

        total_cnt = len(items)
        done_cnt = sum(1 for it in items if it.get("is_completed"))
        pct = int((done_cnt / total_cnt * 100)) if total_cnt > 0 else 0

        chk_controls = []
        for it in items:
            key = it.get("item_key")
            title = it.get("title")
            cat = it.get("category")
            is_done = it.get("is_completed")

            def _on_change(e, item_k=key):
                toggle_daily_checklist_item(item_k, e.control.value, actor=self.user)
                self.load_view("Dashboard")

            chk_controls.append(
                ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Checkbox(
                                value=is_done,
                                on_change=_on_change,
                                active_color=ft.Colors.EMERALD_600,
                            ),
                            ft.Column([
                                ft.Text(
                                    title,
                                    size=12,
                                    weight=ft.FontWeight.W_500,
                                    color=colors["text_muted"] if is_done else colors["text"],
                                    style=ft.TextStyle(decoration=ft.TextDecoration.LINE_THROUGH if is_done else None),
                                ),
                                ft.Text(cat, size=9.5, color=colors["text_muted"]),
                            ], spacing=1, expand=True),
                        ],
                        spacing=8,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    padding=ft.Padding.symmetric(horizontal=8, vertical=4),
                    border_radius=6,
                    bgcolor=ft.Colors.with_opacity(0.04, ft.Colors.BLACK) if not is_done else ft.Colors.with_opacity(0.05, ft.Colors.EMERALD_500),
                )
            )

        header_row = ft.Row(
            controls=[
                ft.Row([
                    ft.Icon(ft.Icons.CHECKLIST_RTL_ROUNDED, color=ft.Colors.INDIGO_600 if not is_dark else ft.Colors.INDIGO_400, size=20),
                    ft.Text("Daily Operational Inspection Checklist", size=14, weight=ft.FontWeight.BOLD, color=colors["text"]),
                ], spacing=8),
                ft.Container(
                    content=ft.Text(f"{done_cnt}/{total_cnt} Completed ({pct}%)", size=10.5, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                    padding=ft.Padding.symmetric(horizontal=8, vertical=3),
                    border_radius=6,
                    bgcolor=ft.Colors.EMERALD_600 if pct == 100 else ft.Colors.INDIGO_600,
                ),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        )

        return ft.Container(
            content=ft.Column(
                controls=[
                    header_row,
                    ft.ProgressBar(value=pct / 100.0, color=ft.Colors.EMERALD_500, bgcolor=colors["border"]),
                    ft.ResponsiveRow(
                        controls=[
                            ft.Container(content=c, col={"xs": 12, "md": 6}) for c in chk_controls
                        ],
                        spacing=6,
                    ),
                ],
                spacing=10,
            ),
            padding=16,
            border_radius=12,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, colors["border"]),
        )

    # ── Phase 9: Warden Department Tasks & Pending Escalations Section ────────
    def _build_warden_department_tasks_section(self, colors: dict, is_dark: bool) -> ft.Control:
        from services.erp_integration_service import get_department_scorecards, get_critical_alerts

        try:
            alerts = get_critical_alerts(actor=self.user)
            sc = get_department_scorecards(actor=self.user)
        except Exception:
            alerts = []
            sc = {}

        task_tiles = [
            ("Unresolved Complaints", f"{sc.get('maintenance', {}).get('total_tickets', 0) - sc.get('maintenance', {}).get('resolved_tickets', 0)} Active", ft.Icons.HANDYMAN_ROUNDED, ft.Colors.ORANGE_600, "Complaints"),
            ("Housekeeping Inspections", f"{sc.get('housekeeping', {}).get('total_tasks', 0) - sc.get('housekeeping', {}).get('completed_tasks', 0)} Pending", ft.Icons.CLEANING_SERVICES_ROUNDED, ft.Colors.CYAN_600, "Quality Dashboard"),
            ("Active Gate Visitors", f"{sc.get('security', {}).get('active_visitors_inside', 0)} Inside", ft.Icons.DOOR_SLIDING_ROUNDED, ft.Colors.PURPLE_600, "Attendance"),
            ("Dining Reviews & Diets", f"{sc.get('mess', {}).get('active_special_diets', 0)} Diets", ft.Icons.RESTAURANT_ROUNDED, ft.Colors.AMBER_600, "Mess Menu"),
        ]

        cards = []
        for label, val_str, icon, col, nav_tgt in task_tiles:
            cards.append(
                ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Icon(icon, size=20, color=col),
                            ft.Column([
                                ft.Text(label, size=11, color=colors["text_muted"]),
                                ft.Text(val_str, size=13, weight=ft.FontWeight.BOLD, color=colors["text"]),
                            ], spacing=1, expand=True),
                            ft.Icon(ft.Icons.ARROW_FORWARD_IOS_ROUNDED, size=12, color=colors["text_muted"]),
                        ],
                        spacing=8,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    padding=10,
                    border_radius=8,
                    bgcolor=colors["surface_alt"],
                    border=ft.Border.all(1, colors["border"]),
                    col={"xs": 12, "sm": 6, "md": 3},
                    ink=True,
                    on_click=lambda _, t=nav_tgt: self.load_view(t),
                )
            )

        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row([
                        ft.Icon(ft.Icons.TASK_ALT_ROUNDED, color=ft.Colors.INDIGO_600 if not is_dark else ft.Colors.INDIGO_400, size=18),
                        ft.Text("Departmental Operations & Task Telemetry", size=13.5, weight=ft.FontWeight.BOLD, color=colors["text"]),
                    ], spacing=6),
                    ft.ResponsiveRow(controls=cards, spacing=8),
                ],
                spacing=10,
            ),
            padding=14,
            border_radius=12,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, colors["border"]),
        )

    def _build_operations_checklist_view(self) -> ft.Control:
        is_dark = self.app_page.theme_mode == ft.ThemeMode.DARK
        colors = get_colors(is_dark)
        checklist = self._build_warden_checklist_section(colors, is_dark)
        return ft.Column([
            ft.Text("Hostel Daily Operations & Inspection Checklist", size=18, weight=ft.FontWeight.BOLD, color=colors["text"]),
            ft.Text("Systematic daily verification roster across dining, sanitation, security, and attendance.", size=12, color=colors["text_muted"]),
            ft.Container(height=10),
            checklist,
        ], spacing=8, expand=True, scroll=ft.ScrollMode.AUTO)

    def _build_department_tasks_view(self) -> ft.Control:
        is_dark = self.app_page.theme_mode == ft.ThemeMode.DARK
        colors = get_colors(is_dark)
        tasks = self._build_warden_department_tasks_section(colors, is_dark)
        return ft.Column([
            ft.Text("Cross-Departmental Tasks & Escalations", size=18, weight=ft.FontWeight.BOLD, color=colors["text"]),
            ft.Text("Central monitoring of open work orders, security desk entries, and meal dietary needs.", size=12, color=colors["text_muted"]),
            ft.Container(height=10),
            tasks,
        ], spacing=8, expand=True, scroll=ft.ScrollMode.AUTO)
'''

if "def _build_warden_checklist_section" not in code:
    code = code + "\n" + methods_code

with open(filepath, "w", encoding="utf-8") as f:
    f.write(code)

print("Patch applied to dashboard_view.py successfully!")
