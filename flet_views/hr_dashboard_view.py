"""HR & Staff Operations Dashboard.
Centralized management of hostel workforce: employee directory, biometric duty attendance,
leave approval workflows, duty rosters, and departmental payroll allocations.
"""

import flet as ft
from datetime import datetime
from flet_views.theme import (
    get_colors,
    build_responsive_table,
    build_status_badge,
    attach_date_picker,
    TEXT_XS,
    TEXT_SM,
    TEXT_MD,
    TEXT_LG,
    TEXT_XL,
    TEXT_2XL,
)
from services.hr_service import (
    get_hr_stats,
    get_staff_directory,
    get_staff_attendance,
    record_staff_attendance,
    get_staff_leaves,
    submit_staff_leave,
    decide_staff_leave,
    get_department_payroll_summary,
    generate_salary_slip,
    record_staff_performance_review,
    get_staff_performance_reviews,
    create_job_opening,
    get_job_recruitment_pipeline,
    get_contract_expiry_alerts,
    register_staff_employee,
    deactivate_staff_employee,
)


class HRDashboardSubView(ft.Column):
    """Full-featured HR & Staff Operations Dashboard."""

    def __init__(self, page: ft.Page, user: dict, on_navigate=None, toggle_theme_fn=None, initial_tab: int = 0):
        super().__init__()
        self.app_page = page
        self.user = user
        self.on_navigate = on_navigate
        self.toggle_theme_fn = toggle_theme_fn
        self.expand = True
        self.spacing = 14
        self.scroll = ft.ScrollMode.AUTO

        self.selected_tab_idx = initial_tab
        self.department_filter = "All"
        self.attendance_date = datetime.now().strftime("%Y-%m-%d")

        self.stats = {}
        self.staff_list = []
        self.attendance_logs = []
        self.leaves = []
        self.payroll = []

        # Containers
        self.kpi_row = ft.Row(wrap=True, spacing=10)
        self.tab_bar = ft.Row(wrap=True, spacing=8)
        self.tab_content_area = ft.Container(expand=True)

        self.controls = [
            self._build_header(),
            self.kpi_row,
            ft.Container(content=self.tab_bar, padding=ft.Padding.symmetric(vertical=4)),
            self.tab_content_area,
            ft.Container(height=30),
        ]
        self.load_data()

    def _safe_update(self, control=None):
        try:
            if control is not None:
                control.update()
            elif self.app_page is not None:
                self.app_page.update()
        except Exception:
            pass

    def load_data(self):
        colors = get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)
        try:
            self.stats = get_hr_stats(actor=self.user)
            self.staff_list = get_staff_directory(department=self.department_filter, actor=self.user)
            self.attendance_logs = get_staff_attendance(date_val=self.attendance_date, actor=self.user)
            self.leaves = get_staff_leaves(actor=self.user)
            self.payroll = (
                get_department_payroll_summary(actor=self.user)
                if self.user.get("role") in ("hr_manager", "owner")
                else []
            )

            self._build_kpi_cards(colors)
            self._render_tab_bar(colors)
            self._render_active_tab(colors)
            self._safe_update()
        except Exception as e:
            self.tab_content_area.content = ft.Text(f"Error loading HR desk: {e}", color=ft.Colors.RED_400)
            self._safe_update()

    def _build_header(self) -> ft.Control:
        is_dark = self.app_page.theme_mode == ft.ThemeMode.DARK
        colors = get_colors(is_dark)

        return ft.Container(
            content=ft.Row(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Container(
                                content=ft.Icon(ft.Icons.BADGE_ROUNDED, size=24, color=ft.Colors.WHITE),
                                width=46,
                                height=46,
                                border_radius=12,
                                bgcolor=ft.Colors.INDIGO_600,
                                alignment=ft.Alignment.CENTER,
                            ),
                            ft.Column(
                                controls=[
                                    ft.Row(
                                        controls=[
                                            ft.Text("Human Resources & Workforce Command", size=TEXT_XL, weight=ft.FontWeight.BOLD),
                                            build_status_badge("STAFF & PAYROLL OPS", "accent", colors),
                                        ],
                                        spacing=8,
                                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                    ),
                                    ft.Text(
                                        f"HR Director: {self.user.get('full_name', 'Vikram Sethi')} · Attendance Telemetry · Leaves · Duty Shifts · Payroll",
                                        size=TEXT_SM,
                                        color=colors["text_muted"],
                                    ),
                                ],
                                spacing=2,
                            ),
                        ],
                        spacing=12,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        expand=True,
                    ),
                    ft.Row(
                        controls=[
                            ft.IconButton(
                                icon=ft.Icons.DARK_MODE_ROUNDED if not is_dark else ft.Icons.LIGHT_MODE_ROUNDED,
                                tooltip="Toggle Theme",
                                icon_size=18,
                                on_click=lambda _: self.toggle_theme_fn() if self.toggle_theme_fn else None,
                            ),
                            ft.IconButton(
                                icon=ft.Icons.REFRESH_ROUNDED,
                                tooltip="Refresh HR Telemetry",
                                icon_size=18,
                                on_click=lambda _: self.load_data(),
                            ),
                        ],
                        spacing=6,
                    ),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            padding=ft.Padding.symmetric(horizontal=14, vertical=10),
            border_radius=12,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, colors["border"]),
        )

    def _build_kpi_cards(self, colors: dict):
        s = self.stats
        cards = [
            ("Total Workforce", f"{s.get('total_staff', 0)} Staff", "Wardens, guards, chefs, housekeepers", ft.Icons.GROUPS_ROUNDED, ft.Colors.BLUE_600),
            ("On Duty Today", f"{s.get('present_today', 0)} Active", "Checked in via biometric desk", ft.Icons.CHECKLIST_ROUNDED, ft.Colors.GREEN_600),
            ("Staff on Leave", f"{s.get('active_leaves', 0)} On Leave", "Approved outstation / casual", ft.Icons.TIME_TO_LEAVE_ROUNDED, ft.Colors.AMBER_600 if s.get('active_leaves', 0) > 0 else ft.Colors.GREEN_600),
            ("Monthly Payroll Commit", f"₹{s['total_payroll']:,.0f}" if s.get('total_payroll') is not None else "Restricted", "Consolidated salary ledger", ft.Icons.PAYMENTS_ROUNDED, ft.Colors.TEAL_600),
            ("Staff Performance", f"{s.get('avg_performance', 4.7)} / 5.0 ⭐", "Workforce appraisal index", ft.Icons.STAR_ROUNDED, ft.Colors.ORANGE_500),
        ]
        controls = []
        for title, val, sub, icon, col in cards:
            c = ft.Container(
                content=ft.Row(
                    controls=[
                        ft.Container(
                            content=ft.Icon(icon, size=20, color=col),
                            width=40,
                            height=40,
                            border_radius=10,
                            bgcolor=ft.Colors.with_opacity(0.12, col),
                            alignment=ft.Alignment.CENTER,
                        ),
                        ft.Column(
                            controls=[
                                ft.Text(title, size=TEXT_SM, weight=ft.FontWeight.W_500, color=colors["text_muted"]),
                                ft.Text(val, size=TEXT_XL, weight=ft.FontWeight.BOLD),
                                ft.Text(sub, size=TEXT_XS, color=colors["text_muted"], no_wrap=True),
                            ],
                            spacing=1,
                            expand=True,
                        ),
                    ],
                    spacing=10,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                width=220,
                padding=ft.Padding.symmetric(horizontal=12, vertical=10),
                border_radius=10,
                bgcolor=colors["surface"],
                border=ft.Border.all(1, colors["border"]),
            )
            controls.append(c)
        self.kpi_row.controls = controls

    def _render_tab_bar(self, colors: dict):
        tabs = [
            ("👥 Employee Directory", 0),
            ("⏰ Daily Staff Attendance", 1),
            ("🌴 Leave Requests & Approvals", 2),
            ("💵 Payroll & Salary Allocation", 3),
            ("🌟 Reviews, Hiring & Contracts", 4),
        ]
        controls = []
        for label, idx in tabs:
            is_active = (self.selected_tab_idx == idx)
            btn = ft.Container(
                content=ft.Text(
                    label,
                    size=TEXT_SM,
                    weight=ft.FontWeight.BOLD if is_active else ft.FontWeight.NORMAL,
                    color=ft.Colors.WHITE if is_active else colors["text_muted"],
                ),
                padding=ft.Padding.symmetric(horizontal=14, vertical=8),
                border_radius=8,
                bgcolor=ft.Colors.INDIGO_600 if is_active else ft.Colors.TRANSPARENT,
                border=ft.Border.all(1, ft.Colors.INDIGO_600 if is_active else colors["border"]),
                ink=True,
                on_click=lambda _, i=idx: self._switch_tab(i),
            )
            controls.append(btn)
        self.tab_bar.controls = controls

    def _switch_tab(self, idx: int):
        self.selected_tab_idx = idx
        colors = get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)
        self._render_tab_bar(colors)
        self._render_active_tab(colors)
        self._safe_update()

    def _render_active_tab(self, colors: dict):
        if self.selected_tab_idx == 0:
            self.tab_content_area.content = self._build_directory_view(colors)
        elif self.selected_tab_idx == 1:
            self.tab_content_area.content = self._build_attendance_view(colors)
        elif self.selected_tab_idx == 2:
            self.tab_content_area.content = self._build_leaves_view(colors)
        elif self.selected_tab_idx == 3:
            self.tab_content_area.content = self._build_payroll_view(colors)
        elif self.selected_tab_idx == 4:
            self.tab_content_area.content = self._build_reviews_recruitment_view(colors)

    def _build_directory_view(self, colors: dict) -> ft.Control:
        columns = [
            {"title": "EMP ID", "weight": 10},
            {"title": "FULL NAME", "weight": 22},
            {"title": "DEPARTMENT", "weight": 18},
            {"title": "DESIGNATION / ROLE", "weight": 20},
            {"title": "DUTY SHIFT", "weight": 14},
            {"title": "MONTHLY SALARY", "weight": 16},
        ]
        rows = []
        for s in self.staff_list:
            sal = float(s.get("salary_amount") or 0.0)
            sal_display = ft.Text("Confidential (HR/Owner)", size=TEXT_SM, color=colors["text_muted"], italic=True) if self.user.get("role") == "admin" else ft.Text(f"₹{sal:,.0f}" if sal > 0 else "Executive", size=TEXT_MD, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_600)
            rows.append([
                ft.Text(s["employee_id"], size=TEXT_SM, weight=ft.FontWeight.BOLD),
                ft.Column([
                    ft.Text(s["full_name"], size=TEXT_MD, weight=ft.FontWeight.BOLD),
                    ft.Text(f"@{s['username']} · {s.get('phone') or 'No phone'}", size=TEXT_XS, color=colors["text_muted"]),
                ], spacing=1),
                ft.Text(s["department"], size=TEXT_SM),
                ft.Text(s["designation"], size=TEXT_SM),
                build_status_badge(s.get("duty_shift") or "General Shift", "info", colors),
                sal_display,
            ])
        table = build_responsive_table(
            columns=columns,
            rows=rows,
            colors=colors,
            empty_message="No staff members found matching filter.",
        )

        depts = ["All", "Warden Office", "Campus Security", "Dining & Kitchen", "Facilities & Maintenance", "Housekeeping & Hygiene"]
        dept_chips = []
        for d in depts:
            is_sel = (self.department_filter == d)
            chip = ft.Container(
                content=ft.Text(d, size=TEXT_SM, color=ft.Colors.WHITE if is_sel else colors["text_muted"], weight=ft.FontWeight.BOLD if is_sel else ft.FontWeight.NORMAL),
                padding=ft.Padding.symmetric(horizontal=10, vertical=4),
                border_radius=6,
                bgcolor=ft.Colors.INDIGO_600 if is_sel else colors["surface_alt"],
                ink=True,
                on_click=lambda _, val=d: self._set_dept_filter(val),
            )
            dept_chips.append(chip)

        dir_actions = []
        if self.user.get("role") in ("hr_manager", "owner"):
            dir_actions.extend([
                ft.FilledButton(
                    content=ft.Row([ft.Icon(ft.Icons.PERSON_ADD_ROUNDED, size=14), ft.Text("Register Employee", size=TEXT_SM)], spacing=4),
                    style=ft.ButtonStyle(bgcolor=ft.Colors.INDIGO_600, color=ft.Colors.WHITE, shape=ft.RoundedRectangleBorder(radius=6)),
                    on_click=lambda _: self._open_register_employee_dialog(colors),
                ),
                ft.OutlinedButton(
                    content=ft.Row([ft.Icon(ft.Icons.EXIT_TO_APP_ROUNDED, size=14), ft.Text("Exit Clearance", size=TEXT_SM)], spacing=4),
                    style=ft.ButtonStyle(color=ft.Colors.RED_600, shape=ft.RoundedRectangleBorder(radius=6)),
                    on_click=lambda _: self._open_exit_employee_dialog(colors),
                ),
            ])

        return ft.Column([
            ft.Row([
                ft.Row(dept_chips, spacing=6, scroll=ft.ScrollMode.AUTO, expand=True),
                ft.Row(dir_actions, spacing=6),
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            table,
        ], spacing=10)

    def _set_dept_filter(self, val: str):
        self.department_filter = val
        self.load_data()

    def _build_attendance_view(self, colors: dict) -> ft.Control:
        columns = [
            {"title": "STAFF MEMBER", "weight": 26},
            {"title": "ROLE / DEPARTMENT", "weight": 20},
            {"title": "DUTY SHIFT", "weight": 18},
            {"title": "CHECK-IN TIME", "weight": 14},
            {"title": "ATTENDANCE STATUS", "weight": 12},
            {"title": "ACTION", "weight": 10, "alignment": ft.Alignment.CENTER},
        ]
        rows = []
        for att in self.attendance_logs:
            st = att.get("status", "Present")
            badge = build_status_badge(st, "success" if st == "Present" else "warning", colors)
            action_btn = ft.OutlinedButton(
                content=ft.Text("Mark Out", size=TEXT_XS),
                on_click=lambda _, sid=att["staff_id"]: self._check_out_staff(sid),
            )
            rows.append([
                ft.Text(att["full_name"], size=TEXT_MD, weight=ft.FontWeight.BOLD),
                ft.Text(att["role"].replace("_", " ").title(), size=TEXT_SM),
                ft.Text(att.get("duty_shift") or "General Shift", size=TEXT_SM),
                ft.Text(att.get("check_in_time") or "08:30 AM", size=TEXT_SM),
                badge,
                action_btn,
            ])
        table = build_responsive_table(
            columns=columns,
            rows=rows,
            colors=colors,
            empty_message="No staff attendance recorded for selected date.",
        )
        return ft.Column([
            ft.Row([
                ft.Text(f"Daily Biometric Duty Attendance Log ({self.attendance_date})", size=TEXT_LG, weight=ft.FontWeight.BOLD),
            ]),
            table,
        ], spacing=10)

    def _check_out_staff(self, sid: int):
        now_time = datetime.now().strftime("%I:%M %p")
        ok, msg = record_staff_attendance(sid, status="Present", check_out=now_time, notes=f"Check-out logged at {now_time}", actor=self.user)
        try:
            self.app_page.snack_bar = ft.SnackBar(ft.Text(msg), bgcolor=ft.Colors.GREEN_600 if ok else ft.Colors.RED_600)
            self.app_page.snack_bar.open = True
        except Exception:
            pass
        self.load_data()

    def _decide_leave(self, lid: int, decision: str):
        ok, msg = decide_staff_leave(lid, decision, actor=self.user)
        try:
            self.app_page.snack_bar = ft.SnackBar(ft.Text(msg), bgcolor=ft.Colors.GREEN_600 if ok else ft.Colors.RED_600)
            self.app_page.snack_bar.open = True
        except Exception:
            pass
        self.load_data()

    def _build_leaves_view(self, colors: dict) -> ft.Control:
        columns = [
            {"title": "ID", "weight": 6},
            {"title": "APPLICANT NAME", "weight": 20},
            {"title": "LEAVE TYPE", "weight": 14},
            {"title": "DURATION & DATES", "weight": 20},
            {"title": "REASON", "weight": 16},
            {"title": "STATUS", "weight": 10},
            {"title": "ACTION", "weight": 14, "alignment": ft.Alignment.CENTER},
        ]
        rows = []
        for l in self.leaves:
            st = l.get("status", "Pending")
            st_type = "warning" if st == "Pending" else ("success" if st == "Approved" else "danger")
            badge = build_status_badge(st, st_type, colors)
            if st == "Pending":
                action_ctrl = ft.Row([
                    ft.FilledButton(
                        content=ft.Text("Approve", size=TEXT_XS, color=ft.Colors.WHITE),
                        style=ft.ButtonStyle(bgcolor=ft.Colors.GREEN_600, shape=ft.RoundedRectangleBorder(radius=4), padding=ft.Padding.symmetric(horizontal=6, vertical=2)),
                        on_click=lambda _, lid=l["id"]: self._decide_leave(lid, "Approved"),
                    ),
                    ft.FilledButton(
                        content=ft.Text("Reject", size=TEXT_XS, color=ft.Colors.WHITE),
                        style=ft.ButtonStyle(bgcolor=ft.Colors.RED_600, shape=ft.RoundedRectangleBorder(radius=4), padding=ft.Padding.symmetric(horizontal=6, vertical=2)),
                        on_click=lambda _, lid=l["id"]: self._decide_leave(lid, "Rejected"),
                    ),
                ], spacing=4, alignment=ft.MainAxisAlignment.CENTER)
            else:
                action_ctrl = ft.Text(st, size=TEXT_XS, color=colors["text_muted"])
            rows.append([
                ft.Text(f"#{l['id']}", size=TEXT_SM, weight=ft.FontWeight.BOLD),
                ft.Column([
                    ft.Text(l["full_name"], size=TEXT_MD, weight=ft.FontWeight.BOLD),
                    ft.Text(l["role"].replace("_", " ").title(), size=TEXT_XS, color=colors["text_muted"]),
                ], spacing=1),
                ft.Text(l["leave_type"], size=TEXT_SM),
                ft.Text(f"{l['start_date']} to {l['end_date']} ({l.get('total_days', 1)} Days)", size=TEXT_SM),
                ft.Text(l["reason"], size=TEXT_SM, no_wrap=True, overflow=ft.TextOverflow.ELLIPSIS),
                badge,
                action_ctrl,
            ])
        table = build_responsive_table(
            columns=columns,
            rows=rows,
            colors=colors,
            empty_message="No leave requests pending.",
        )
        return ft.Column([
            ft.Row([
                ft.Text("Employee Leave Applications & Outstation Pass Approvals", size=TEXT_LG, weight=ft.FontWeight.BOLD),
            ]),
            table,
        ], spacing=10)

    def _build_payroll_view(self, colors: dict) -> ft.Control:
        if self.user.get("role") == "admin":
            return ft.Container(
                content=ft.Column([
                    ft.Icon(ft.Icons.LOCK_ROUNDED, size=44, color=ft.Colors.AMBER_600),
                    ft.Text("Confidential Payroll Records", size=TEXT_LG, weight=ft.FontWeight.BOLD, color=colors["text"]),
                    ft.Text(
                        "Compensation structures, payroll ledgers, and salary allocation vouchers are restricted to HR Manager and Executive Owner accounts.",
                        size=TEXT_MD,
                        color=colors["text_muted"],
                        text_align=ft.TextAlign.CENTER,
                    ),
                    ft.Text("Chief Warden has operational management access to staff attendance, duty shifts, and leave approvals.", size=TEXT_SM, color=colors["text_muted"]),
                ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=8),
                padding=40,
                alignment=ft.Alignment.CENTER,
            )

        columns = [
            {"title": "DEPARTMENT / UNIT", "weight": 40},
            {"title": "ALLOCATED WORKFORCE", "weight": 25},
            {"title": "MONTHLY SALARY ALLOCATION", "weight": 35},
        ]
        rows = []
        for p in self.payroll:
            count = sum(1 for s in self.staff_list if s.get("department") == p["department"])
            rows.append([
                ft.Text(p["department"], size=TEXT_MD, weight=ft.FontWeight.BOLD),
                ft.Text(f"{count} Employees", size=TEXT_SM),
                ft.Text(f"₹{p['total_salary']:,.0f}", size=TEXT_MD, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_600),
            ])
        table = build_responsive_table(
            columns=columns,
            rows=rows,
            colors=colors,
            empty_message="No payroll data available.",
        )
        return ft.Column([
            ft.Row([
                ft.Text("Departmental Payroll & Wage Expense Statements", size=TEXT_LG, weight=ft.FontWeight.BOLD),
                ft.Container(expand=True),
                ft.FilledButton(
                    content=ft.Row([ft.Icon(ft.Icons.RECEIPT_LONG_ROUNDED, size=14), ft.Text("Generate Payslip", size=TEXT_SM)], spacing=4),
                    style=ft.ButtonStyle(bgcolor=ft.Colors.TEAL_700, color=ft.Colors.WHITE, shape=ft.RoundedRectangleBorder(radius=6)),
                    on_click=lambda _: self._open_payslip_dialog(colors),
                ),
            ]),
            table,
        ], spacing=10)

    def _open_dlg(self, dlg: ft.AlertDialog):
        if not self.app_page:
            return
        if hasattr(self.app_page, "show_dialog"):
            self.app_page.show_dialog(dlg)
        else:
            self.app_page.overlay.append(dlg)
            dlg.open = True
            self._safe_update()

    def _close_dlg(self, dlg: ft.AlertDialog):
        dlg.open = False
        if self.app_page and hasattr(self.app_page, "pop_dialog"):
            try:
                self.app_page.pop_dialog()
            except Exception:
                pass
        self._safe_update()

    def _toast(self, message: str, ok: bool = True):
        if not self.app_page:
            return
        sb = ft.SnackBar(ft.Text(message, color=ft.Colors.WHITE), bgcolor=ft.Colors.GREEN_600 if ok else ft.Colors.RED_600)
        if hasattr(self.app_page, "show_dialog"):
            self.app_page.show_dialog(sb)
        else:
            self.app_page.snack_bar = sb
            sb.open = True
            self.app_page.update()

    def _build_reviews_recruitment_view(self, colors: dict) -> ft.Control:
        can_hr_priv = self.user.get("role") in ("hr_manager", "owner")
        contracts = get_contract_expiry_alerts(actor=self.user)
        contract_rows = [
            [
                ft.Text(str(c.get("name", "")), size=TEXT_MD, weight=ft.FontWeight.BOLD),
                ft.Text(str(c.get("role", "")), size=TEXT_SM),
                ft.Text(str(c.get("contract_valid_until", "")), size=TEXT_SM),
                build_status_badge(c.get("status", "Active Contract"), "success", colors),
            ]
            for c in contracts[:12]
        ]
        contract_table = build_responsive_table(
            columns=[
                {"title": "EMPLOYEE", "weight": 32},
                {"title": "DESIGNATION", "weight": 26},
                {"title": "CONTRACT VALID UNTIL", "weight": 20},
                {"title": "STATUS", "weight": 22},
            ],
            rows=contract_rows,
            colors=colors,
            empty_message="No contract renewal alerts.",
        )

        if not can_hr_priv:
            return ft.Column([
                ft.Text("Staff Contracts & Employment Status", size=TEXT_LG, weight=ft.FontWeight.BOLD),
                contract_table,
            ], spacing=10)

        reviews = get_staff_performance_reviews(actor=self.user)
        rev_rows = [
            [
                ft.Text(str(r.get("staff_name", "")), size=TEXT_MD, weight=ft.FontWeight.BOLD),
                ft.Text(str(r.get("review_period", "")), size=TEXT_SM),
                ft.Text(f"{r.get('rating', 0):.1f} / 5.0 ⭐", size=TEXT_SM, weight=ft.FontWeight.BOLD, color=ft.Colors.AMBER_600),
                ft.Text(str(r.get("feedback", "")), size=TEXT_SM),
            ]
            for r in reviews[:10]
        ]
        rev_table = build_responsive_table(
            columns=[
                {"title": "EMPLOYEE", "weight": 24},
                {"title": "PERIOD", "weight": 18},
                {"title": "RATING", "weight": 16},
                {"title": "EVALUATION NOTES", "weight": 42},
            ],
            rows=rev_rows,
            colors=colors,
            empty_message="No performance appraisals recorded yet.",
        )

        pipeline = get_job_recruitment_pipeline(actor=self.user)
        job_rows = [
            [
                ft.Text(str(o.get("title", "")), size=TEXT_MD, weight=ft.FontWeight.BOLD),
                ft.Text(str(o.get("department", "")), size=TEXT_SM),
                ft.Text(f"{o.get('positions', 1)} Open", size=TEXT_SM),
                build_status_badge(o.get("status", "Active"), "info", colors),
            ]
            for o in pipeline.get("openings", [])[:8]
        ]
        job_table = build_responsive_table(
            columns=[
                {"title": "ROLE TITLE", "weight": 34},
                {"title": "DEPARTMENT", "weight": 28},
                {"title": "VACANCIES", "weight": 16},
                {"title": "STATUS", "weight": 22},
            ],
            rows=job_rows,
            colors=colors,
            empty_message="No active recruitment openings posted.",
        )

        return ft.Column([
            ft.Row([
                ft.Text("Staff Performance Appraisals", size=TEXT_LG, weight=ft.FontWeight.BOLD),
                ft.FilledButton("Log Performance Review", on_click=lambda _: self._open_review_dialog(colors), bgcolor=ft.Colors.INDIGO_600, color=ft.Colors.WHITE),
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            rev_table,
            ft.Row([
                ft.Text("Recruitment Openings & Pipeline", size=TEXT_LG, weight=ft.FontWeight.BOLD),
                ft.FilledButton("Post Job Opening", on_click=lambda _: self._open_job_dialog(colors), bgcolor=ft.Colors.TEAL_700, color=ft.Colors.WHITE),
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            job_table,
            ft.Text("Employment Contract Renewal Monitor", size=TEXT_LG, weight=ft.FontWeight.BOLD),
            contract_table,
        ], spacing=12)

    def _open_register_employee_dialog(self, colors: dict):
        uname = ft.TextField(label="Username (lowercase)", dense=True)
        pwd = ft.TextField(label="Initial Password", password=True, can_reveal_password=True, dense=True)
        fname = ft.TextField(label="Full Name", dense=True)
        role_opts = ["guard", "mess", "receptionist", "maintenance_supervisor", "housekeeping_manager", "hr_manager", "inventory_manager", "accountant"]
        if self.user.get("role") == "owner":
            role_opts.append("admin")
        role_dd = ft.Dropdown(label="Role", value="guard", options=[ft.dropdown.Option(r) for r in role_opts], dense=True)
        dept = ft.TextField(label="Department", value="Campus Security", dense=True)
        desig = ft.TextField(label="Designation", value="Security Officer", dense=True)
        phone = ft.TextField(label="Phone", dense=True)
        sal = ft.TextField(label="Monthly Salary (₹)", value="20000", keyboard_type=ft.KeyboardType.NUMBER, dense=True)

        def _submit(_):
            try:
                s_amt = float(sal.value or 20000)
            except ValueError:
                s_amt = 20000.0
            ok, msg = register_staff_employee(uname.value or "", pwd.value or "", fname.value or "", role_dd.value or "guard", dept.value or "", desig.value or "", phone.value or "", "", s_amt, actor=self.user)
            self._close_dlg(dlg)
            self._toast(msg, ok=ok)
            if ok:
                self.load_data()

        dlg = ft.AlertDialog(
            title=ft.Text("Register New Staff Employee", size=TEXT_LG, weight=ft.FontWeight.BOLD),
            content=ft.Container(ft.Column([uname, pwd, fname, role_dd, dept, desig, phone, sal], spacing=6, scroll=ft.ScrollMode.AUTO), width=400, height=380),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dlg(dlg)),
                ft.FilledButton("Onboard Employee", bgcolor=ft.Colors.INDIGO_600, color=ft.Colors.WHITE, on_click=_submit),
            ],
        )
        self._open_dlg(dlg)

    def _open_exit_employee_dialog(self, colors: dict):
        opts = [
            ft.dropdown.Option(str(s["user_id"]), f"{s['full_name']} ({s['designation']})")
            for s in self.staff_list
            if s.get("role") != "owner" and s.get("is_active", 1)
        ]
        if not opts:
            self._toast("No active staff members eligible for exit clearance.", False)
            return
        staff_dd = ft.Dropdown(label="Select Exiting Employee", value=opts[0].key, options=opts, dense=True)
        reason_f = ft.TextField(label="Exit Clearance / Final Settlement Notes", value="Clearance verified & final settlement processed", dense=True)

        def _submit(_):
            ok, msg = deactivate_staff_employee(int(staff_dd.value), reason_f.value or "", actor=self.user)
            self._close_dlg(dlg)
            self._toast(msg, ok=ok)
            if ok:
                self.load_data()

        dlg = ft.AlertDialog(
            title=ft.Text("Process Employee Exit Clearance", size=TEXT_LG, weight=ft.FontWeight.BOLD),
            content=ft.Container(ft.Column([staff_dd, reason_f], spacing=8, tight=True), width=380),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dlg(dlg)),
                ft.FilledButton("Complete Exit", bgcolor=ft.Colors.RED_700, color=ft.Colors.WHITE, on_click=_submit),
            ],
        )
        self._open_dlg(dlg)

    def _open_payslip_dialog(self, colors: dict):
        opts = [ft.dropdown.Option(str(s["user_id"]), f"{s['full_name']} ({s['employee_id']})") for s in self.staff_list]
        if not opts:
            return
        staff_dd = ft.Dropdown(label="Select Employee", value=opts[0].key, options=opts, dense=True)
        slip_out = ft.Column(spacing=4)

        def _gen(_=None):
            slip = generate_salary_slip(int(staff_dd.value), actor=self.user)
            if not slip.get("success"):
                slip_out.controls = [ft.Text("Staff profile unavailable.", color=ft.Colors.RED_500)]
            else:
                e = slip["earnings"]
                d = slip["deductions"]
                slip_out.controls = [
                    ft.Text(f"Payslip: {slip['name']} ({slip['employee_id']}) • {slip['month']}", weight=ft.FontWeight.BOLD, size=TEXT_MD),
                    ft.Text(f"Department: {slip['department']} | Designation: {slip['designation']}", size=TEXT_SM, color=colors["text_muted"]),
                    ft.Divider(height=1, color=colors["border"]),
                    ft.Text(f"Basic: ₹{e['basic_pay']:,.2f} | HRA: ₹{e['house_rent_allowance']:,.2f} | Allowances: ₹{e['special_allowance'] + e['medical_allowance']:,.2f}", size=TEXT_SM),
                    ft.Text(f"Gross Earnings: ₹{e['gross_salary']:,.2f}", size=TEXT_SM, weight=ft.FontWeight.BOLD),
                    ft.Text(f"Deductions (PF + PT + TDS): -₹{d['total_deductions']:,.2f}", size=TEXT_SM, color=ft.Colors.RED_600),
                    ft.Text(f"Net Payable Salary: ₹{slip['net_payable_salary']:,.2f} ({slip['payment_mode']})", size=TEXT_LG, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_600),
                ]
            self._safe_update(slip_out)

        staff_dd.on_select = _gen
        _gen()
        dlg = ft.AlertDialog(
            title=ft.Text("Monthly Salary Slip Generator", size=TEXT_LG, weight=ft.FontWeight.BOLD),
            content=ft.Container(ft.Column([staff_dd, slip_out], spacing=10, tight=True), width=420),
            actions=[ft.TextButton("Close", on_click=lambda _: self._close_dlg(dlg))],
        )
        self._open_dlg(dlg)

    def _open_review_dialog(self, colors: dict):
        opts = [ft.dropdown.Option(str(s["user_id"]), s["full_name"]) for s in self.staff_list]
        if not opts:
            return
        staff_dd = ft.Dropdown(label="Employee", value=opts[0].key, options=opts, dense=True)
        period_f = ft.TextField(label="Review Period", value=datetime.now().strftime("Q4 %Y"), dense=True)
        rating_f = ft.TextField(label="Score (1.0 - 5.0)", value="4.5", keyboard_type=ft.KeyboardType.NUMBER, dense=True)
        fb_f = ft.TextField(label="Evaluation Feedback", multiline=True, min_lines=2, dense=True)

        def _submit(_):
            try:
                rt = float(rating_f.value or 4.5)
            except ValueError:
                rt = 4.5
            ok, msg = record_staff_performance_review(int(staff_dd.value), period_f.value or "", rt, fb_f.value or "", actor=self.user)
            self._close_dlg(dlg)
            self._toast(msg, ok=ok)
            if ok:
                self.load_data()

        dlg = ft.AlertDialog(
            title=ft.Text("Record Staff Performance Appraisal", size=TEXT_LG, weight=ft.FontWeight.BOLD),
            content=ft.Container(ft.Column([staff_dd, period_f, rating_f, fb_f], spacing=8, tight=True), width=380),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dlg(dlg)),
                ft.FilledButton("Save Review", bgcolor=ft.Colors.INDIGO_600, color=ft.Colors.WHITE, on_click=_submit),
            ],
        )
        self._open_dlg(dlg)

    def _open_job_dialog(self, colors: dict):
        title_f = ft.TextField(label="Job Role Title", dense=True)
        dept_f = ft.TextField(label="Department", value="Housekeeping & Hygiene", dense=True)
        pos_f = ft.TextField(label="Open Positions", value="1", keyboard_type=ft.KeyboardType.NUMBER, dense=True)

        def _submit(_):
            try:
                pos = int(pos_f.value or 1)
            except ValueError:
                pos = 1
            ok, msg = create_job_opening(title_f.value or "", dept_f.value or "", pos, actor=self.user)
            self._close_dlg(dlg)
            self._toast(msg, ok=ok)
            if ok:
                self.load_data()

        dlg = ft.AlertDialog(
            title=ft.Text("Post Hostel Recruitment Opening", size=TEXT_LG, weight=ft.FontWeight.BOLD),
            content=ft.Container(ft.Column([title_f, dept_f, pos_f], spacing=8, tight=True), width=360),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dlg(dlg)),
                ft.FilledButton("Post Vacancy", bgcolor=ft.Colors.TEAL_700, color=ft.Colors.WHITE, on_click=_submit),
            ],
        )
        self._open_dlg(dlg)
