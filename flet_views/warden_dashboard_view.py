"""
Warden Dashboard View: Daily Hostel Operations Control Centre.
Connects all 11 operational departments: Students, Security, Reception, Mess,
Maintenance, Housekeeping, HR, Inventory, Parents, Accounts (read-only dues oversight),
and Owner communication.
Enforces strict role-based authorization (Warden cannot modify financial ledgers,
view confidential payroll details, or bypass Owner approval thresholds >₹2,500 maintenance, >₹5,000 purchases).
"""

import flet as ft
from datetime import datetime, date
from flet_views.theme import get_colors, build_responsive_table
from services.warden_service import (
    get_warden_operations_overview,
    get_warden_department_hub_summary,
    get_warden_pending_leaves,
    warden_approve_student_leave,
    warden_reject_student_leave,
    get_warden_unassigned_complaints,
    warden_convert_complaint_to_work_order,
    get_warden_unallocated_students,
    warden_onboard_admitted_student,
    warden_create_material_requisition,
    warden_issue_department_directive,
    submit_warden_report_to_owner,
    get_warden_room_change_requests,
    get_warden_student_documents,
    warden_verify_student_document,
)
from services.erp_integration_service import (
    get_daily_checklist,
    toggle_daily_checklist_item,
    get_recent_activity_timeline,
    get_hostel_violations,
    record_hostel_violation,
    resolve_hostel_violation,
    process_approval,
)


class WardenDashboardSubView(ft.Column):
    def __init__(self, page: ft.Page, user: dict, on_navigate=None, toggle_theme_fn=None, mode: str = "dashboard", initial_tab: int = 0):
        super().__init__()
        self.app_page = page
        self.user = user
        self.on_navigate = on_navigate
        self.toggle_theme_fn = toggle_theme_fn
        self.mode = mode.lower().strip()
        self.initial_tab = initial_tab

        self.expand = True
        self.spacing = 16
        self.scroll = ft.ScrollMode.AUTO

        self.overview = {}
        self.hub_departments = []
        self.content_container = ft.Column(spacing=16)
        self.controls = [self.content_container]

        self.load_data()

    def load_data(self):
        try:
            self.overview = get_warden_operations_overview(actor=self.user)
            self.hub_departments = get_warden_department_hub_summary(actor=self.user)
            self._render_view()
        except Exception as e:
            self.content_container.controls = [
                ft.Container(
                    content=ft.Column(
                        controls=[
                            ft.Icon(ft.Icons.ERROR_OUTLINE_ROUNDED, size=48, color=ft.Colors.RED_400),
                            ft.Text("Could not load Warden Operations Control Centre.", size=16, weight=ft.FontWeight.BOLD),
                            ft.Text(str(e), size=12, color=ft.Colors.RED_300),
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=8,
                    ),
                    padding=40,
                    alignment=ft.Alignment.CENTER,
                )
            ]
            if self.app_page:
                self.app_page.update()

    def _render_view(self):
        is_dark = self.app_page.theme_mode == ft.ThemeMode.DARK
        colors = get_colors(is_dark)

        if self.mode in ("departments", "hub", "department_hub"):
            header = self._build_section_header(
                "Hostel Operations Command Hub",
                "Direct centralized monitoring and coordination across all 11 operational departments.",
                colors,
                is_dark,
            )
            dept_tab = self._build_department_hub_tab(colors, is_dark)
            self.content_container.controls = [header, dept_tab, ft.Container(height=32)]

        elif self.mode in ("workflows", "actions", "cross_dept"):
            header = self._build_section_header(
                "Cross-Department Workflow Centre",
                "Execute synchronized workflows: Leave approvals, maintenance dispatch, bed allocations, and material requests.",
                colors,
                is_dark,
            )
            workflow_tab = self._build_workflow_centre_tab(colors, is_dark)
            self.content_container.controls = [header, workflow_tab, ft.Container(height=32)]

        elif self.mode in ("checklist", "operations_checklist"):
            header = self._build_section_header(
                "Daily Hostel Operations Checklist",
                "Supervisory routine for morning inspection, meal check, gate audit, curfew lockup, and sanitation.",
                colors,
                is_dark,
            )
            checklist_tab = self._build_checklist_tab(colors, is_dark)
            self.content_container.controls = [header, checklist_tab, ft.Container(height=32)]

        else:
            # Executive Daily Operations Overview (Default Dashboard)
            header_banner = self._build_header_banner(colors, is_dark)
            kpi_cards = self._build_kpi_cards(colors, is_dark)
            dept_hub = self._build_department_hub_section(colors, is_dark)
            checklist_section = self._build_checklist_tab(colors, is_dark, compact=True)
            activity_section = self._build_recent_activity_section(colors, is_dark)

            self.content_container.controls = [
                header_banner,
                kpi_cards,
                dept_hub,
                checklist_section,
                activity_section,
                ft.Container(height=8),
            ]

        if self.app_page:
            self.app_page.update()

    def _open_dialog(self, dlg: ft.AlertDialog):
        if not self.app_page:
            return
        if hasattr(self.app_page, "show_dialog"):
            self.app_page.show_dialog(dlg)
        else:
            if dlg not in self.app_page.overlay:
                self.app_page.overlay.append(dlg)
            dlg.open = True
            self.app_page.update()

    def _close_dialog(self, dlg: ft.AlertDialog):
        if not self.app_page:
            return
        dlg.open = False
        if hasattr(self.app_page, "pop_dialog"):
            try:
                self.app_page.pop_dialog()
            except Exception:
                pass
        self.app_page.update()

    def _toast(self, message: str, ok: bool = True):
        if not self.app_page:
            return
        sb = ft.SnackBar(
            content=ft.Text(message, color=ft.Colors.WHITE),
            bgcolor=ft.Colors.GREEN_700 if ok else ft.Colors.RED_700,
        )
        if hasattr(self.app_page, "show_dialog"):
            self.app_page.show_dialog(sb)
        else:
            self.app_page.snack_bar = sb
            sb.open = True
            self.app_page.update()

    def _build_section_header(self, title: str, subtitle: str, colors: dict, is_dark: bool) -> ft.Control:
        return ft.Container(
            content=ft.Row(
                controls=[
                    ft.Column([
                        ft.Text(title, size=18, weight=ft.FontWeight.BOLD, color=colors["text"]),
                        ft.Text(subtitle, size=11.5, color=colors["text_muted"]),
                    ], spacing=2, expand=True),
                    ft.FilledButton(
                        content=ft.Row([ft.Icon(ft.Icons.DASHBOARD_ROUNDED, size=14), ft.Text("Overview", size=11)], spacing=4),
                        style=ft.ButtonStyle(bgcolor=colors["surface_alt"], color=colors["text"]),
                        on_click=lambda _: setattr(self, "mode", "dashboard") or self._render_view(),
                    ),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            padding=ft.Padding.only(bottom=8),
        )

    # ── Executive Header Banner ──────────────────────────────────────────────
    def _build_header_banner(self, colors: dict, is_dark: bool) -> ft.Control:
        raw_name = self.user.get("full_name") or self.user.get("username") or "Karan Verma"
        clean_name = raw_name.replace("(Hostel Warden)", "").replace("(Chief Warden)", "").strip()
        hour = datetime.now().hour
        greeting = "Good morning" if hour < 12 else "Good afternoon" if hour < 17 else "Good evening"
        initials = "".join([part[0] for part in clean_name.split()[:2]]).upper() or "KV"

        avatar = ft.Stack(
            controls=[
                ft.Container(
                    content=ft.Text(initials, size=17, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                    width=48,
                    height=48,
                    border_radius=24,
                    bgcolor=ft.Colors.INDIGO_700,
                    alignment=ft.Alignment.CENTER,
                ),
                ft.Container(
                    content=ft.Icon(ft.Icons.SHIELD_ROUNDED, size=13, color=ft.Colors.AMBER_400),
                    width=20,
                    height=20,
                    border_radius=10,
                    bgcolor=ft.Colors.INDIGO_900,
                    alignment=ft.Alignment.CENTER,
                    left=28,
                    top=28,
                ),
            ],
            width=48,
            height=48,
        )

        badge = ft.Container(
            content=ft.Row(
                controls=[
                    ft.Icon(ft.Icons.ADMIN_PANEL_SETTINGS_ROUNDED, size=12, color=ft.Colors.INDIGO_700 if not is_dark else ft.Colors.INDIGO_300),
                    ft.Text("CHIEF WARDEN • OPERATIONS CONTROL", size=10, weight=ft.FontWeight.BOLD, color=ft.Colors.INDIGO_900 if not is_dark else ft.Colors.INDIGO_200),
                ],
                spacing=4,
                tight=True,
            ),
            padding=ft.Padding.symmetric(horizontal=8, vertical=3),
            border_radius=6,
            bgcolor=ft.Colors.INDIGO_50 if not is_dark else ft.Colors.with_opacity(0.2, ft.Colors.INDIGO_500),
            border=ft.Border.all(1, ft.Colors.INDIGO_300),
        )

        status_pill = ft.Container(
            content=ft.Row(
                controls=[
                    ft.Container(width=7, height=7, border_radius=3.5, bgcolor=ft.Colors.GREEN_500),
                    ft.Text("Live 24/7 Telemetry", size=10, weight=ft.FontWeight.W_500, color=ft.Colors.GREEN_700 if not is_dark else ft.Colors.GREEN_300),
                ],
                spacing=5,
                tight=True,
            ),
            padding=ft.Padding.symmetric(horizontal=7, vertical=2.5),
            border_radius=10,
            bgcolor=ft.Colors.GREEN_50 if not is_dark else ft.Colors.with_opacity(0.15, ft.Colors.GREEN_500),
        )

        title_col = ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Text(f"{greeting}, Warden {clean_name}", size=19, weight=ft.FontWeight.BOLD, color=colors["text"]),
                        badge,
                        status_pill,
                    ],
                    spacing=8,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    wrap=True,
                ),
                ft.Text(
                    "Daily Operations Command Centre • Monitoring 11 Departments, Resident Care & Campus Discipline",
                    size=11.5,
                    color=colors["text_muted"],
                ),
            ],
            spacing=3,
            expand=True,
        )

        # Compact Header Actions
        btn_actions = ft.FilledButton(
            content=ft.Row([ft.Icon(ft.Icons.RULE_ROUNDED, size=14), ft.Text("Workflows", size=11, weight=ft.FontWeight.BOLD)], spacing=4, tight=True),
            style=ft.ButtonStyle(bgcolor=ft.Colors.TEAL_600, color=ft.Colors.WHITE, shape=ft.RoundedRectangleBorder(radius=6)),
            on_click=lambda _: setattr(self, "mode", "workflows") or self._render_view(),
        )

        btn_report = ft.OutlinedButton(
            content=ft.Row([ft.Icon(ft.Icons.SEND_ROUNDED, size=14), ft.Text("Brief Owner", size=11)], spacing=4, tight=True),
            style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=6)),
            on_click=lambda _: self._open_report_dialog(colors),
        )

        return ft.Container(
            content=ft.Row(
                [avatar, title_col, ft.Row([btn_actions, btn_report], spacing=8, tight=True)],
                spacing=12,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            padding=16,
            border_radius=12,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, colors["border"]),
        )

    # ── Critical Alerts Card ─────────────────────────────────────────────────
    def _build_critical_alerts_card(self, colors: dict, is_dark: bool) -> ft.Control:
        ov = self.overview
        items = []

        if ov.get("late_count", 0) > 0:
            items.append((
                ft.Icons.RUN_CIRCLE_ROUNDED,
                ft.Colors.RED_400,
                f"{ov['late_count']} Curfew & Late Movement Violations",
                "Students logged returning after curfew deadline. Disciplinary review required.",
                "Security Desk"
            ))

        if ov.get("pending_leaves", 0) > 0:
            items.append((
                ft.Icons.TIME_TO_LEAVE_ROUNDED,
                ft.Colors.AMBER_400,
                f"{ov['pending_leaves']} Student Leave Requests Awaiting Warden Approval",
                "Review student requests, verify parent contact, and generate security gatepasses.",
                "workflows"
            ))

        if ov.get("open_complaints", 0) > 0:
            items.append((
                ft.Icons.HANDYMAN_ROUNDED,
                ft.Colors.ORANGE_400,
                f"{ov['open_complaints']} Open Student Maintenance Complaints",
                "Convert pending student tickets into facility work orders for maintenance staff.",
                "workflows"
            ))

        if ov.get("low_stock_count", 0) > 0:
            items.append((
                ft.Icons.WARNING_ROUNDED,
                ft.Colors.AMBER_300,
                f"{ov['low_stock_count']} Store Items Below Minimum Stock Threshold",
                "Material supplies in pantry/cleaning store need replenishment requisitions.",
                "Inventory & Store"
            ))

        if not items:
            return None

        alert_cards = []
        for icon, col, title, desc, route in items[:3]:
            card = ft.Container(
                content=ft.Row([
                    ft.Icon(icon, color=col, size=18),
                    ft.Column([
                        ft.Text(title, size=11.5, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                        ft.Text(desc, size=10, color=ft.Colors.WHITE_70),
                    ], spacing=1, expand=True),
                    ft.TextButton(
                        "Review",
                        style=ft.ButtonStyle(color=ft.Colors.AMBER_300),
                        on_click=lambda _, r=route: setattr(self, "mode", "workflows") or self._render_view() if r == "workflows" else (self.on_navigate(r) if self.on_navigate else None),
                    ),
                ], spacing=8, vertical_alignment=ft.CrossAxisAlignment.CENTER),
                padding=ft.Padding.symmetric(horizontal=10, vertical=6),
                border_radius=6,
                bgcolor=ft.Colors.with_opacity(0.18, ft.Colors.BLACK),
            )
            alert_cards.append(card)

        return ft.Container(
            content=ft.Column([
                ft.Row([
                    ft.Icon(ft.Icons.NOTIFICATION_IMPORTANT_ROUNDED, color=ft.Colors.AMBER_400, size=18),
                    ft.Text(f"Warden Operational Priorities ({len(items)} Action Items)", size=12.5, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                ], spacing=8),
                ft.Column(alert_cards, spacing=6),
            ], spacing=8),
            padding=14,
            border_radius=12,
            bgcolor=ft.Colors.BLUE_GREY_900 if is_dark else ft.Colors.BLUE_GREY_800,
            border=ft.Border.all(1.5, ft.Colors.INDIGO_400),
        )

    # ── Operational KPI Cards ────────────────────────────────────────────────
    def _build_kpi_cards(self, colors: dict, is_dark: bool) -> ft.Control:
        ov = self.overview
        kpis = [
            ("Occupancy Rate", f"{ov.get('occupancy_rate', 0)}%", f"{ov.get('occupied_beds', 0)} / {ov.get('total_capacity', 0)} Beds Occupied", ft.Icons.HOTEL_ROUNDED, ft.Colors.INDIGO_600, "Rooms"),
            ("Residents Inside", f"{ov.get('inside_count', 0)}", f"Active students safely inside campus", ft.Icons.CHECK_CIRCLE_ROUNDED, ft.Colors.GREEN_600, "Attendance"),
            ("Outside Campus", f"{ov.get('outside_count', 0)}", f"Students checked out via gatepass", ft.Icons.DIRECTIONS_WALK_ROUNDED, ft.Colors.BLUE_600, "Attendance"),
            ("Curfew & Late Violations", f"{ov.get('late_count', 0)}", f"Active discipline review logs", ft.Icons.WARNING_ROUNDED, ft.Colors.RED_600, "Security Desk"),
            ("Pending Leaves", f"{ov.get('pending_leaves', 0)}", f"Awaiting Warden review & outpass", ft.Icons.TIME_TO_LEAVE_ROUNDED, ft.Colors.AMBER_700, "workflows"),
            ("Open Complaints", f"{ov.get('open_complaints', 0)}", f"{ov.get('active_work_orders', 0)} Work orders in repair", ft.Icons.HANDYMAN_ROUNDED, ft.Colors.ORANGE_600, "Maintenance Desk"),
            ("Mess Headcount", f"{ov.get('today_headcount', 0)}", f"Avg food rating: {ov.get('mess_avg_rating', 4.2)}/5.0", ft.Icons.RESTAURANT_ROUNDED, ft.Colors.CYAN_700, "Mess & Dining"),
            ("Housekeeping Progress", f"{ov.get('cleaned_today', 0)}", f"{ov.get('pending_cleaning', 0)} Rooms scheduled", ft.Icons.CLEANING_SERVICES_ROUNDED, ft.Colors.TEAL_600, "Housekeeping Desk"),
            ("Staff On Duty", f"{ov.get('on_duty_staff', 0)} / {ov.get('total_staff', 0)}", f"Workforce on active roster", ft.Icons.PEOPLE_ROUNDED, ft.Colors.PURPLE_600, "HR & Payroll"),
            ("Fee Dues Monitored", f"₹{ov.get('dues_amount', 0):,.0f}", f"{ov.get('dues_count', 0)} Unpaid student records", ft.Icons.ACCOUNT_BALANCE_WALLET_ROUNDED, ft.Colors.BLUE_GREY_600, "Fees"),
        ]

        cards = []
        for title, val, sub, icon, accent, route in kpis:
            card = ft.Container(
                content=ft.Column([
                    ft.Row([
                        ft.Text(title.upper(), size=10, weight=ft.FontWeight.BOLD, color=colors["text_muted"], expand=True, no_wrap=True),
                        ft.Container(
                            content=ft.Icon(icon, size=16, color=accent),
                            width=30,
                            height=30,
                            border_radius=8,
                            bgcolor=ft.Colors.with_opacity(0.12, accent),
                            alignment=ft.Alignment.CENTER,
                        ),
                    ], vertical_alignment=ft.CrossAxisAlignment.CENTER),
                    ft.Text(val, size=18, weight=ft.FontWeight.BOLD, color=colors["text"]),
                    ft.Text(sub, size=9.5, color=colors["text_muted"], no_wrap=True, overflow=ft.TextOverflow.ELLIPSIS),
                ], spacing=3),
                padding=12,
                border_radius=10,
                bgcolor=colors["surface"],
                border=ft.Border.all(1, colors["border"]),
                col={"xs": 12, "sm": 6, "md": 2.4},
                ink=True,
                on_click=lambda _, r=route: setattr(self, "mode", "workflows") or self._render_view() if r == "workflows" else (self.on_navigate(r) if self.on_navigate else None),
            )
            cards.append(card)

        return ft.ResponsiveRow(controls=cards, spacing=10)

    # ── 11-Department Operational Command Hub ────────────────────────────────
    def _build_department_hub_tab(self, colors: dict, is_dark: bool) -> ft.Control:
        return self._build_department_hub_section(colors, is_dark, full_page=True)

    def _build_department_hub_section(self, colors: dict, is_dark: bool, full_page: bool = False) -> ft.Control:
        cards = []
        for d in self.hub_departments:
            accent = ft.Colors.INDIGO_600 if d["color"] == "#1976D2" else ft.Colors.RED_600 if d["color"] == "#D32F2F" else ft.Colors.PURPLE_600 if d["color"] == "#7B1FA2" else ft.Colors.GREEN_600 if d["color"] == "#388E3C" else ft.Colors.DEEP_PURPLE_600 if d["color"] == "#512DA8" else ft.Colors.CYAN_700 if d["color"] == "#0097A7" else ft.Colors.ORANGE_600 if d["color"] == "#F57C00" else ft.Colors.TEAL_600 if d["color"] == "#00796B" else ft.Colors.AMBER_800 if d["color"] == "#E65100" else ft.Colors.AMBER_700

            icon_map = {
                "school_rounded": ft.Icons.SCHOOL_ROUNDED,
                "shield_rounded": ft.Icons.SHIELD_ROUNDED,
                "support_agent_rounded": ft.Icons.SUPPORT_AGENT_ROUNDED,
                "account_balance_wallet_rounded": ft.Icons.ACCOUNT_BALANCE_WALLET_ROUNDED,
                "family_restroom_rounded": ft.Icons.FAMILY_RESTROOM_ROUNDED,
                "restaurant_rounded": ft.Icons.RESTAURANT_ROUNDED,
                "handyman_rounded": ft.Icons.HANDYMAN_ROUNDED,
                "cleaning_services_rounded": ft.Icons.CLEANING_SERVICES_ROUNDED,
                "people_alt_rounded": ft.Icons.PEOPLE_ALT_ROUNDED,
                "inventory_2_rounded": ft.Icons.INVENTORY_2_ROUNDED,
                "workspace_premium_rounded": ft.Icons.WORKSPACE_PREMIUM_ROUNDED,
            }
            ic = icon_map.get(d["icon"], ft.Icons.BUSINESS_ROUNDED)

            card = ft.Container(
                content=ft.Column([
                    ft.Row([
                        ft.Container(
                            content=ft.Icon(ic, size=18, color=accent),
                            width=36,
                            height=36,
                            border_radius=8,
                            bgcolor=ft.Colors.with_opacity(0.12, accent),
                            alignment=ft.Alignment.CENTER,
                        ),
                        ft.Column([
                            ft.Text(d["name"], size=12.5, weight=ft.FontWeight.BOLD, color=colors["text"]),
                            ft.Text(d["role"], size=10.5, color=accent, weight=ft.FontWeight.W_500),
                        ], spacing=1, expand=True),
                        ft.Container(
                            content=ft.Text(d["status"], size=9, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_600),
                            padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                            border_radius=4,
                            bgcolor=ft.Colors.with_opacity(0.12, ft.Colors.GREEN_600),
                        ),
                    ], spacing=8, vertical_alignment=ft.CrossAxisAlignment.CENTER),
                    ft.Container(height=2),
                    ft.Text(d["desc"], size=10.5, color=colors["text_muted"], max_lines=2, overflow=ft.TextOverflow.ELLIPSIS),
                    ft.Container(expand=True),
                    ft.Row([
                        ft.Column([
                            ft.Text(d["metric"], size=12, weight=ft.FontWeight.BOLD, color=colors["text"]),
                            ft.Text(d["subtext"], size=9.5, color=colors["text_muted"], no_wrap=True),
                        ], spacing=1, expand=True),
                        ft.FilledButton(
                            content=ft.Row([ft.Text("Open Desk", size=10.5, weight=ft.FontWeight.BOLD), ft.Icon(ft.Icons.ARROW_FORWARD_ROUNDED, size=13)], spacing=3, tight=True),
                            style=ft.ButtonStyle(
                                bgcolor=accent,
                                color=ft.Colors.WHITE,
                                shape=ft.RoundedRectangleBorder(radius=6),
                                padding=ft.Padding.symmetric(horizontal=10, vertical=6),
                            ),
                            on_click=lambda _, r=d["route"]: self.on_navigate(r) if self.on_navigate else None,
                        ),
                    ], vertical_alignment=ft.CrossAxisAlignment.CENTER),
                ], spacing=4),
                padding=14,
                border_radius=10,
                bgcolor=colors["surface"],
                border=ft.Border.all(1, colors["border"]),
                col={"xs": 12, "sm": 6, "md": 4 if full_page else 3},
                height=165,
            )
            cards.append(card)

        section_title = ft.Row([
            ft.Icon(ft.Icons.HUB_ROUNDED, color=ft.Colors.INDIGO_600, size=18),
            ft.Text("11-Department Operational Command Hub", size=13.5, weight=ft.FontWeight.BOLD, color=colors["text"]),
            ft.Container(expand=True),
            ft.Text("1-Click Launch to Department Modules", size=10.5, color=colors["text_muted"]),
        ], vertical_alignment=ft.CrossAxisAlignment.CENTER)

        return ft.Column([
            section_title,
            ft.ResponsiveRow(controls=cards, spacing=10),
        ], spacing=10)

    # ── Cross-Department Workflow Centre ─────────────────────────────────────
    def _build_workflow_centre_tab(self, colors: dict, is_dark: bool, compact: bool = False) -> ft.Control:
        leaves_data = get_warden_pending_leaves(actor=self.user)
        complaints_data = get_warden_unassigned_complaints(actor=self.user)
        unallocated_data = get_warden_unallocated_students(actor=self.user)

        # 1. Leave Approval Section
        leave_items = []
        for l in leaves_data[:4 if compact else 10]:
            item = ft.Container(
                content=ft.Row([
                    ft.Icon(ft.Icons.TIME_TO_LEAVE_ROUNDED, color=ft.Colors.INDIGO_600, size=20),
                    ft.Column([
                        ft.Row([
                            ft.Text(f"{l['student_name']} ({l['student_code']})", size=12, weight=ft.FontWeight.BOLD, color=colors["text"]),
                            ft.Text(f"Room: {l['room_number']}", size=10.5, color=colors["text_muted"]),
                            ft.Container(
                                content=ft.Text(f"{l['leave_type']} • {l['total_days']} Days", size=9, weight=ft.FontWeight.BOLD, color=ft.Colors.INDIGO_600),
                                padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                                border_radius=4,
                                bgcolor=ft.Colors.with_opacity(0.12, ft.Colors.INDIGO_600),
                            ),
                        ], spacing=6),
                        ft.Text(f"Reason: {l['reason']} | Destination: {l['destination']} | Dates: {l['start_date']} to {l['end_date']}", size=10.5, color=colors["text_muted"]),
                        ft.Text(f"Parent Contact: {l['parent_contact']}", size=10, color=colors["text_muted"]),
                    ], spacing=2, expand=True),
                    ft.Row([
                        ft.FilledButton(
                            content=ft.Row([ft.Icon(ft.Icons.CHECK_ROUNDED, size=13), ft.Text("Approve & Outpass", size=10.5)], spacing=3),
                            style=ft.ButtonStyle(bgcolor=ft.Colors.GREEN_600, color=ft.Colors.WHITE, shape=ft.RoundedRectangleBorder(radius=6)),
                            on_click=lambda _, lid=l["id"]: self._execute_leave_approval(lid, True),
                        ),
                        ft.OutlinedButton(
                            content=ft.Row([ft.Icon(ft.Icons.CLOSE_ROUNDED, size=13), ft.Text("Reject", size=10.5)], spacing=3),
                            style=ft.ButtonStyle(color=ft.Colors.RED_500, shape=ft.RoundedRectangleBorder(radius=6)),
                            on_click=lambda _, lid=l["id"]: self._execute_leave_approval(lid, False),
                        ),
                    ], spacing=6),
                ], spacing=10, vertical_alignment=ft.CrossAxisAlignment.CENTER),
                padding=10,
                border_radius=8,
                bgcolor=colors["surface_alt"],
                border=ft.Border.all(1, colors["border"]),
            )
            leave_items.append(item)

        if not leave_items:
            leave_items.append(ft.Text("No student leave requests currently pending Warden review.", size=11, color=colors["text_muted"]))

        # 2. Complaints to Work Orders
        comp_items = []
        for c in complaints_data[:3 if compact else 8]:
            prio_col = ft.Colors.RED_500 if c["priority"] == "High" else ft.Colors.AMBER_600
            item = ft.Container(
                content=ft.Row([
                    ft.Icon(ft.Icons.HANDYMAN_ROUNDED, color=prio_col, size=20),
                    ft.Column([
                        ft.Row([
                            ft.Text(f"{c['category']} • Room {c['room_number']}", size=12, weight=ft.FontWeight.BOLD, color=colors["text"]),
                            ft.Container(
                                content=ft.Text(f"{c['priority']} Priority", size=9, weight=ft.FontWeight.BOLD, color=prio_col),
                                padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                                border_radius=4,
                                bgcolor=ft.Colors.with_opacity(0.12, prio_col),
                            ),
                        ], spacing=6),
                        ft.Text(f"{c['description']} (Reported by {c['student_name']})", size=10.5, color=colors["text_muted"]),
                    ], spacing=2, expand=True),
                    ft.FilledButton(
                        content=ft.Row([ft.Icon(ft.Icons.ASSIGNMENT_TURNED_IN_ROUNDED, size=13), ft.Text("Create Work Order", size=10.5)], spacing=3),
                        style=ft.ButtonStyle(bgcolor=ft.Colors.ORANGE_700, color=ft.Colors.WHITE, shape=ft.RoundedRectangleBorder(radius=6)),
                        on_click=lambda _, cid=c["id"]: self._open_work_order_dialog(cid, colors),
                    ),
                ], spacing=10, vertical_alignment=ft.CrossAxisAlignment.CENTER),
                padding=10,
                border_radius=8,
                bgcolor=colors["surface_alt"],
                border=ft.Border.all(1, colors["border"]),
            )
            comp_items.append(item)

        if not comp_items:
            comp_items.append(ft.Text("No open maintenance complaints awaiting assignment.", size=11, color=colors["text_muted"]))

        # Action Buttons Top Bar
        btn_violation = ft.FilledButton(
            content=ft.Row([ft.Icon(ft.Icons.GAVEL_ROUNDED, size=14), ft.Text("Log Rule Violation", size=11, weight=ft.FontWeight.BOLD)], spacing=4, tight=True),
            style=ft.ButtonStyle(bgcolor=ft.Colors.RED_700, color=ft.Colors.WHITE, shape=ft.RoundedRectangleBorder(radius=6)),
            on_click=lambda _: self._open_violation_dialog(colors),
        )

        btn_raise_po = ft.FilledButton(
            content=ft.Row([ft.Icon(ft.Icons.INVENTORY_ROUNDED, size=14), ft.Text("Raise Material Requisition", size=11, weight=ft.FontWeight.BOLD)], spacing=4, tight=True),
            style=ft.ButtonStyle(bgcolor=ft.Colors.AMBER_800, color=ft.Colors.WHITE, shape=ft.RoundedRectangleBorder(radius=6)),
            on_click=lambda _: self._open_requisition_dialog(colors),
        )

        btn_directive = ft.FilledButton(
            content=ft.Row([ft.Icon(ft.Icons.SEND_ROUNDED, size=14), ft.Text("Issue Department Directive", size=11, weight=ft.FontWeight.BOLD)], spacing=4, tight=True),
            style=ft.ButtonStyle(bgcolor=ft.Colors.INDIGO_600, color=ft.Colors.WHITE, shape=ft.RoundedRectangleBorder(radius=6)),
            on_click=lambda _: self._open_directive_dialog(colors),
        )

        top_actions = ft.Row([
            ft.Row([
                ft.Icon(ft.Icons.SYNC_ALT_ROUNDED, color=ft.Colors.TEAL_600, size=20),
                ft.Text("Cross-Department Operational Workflows", size=13.5, weight=ft.FontWeight.BOLD, color=colors["text"]),
            ], spacing=8, tight=True),
            ft.Row([btn_violation, btn_raise_po, btn_directive], spacing=8, tight=True, wrap=True),
        ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN, vertical_alignment=ft.CrossAxisAlignment.CENTER, wrap=True)

        # 3. Room Transfer Requests
        room_reqs = [r for r in get_warden_room_change_requests(actor=self.user) if r["status"] == "Pending"]
        room_req_items = []
        for rr in room_reqs[:3 if compact else 8]:
            room_req_items.append(
                ft.Container(
                    content=ft.Row([
                        ft.Icon(ft.Icons.SWAP_HORIZ_ROUNDED, color=ft.Colors.BLUE_600, size=18),
                        ft.Column([
                            ft.Text(f"{rr['student_name']} ({rr['student_code']}) • Room {rr['current_room']} → {rr['requested_type']}", size=11.5, weight=ft.FontWeight.BOLD, color=colors["text"]),
                            ft.Text(f"Reason: {rr['reason']}", size=10, color=colors["text_muted"]),
                        ], spacing=2, expand=True),
                        ft.FilledButton(
                            "Approve",
                            style=ft.ButtonStyle(bgcolor=ft.Colors.BLUE_600, color=ft.Colors.WHITE, shape=ft.RoundedRectangleBorder(radius=6)),
                            on_click=lambda _, rid=rr["id"]: self._execute_room_transfer(rid, "Approve"),
                        ),
                        ft.OutlinedButton(
                            "Decline",
                            style=ft.ButtonStyle(color=ft.Colors.RED_500, shape=ft.RoundedRectangleBorder(radius=6)),
                            on_click=lambda _, rid=rr["id"]: self._execute_room_transfer(rid, "Reject"),
                        ),
                    ], spacing=8, vertical_alignment=ft.CrossAxisAlignment.CENTER),
                    padding=8,
                    border_radius=8,
                    bgcolor=colors["surface_alt"],
                    border=ft.Border.all(1, colors["border"]),
                )
            )
        if not room_req_items:
            room_req_items.append(ft.Text("No pending room transfer requests.", size=11, color=colors["text_muted"]))

        # 4. Discipline & Rule Violations
        violations = get_hostel_violations(actor=self.user)
        viol_items = []
        for v in violations[:3 if compact else 8]:
            v_status = v.get("status", "Open")
            v_col = ft.Colors.GREEN_600 if v_status == "Resolved" else ft.Colors.RED_600
            row_controls = [
                ft.Icon(ft.Icons.WARNING_AMBER_ROUNDED, color=v_col, size=18),
                ft.Column([
                    ft.Text(f"{v.get('student_name', '')} ({v.get('student_code', '')}) • {v.get('violation_type', '')}", size=11.5, weight=ft.FontWeight.BOLD, color=colors["text"]),
                    ft.Text(f"{v.get('description', '')} | Fine: ₹{float(v.get('fine_amount', 0) or 0):,.0f} ({v.get('paid_status', 'Unpaid')})", size=10, color=colors["text_muted"]),
                ], spacing=2, expand=True),
            ]
            if v_status != "Resolved":
                row_controls.append(
                    ft.FilledButton(
                        "Resolve / Mark Paid",
                        style=ft.ButtonStyle(bgcolor=ft.Colors.GREEN_700, color=ft.Colors.WHITE, shape=ft.RoundedRectangleBorder(radius=6)),
                        on_click=lambda _, vid=v["id"]: self._resolve_violation(vid),
                    )
                )
            viol_items.append(
                ft.Container(
                    content=ft.Row(row_controls, spacing=8, vertical_alignment=ft.CrossAxisAlignment.CENTER),
                    padding=8,
                    border_radius=8,
                    bgcolor=colors["surface_alt"],
                    border=ft.Border.all(1, colors["border"]),
                )
            )
        if not viol_items:
            viol_items.append(ft.Text("No active disciplinary violations recorded.", size=11, color=colors["text_muted"]))

        # 5. Student Document Verification Queue
        pending_docs = [d for d in get_warden_student_documents(actor=self.user) if d["status"] == "Pending"]
        doc_items = []
        for d in pending_docs[:3 if compact else 8]:
            doc_items.append(
                ft.Container(
                    content=ft.Row([
                        ft.Icon(ft.Icons.VERIFIED_USER_ROUNDED, color=ft.Colors.PURPLE_600, size=18),
                        ft.Column([
                            ft.Text(f"{d['student_name']} ({d['student_code']}) • {d['doc_type']}", size=11.5, weight=ft.FontWeight.BOLD, color=colors["text"]),
                            ft.Text(f"File: {d['file_name']} | Uploaded: {d['uploaded_at']}", size=10, color=colors["text_muted"]),
                        ], spacing=2, expand=True),
                        ft.FilledButton(
                            "Verify",
                            style=ft.ButtonStyle(bgcolor=ft.Colors.GREEN_600, color=ft.Colors.WHITE, shape=ft.RoundedRectangleBorder(radius=6)),
                            on_click=lambda _, did=d["id"]: self._verify_document(did, "Verified"),
                        ),
                        ft.OutlinedButton(
                            "Reject",
                            style=ft.ButtonStyle(color=ft.Colors.RED_500, shape=ft.RoundedRectangleBorder(radius=6)),
                            on_click=lambda _, did=d["id"]: self._verify_document(did, "Rejected"),
                        ),
                    ], spacing=8, vertical_alignment=ft.CrossAxisAlignment.CENTER),
                    padding=8,
                    border_radius=8,
                    bgcolor=colors["surface_alt"],
                    border=ft.Border.all(1, colors["border"]),
                )
            )
        if not doc_items:
            doc_items.append(ft.Text("All student onboarding documents verified.", size=11, color=colors["text_muted"]))

        content_box = ft.Container(
            content=ft.Column([
                top_actions,
                ft.Divider(height=1, color=colors["border"]),
                ft.Text("Pending Student Leave Requests (Approvals & Gatepass Dispatch)", size=12, weight=ft.FontWeight.BOLD, color=colors["text"]),
                ft.Column(leave_items, spacing=6),
                ft.Container(height=4),
                ft.Text("Student Maintenance Complaints (Work Order Conversion SLA)", size=12, weight=ft.FontWeight.BOLD, color=colors["text"]),
                ft.Column(comp_items, spacing=6),
                ft.Container(height=4),
                ft.Text("Room Transfer Requests", size=12, weight=ft.FontWeight.BOLD, color=colors["text"]),
                ft.Column(room_req_items, spacing=6),
                ft.Container(height=4),
                ft.Text("Disciplinary & Rule Violations Ledger", size=12, weight=ft.FontWeight.BOLD, color=colors["text"]),
                ft.Column(viol_items, spacing=6),
                ft.Container(height=4),
                ft.Text("Student Document Verification Queue", size=12, weight=ft.FontWeight.BOLD, color=colors["text"]),
                ft.Column(doc_items, spacing=6),
            ], spacing=10),
            padding=16,
            border_radius=10,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, colors["border"]),
        )
        return content_box

    def _execute_room_transfer(self, req_id: int, decision: str):
        ok, msg = process_approval("room_change", req_id, decision, remarks=f"{decision}d by Warden", actor=self.user)
        self._toast(msg, ok)
        self.load_data()

    def _resolve_violation(self, violation_id: int):
        ok, msg = resolve_hostel_violation(violation_id, paid_status="Paid", actor=self.user)
        self._toast(msg, ok)
        self.load_data()

    def _verify_document(self, doc_id: int, status: str):
        ok, msg = warden_verify_student_document(doc_id, status=status, actor=self.user)
        self._toast(msg, ok)
        self.load_data()

    def _open_violation_dialog(self, colors: dict):
        code_field = ft.TextField(label="Student ID (e.g. STU005)", dense=True)
        type_dd = ft.Dropdown(
            label="Violation Type",
            value="Curfew Violation",
            options=[
                ft.dropdown.Option("Curfew Violation"),
                ft.dropdown.Option("Property Damage"),
                ft.dropdown.Option("Noise / Disturbance"),
                ft.dropdown.Option("Unauthorized Guest"),
                ft.dropdown.Option("Hostel Rule Breach"),
            ],
            dense=True,
        )
        fine_field = ft.TextField(label="Fine Amount (₹)", value="500", keyboard_type=ft.KeyboardType.NUMBER, dense=True)
        desc_field = ft.TextField(label="Incident Description", multiline=True, min_lines=2, max_lines=3, dense=True)

        def _submit(_):
            try:
                fine_val = float(fine_field.value or 0.0)
            except ValueError:
                fine_val = 0.0
            ok, msg = record_hostel_violation(
                student_code=(code_field.value or "").strip(),
                violation_type=type_dd.value or "Hostel Rule Breach",
                description=(desc_field.value or "Disciplinary rule violation logged by Warden.").strip(),
                fine_amount=fine_val,
                actor=self.user,
            )
            self._close_dialog(dlg)
            self._toast(msg, ok)
            if ok:
                self.load_data()

        dlg = ft.AlertDialog(
            title=ft.Text("Log Hostel Rule Violation & Fine", size=14, weight=ft.FontWeight.BOLD),
            content=ft.Container(
                content=ft.Column([code_field, type_dd, fine_field, desc_field], spacing=8, tight=True),
                width=400,
            ),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dialog(dlg)),
                ft.FilledButton("Record Violation", on_click=_submit, style=ft.ButtonStyle(bgcolor=ft.Colors.RED_700, color=ft.Colors.WHITE)),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        self._open_dialog(dlg)

    def _execute_leave_approval(self, leave_id: int, approve: bool):
        if approve:
            ok, msg = warden_approve_student_leave(leave_id=leave_id, parent_consent_verified=True, remarks="Approved by Warden", actor=self.user)
        else:
            ok, msg = warden_reject_student_leave(leave_id=leave_id, remarks="Declined by Warden due to operational restrictions", actor=self.user)

        if self.app_page:
            self.app_page.snack_bar = ft.SnackBar(
                content=ft.Text(msg, color=ft.Colors.WHITE),
                bgcolor=ft.Colors.GREEN_700 if ok else ft.Colors.RED_700,
                open=True,
            )
        self.load_data()

    def _open_work_order_dialog(self, complaint_id: int, colors: dict):
        prio_dropdown = ft.Dropdown(
            label="Priority SLA",
            value="High",
            options=[ft.dropdown.Option("Medium"), ft.dropdown.Option("High"), ft.dropdown.Option("Emergency")],
            dense=True,
        )
        cost_field = ft.TextField(
            label="Estimated Cost (₹) [> ₹2,500 requires Owner Approval]",
            value="500",
            keyboard_type=ft.KeyboardType.NUMBER,
            dense=True,
        )
        vendor_field = ft.TextField(
            label="Assigned Technician / Vendor",
            value="Campus Maintenance Team",
            dense=True,
        )
        notes_field = ft.TextField(
            label="Directive & Inspection Notes",
            hint_text="Specific repair instructions for maintenance team...",
            dense=True,
            multiline=True,
        )

        def _submit(_):
            try:
                c_val = float(cost_field.value or 0.0)
            except ValueError:
                c_val = 0.0
            ok, msg = warden_convert_complaint_to_work_order(
                complaint_id=complaint_id,
                priority=prio_dropdown.value or "High",
                notes=notes_field.value or "",
                technician_name=vendor_field.value or "Campus Maintenance Team",
                estimated_cost=c_val,
                actor=self.user,
            )
            self._close_dialog(dlg)
            self._toast(msg, ok)
            self.load_data()

        dlg = ft.AlertDialog(
            title=ft.Text(f"Convert Complaint #{complaint_id} to Work Order", size=14, weight=ft.FontWeight.BOLD),
            content=ft.Container(
                content=ft.Column([
                    prio_dropdown,
                    cost_field,
                    vendor_field,
                    notes_field,
                ], spacing=8, tight=True),
                width=400,
            ),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dialog(dlg)),
                ft.FilledButton("Dispatch Work Order", on_click=_submit, style=ft.ButtonStyle(bgcolor=ft.Colors.ORANGE_700, color=ft.Colors.WHITE)),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        self._open_dialog(dlg)

    def _open_requisition_dialog(self, colors: dict):
        item_field = ft.TextField(label="Item / Consumable Name", dense=True)
        qty_field = ft.TextField(label="Quantity Needed", value="10", keyboard_type=ft.KeyboardType.NUMBER, dense=True)
        cost_field = ft.TextField(label="Estimated Unit Cost (₹)", value="150", keyboard_type=ft.KeyboardType.NUMBER, dense=True)
        just_field = ft.TextField(label="Operational Justification", hint_text="Why this item is needed for hostel operations...", dense=True)

        def _submit(_):
            try:
                q_val = int(qty_field.value or 1)
                c_val = float(cost_field.value or 0.0)
            except ValueError:
                q_val, c_val = 1, 0.0

            ok, msg = warden_create_material_requisition(
                item_name=item_field.value or "General Supplies",
                quantity=q_val,
                estimated_unit_cost=c_val,
                justification=just_field.value or "Hostel operational refill",
                actor=self.user,
            )
            self._close_dialog(dlg)
            self._toast(msg, ok)
            self.load_data()

        dlg = ft.AlertDialog(
            title=ft.Text("Raise Store Material Requisition", size=14, weight=ft.FontWeight.BOLD),
            content=ft.Container(
                content=ft.Column([
                    ft.Text("Purchases exceeding ₹5,000 will automatically route to Owner for executive authorization.", size=11, color=colors["text_muted"]),
                    item_field,
                    qty_field,
                    cost_field,
                    just_field,
                ], spacing=8, tight=True),
                width=420,
            ),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dialog(dlg)),
                ft.FilledButton("Submit Requisition", on_click=_submit, style=ft.ButtonStyle(bgcolor=ft.Colors.AMBER_800, color=ft.Colors.WHITE)),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        self._open_dialog(dlg)

    def _open_directive_dialog(self, colors: dict):
        dept_dropdown = ft.Dropdown(
            label="Target Department",
            value="mess",
            options=[
                ft.dropdown.Option("mess", "Mess & Dining Operations"),
                ft.dropdown.Option("housekeeping", "Housekeeping & Hygiene"),
                ft.dropdown.Option("security", "Campus Security & Gatehouse"),
                ft.dropdown.Option("maintenance", "Facility Maintenance"),
                ft.dropdown.Option("inventory", "Store & Inventory"),
            ],
            dense=True,
        )
        title_field = ft.TextField(label="Directive Title", hint_text="e.g., Immediate Sanitization of Water Coolers", dense=True)
        desc_field = ft.TextField(label="Directive Instructions & Standards", multiline=True, min_lines=2, max_lines=3, dense=True)
        prio_dropdown = ft.Dropdown(
            label="Priority",
            value="High",
            options=[ft.dropdown.Option("Medium"), ft.dropdown.Option("High"), ft.dropdown.Option("Emergency")],
            dense=True,
        )

        def _submit(_):
            ok, msg = warden_issue_department_directive(
                department=dept_dropdown.value or "mess",
                title=title_field.value or "Operational Directive",
                description=desc_field.value or "Warden operational instructions.",
                priority=prio_dropdown.value or "High",
                actor=self.user,
            )
            self._close_dialog(dlg)
            self._toast(msg, ok)
            self.load_data()

        dlg = ft.AlertDialog(
            title=ft.Text("Issue Operational Directive", size=14, weight=ft.FontWeight.BOLD),
            content=ft.Container(
                content=ft.Column([
                    dept_dropdown,
                    prio_dropdown,
                    title_field,
                    desc_field,
                ], spacing=8, tight=True),
                width=420,
            ),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dialog(dlg)),
                ft.FilledButton("Dispatch Directive", on_click=_submit, style=ft.ButtonStyle(bgcolor=ft.Colors.INDIGO_600, color=ft.Colors.WHITE)),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        self._open_dialog(dlg)

    def _open_report_dialog(self, colors: dict):
        title_field = ft.TextField(label="Briefing Title", value="Daily Operations Briefing", dense=True)
        summary_field = ft.TextField(
            label="Summary & Operational Notes",
            hint_text="Key hostel events, discipline status, mess quality, and facility notes for Director...",
            multiline=True,
            min_lines=3,
            max_lines=4,
            dense=True,
        )

        def _submit(_):
            ok, msg = submit_warden_report_to_owner(
                title=title_field.value or "Daily Operations Briefing",
                summary=summary_field.value or "All hostel modules operational.",
                actor=self.user,
            )
            self._close_dialog(dlg)
            self._toast(msg, ok)

        dlg = ft.AlertDialog(
            title=ft.Text("Submit Briefing to Executive Owner", size=14, weight=ft.FontWeight.BOLD),
            content=ft.Container(
                content=ft.Column([
                    ft.Text("Transmits an authoritative briefing document and high-priority notification to the Hostel Owner.", size=11, color=colors["text_muted"]),
                    title_field,
                    summary_field,
                ], spacing=8, tight=True),
                width=420,
            ),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dialog(dlg)),
                ft.FilledButton("Transmit to Owner", on_click=_submit, style=ft.ButtonStyle(bgcolor=ft.Colors.INDIGO_600, color=ft.Colors.WHITE)),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        self._open_dialog(dlg)

    # ── Daily Operations Checklist ───────────────────────────────────────────
    def _build_checklist_tab(self, colors: dict, is_dark: bool, compact: bool = False) -> ft.Control:
        checklist_items = get_daily_checklist(actor=self.user)
        items_to_show = checklist_items[:5] if compact else checklist_items

        checkbox_controls = []
        for it in items_to_show:
            it_key = it.get("item_key") or ""
            it_title = it.get("title", "")
            it_cat = it.get("category", "General")
            it_done = bool(it.get("is_completed"))

            cb = ft.Container(
                content=ft.Row([
                    ft.Checkbox(
                        value=it_done,
                        on_change=lambda e, ik=it_key, new_val=(not it_done): self._toggle_checklist(ik, new_val),
                    ),
                    ft.Column([
                        ft.Text(it_title, size=11.5, weight=ft.FontWeight.W_500, color=colors["text"], expand=True),
                        ft.Text(f"Routine Category: {it_cat}", size=9.5, color=colors["text_muted"]),
                    ], spacing=1, expand=True),
                ], vertical_alignment=ft.CrossAxisAlignment.CENTER),
                padding=ft.Padding.symmetric(horizontal=8, vertical=4),
                border_radius=6,
                bgcolor=colors["surface_alt"],
            )
            checkbox_controls.append(cb)

        completed_count = sum(1 for it in checklist_items if it.get("is_completed"))
        total_count = len(checklist_items)
        progress = (completed_count / total_count) if total_count > 0 else 0.0

        header_row = ft.Row([
            ft.Icon(ft.Icons.CHECKLIST_ROUNDED, color=ft.Colors.GREEN_600, size=18),
            ft.Text(f"Daily Operations Checklist ({completed_count}/{total_count} Complete)", size=13.5, weight=ft.FontWeight.BOLD, color=colors["text"]),
            ft.Container(expand=True),
            ft.Text(f"{int(progress*100)}%", size=12, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_600),
        ], vertical_alignment=ft.CrossAxisAlignment.CENTER)

        prog_bar = ft.ProgressBar(value=progress, color=ft.Colors.GREEN_600, bgcolor=colors["border"])

        return ft.Container(
            content=ft.Column([
                header_row,
                prog_bar,
                ft.Column(checkbox_controls, spacing=4),
            ], spacing=8),
            padding=14,
            border_radius=10,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, colors["border"]),
        )

    def _toggle_checklist(self, item_key: str, is_completed: bool):
        ok, msg = toggle_daily_checklist_item(item_key=item_key, is_completed=is_completed, actor=self.user)
        if not ok:
            self._toast(msg, False)
        self.load_data()

    # ── Recent Operational Activity Timeline ────────────────────────────────
    def _build_recent_activity_section(self, colors: dict, is_dark: bool) -> ft.Control:
        activities = get_recent_activity_timeline(limit=6, actor=self.user)
        items = []
        for a in activities:
            item = ft.Container(
                content=ft.Row([
                    ft.Icon(ft.Icons.SCHEDULE_ROUNDED, color=ft.Colors.INDIGO_400, size=15),
                    ft.Text(a.get("action", ""), size=11, color=colors["text"], expand=True),
                    ft.Text(f"{a.get('module', '')} • {str(a.get('timestamp', ''))[:16]}", size=9.5, color=colors["text_muted"]),
                ], spacing=8, vertical_alignment=ft.CrossAxisAlignment.CENTER),
                padding=ft.Padding.symmetric(horizontal=8, vertical=4),
            )
            items.append(item)

        return ft.Container(
            content=ft.Column([
                ft.Row([
                    ft.Icon(ft.Icons.HISTORY_ROUNDED, color=ft.Colors.INDIGO_600, size=18),
                    ft.Text("Recent Cross-Department Operational Audit Log", size=13, weight=ft.FontWeight.BOLD, color=colors["text"]),
                ], spacing=8),
                ft.Column(items, spacing=3),
            ], spacing=8),
            padding=14,
            border_radius=10,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, colors["border"]),
        )
