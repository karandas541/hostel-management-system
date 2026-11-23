"""Modern SaaS Attendance & Student Leave View built with Flet."""

import flet as ft
from datetime import datetime
from services.attendance_service import (
    get_all_attendance,
    mark_entry,
    mark_exit,
    delete_attendance,
)
from services.leave_service import (
    get_all_leaves,
    apply_leave,
    update_leave_status,
    delete_leave,
    get_leave_statistics,
)
from services.student_service import get_all_students
from flet_views.theme import get_colors, build_responsive_table


def _extract_remark_keyword(remarks: str) -> str:
    if not remarks or remarks.strip() in ("", "—", "-"):
        return ""
    import re
    cleaned = remarks.strip()
    
    key_categories = [
        ("Medical", r"\b(medic(al|ine)?|hospital|clinic|doctor|health|sick|fever)\b"),
        ("Home", r"\b(home|hometown|house|ghar|village)\b"),
        ("Market", r"\b(market|bazaar|grocery|supermarket|mart)\b"),
        ("Coaching", r"\b(coach(ing)?|tuition|institute)\b"),
        ("College", r"\b(colleg(e)?|university|campus|department)\b"),
        ("Library", r"\b(library|reading room)\b"),
        ("Emergency", r"\b(emergency|urgent|urgency)\b"),
        ("Station", r"\b(station|railway|airport|bus stand|terminal)\b"),
        ("Shopping", r"\b(shop(ping)?|mall|store)\b"),
        ("Dinner", r"\b(dinner|lunch|food|restaurant|mess|cafe|canteen|eat)\b"),
        ("Exam", r"\b(exam(ination)?|test|viva|quiz)\b"),
        ("Interview", r"\b(interview|placement)\b"),
        ("Gym", r"\b(gym|workout|fitness|sports)\b"),
        ("Bank", r"\b(bank|atm)\b"),
        ("Office", r"\b(office|work)\b"),
    ]
    for category_name, pattern in key_categories:
        if re.search(pattern, cleaned, re.IGNORECASE):
            return category_name

    stopwords = {
        "going", "went", "gone", "out", "outside", "to", "for", "some", "a", "an", "the",
        "in", "at", "on", "from", "with", "and", "or", "is", "am", "are", "was", "were",
        "my", "me", "i", "we", "our", "he", "she", "they", "it", "this", "that", "of",
        "by", "as", "be", "been", "have", "has", "had", "do", "does", "did", "just",
        "will", "shall", "can", "could", "would", "should", "want", "wanted", "need",
        "due", "personal", "work", "reason", "issue", "visit", "leaving"
    }

    words = re.findall(r"[A-Za-z0-9]+", cleaned)
    for word in words:
        if word.lower() not in stopwords and len(word) >= 3:
            return word.capitalize()

    if words:
        return words[0].capitalize()
    return cleaned[:10].capitalize()


class AttendanceSubView(ft.Column):
    def __init__(self, page: ft.Page, user: dict):
        super().__init__()
        self.app_page = page
        self.user = user
        self.expand = True
        self.spacing = 14

        # Active tab: "daily" or "leave"
        self.active_tab = "daily"
        self.leave_filter = "All"
        self.daily_filter = "All"

        # Containers
        self.header_container = ft.Container()
        self.stats_container = ft.Container()
        self.table_container = ft.Column(scroll=ft.ScrollMode.AUTO, expand=True)

        self.controls = [
            self._build_top_nav(),
            self.header_container,
            self.stats_container,
            ft.Container(
                content=self.table_container,
                expand=True,
                padding=14,
                border_radius=12,
                bgcolor=get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)["surface"],
                border=ft.Border.all(1, get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)["border"]),
            ),
        ]
        self._render_current_tab()

    def _build_top_nav(self) -> ft.Control:
        colors = get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)
        is_dark = self.app_page.theme_mode == ft.ThemeMode.DARK

        is_daily = self.active_tab == "daily"
        is_leave = self.active_tab == "leave"

        def tab_btn(title, icon, is_active, tab_key):
            active_bg = colors["accent"]
            active_color = ft.Colors.WHITE
            inactive_bg = ft.Colors.with_opacity(0.06, colors["text"])
            inactive_color = colors["text_muted"]

            return ft.Container(
                content=ft.Row(
                    [
                        ft.Icon(icon, size=15, color=active_color if is_active else inactive_color),
                        ft.Text(title, size=12, weight=ft.FontWeight.W_600, color=active_color if is_active else inactive_color),
                    ],
                    spacing=6,
                    alignment=ft.MainAxisAlignment.CENTER,
                    tight=True,
                ),
                padding=ft.Padding.symmetric(horizontal=14, vertical=8),
                border_radius=8,
                bgcolor=active_bg if is_active else inactive_bg,
                border=ft.Border.all(1, active_bg if is_active else ft.Colors.TRANSPARENT),
                on_click=lambda _: self._switch_tab(tab_key),
                ink=True,
            )

        return ft.Row(
            controls=[
                tab_btn("Daily Gatepass (Outpass)", ft.Icons.ACCESS_TIME_ROUNDED, is_daily, "daily"),
                tab_btn("Home Leave & Outstation Pass", ft.Icons.HOUSE_ROUNDED, is_leave, "leave"),
            ],
            spacing=8,
        )

    def _switch_tab(self, tab_key: str):
        if self.active_tab == tab_key:
            return
        self.active_tab = tab_key
        self.controls[0] = self._build_top_nav()
        self._render_current_tab()

    def _render_current_tab(self):
        if self.active_tab == "daily":
            self._render_daily_view()
        else:
            self._render_leave_view()

    # =========================================================================
    # TAB 1: DAILY GATEPASS
    # =========================================================================
    def _render_daily_view(self):
        colors = get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)
        is_admin = self.user.get("role") in ("admin", "owner", "warden")

        # Header
        action_controls = []
        if is_admin:
            action_controls = [
                ft.FilledButton(
                    content=ft.Row([ft.Icon(ft.Icons.LOGIN_ROUNDED, size=14), ft.Text("Mark Entry", size=11, weight=ft.FontWeight.BOLD)], spacing=5),
                    style=ft.ButtonStyle(bgcolor=ft.Colors.GREEN_600, color=ft.Colors.WHITE, shape=ft.RoundedRectangleBorder(radius=6), padding=ft.Padding.symmetric(horizontal=12, vertical=8)),
                    on_click=lambda _: self._open_log_dialog("Entry"),
                ),
                ft.FilledButton(
                    content=ft.Row([ft.Icon(ft.Icons.LOGOUT_ROUNDED, size=14), ft.Text("Mark Exit", size=11, weight=ft.FontWeight.BOLD)], spacing=5),
                    style=ft.ButtonStyle(bgcolor=ft.Colors.AMBER_600, color=ft.Colors.WHITE, shape=ft.RoundedRectangleBorder(radius=6), padding=ft.Padding.symmetric(horizontal=12, vertical=8)),
                    on_click=lambda _: self._open_log_dialog("Exit"),
                ),
            ]
        elif self.user.get("role") == "student":
            action_controls = [
                ft.FilledButton(
                    content=ft.Row([ft.Icon(ft.Icons.LOGOUT_ROUNDED, size=14), ft.Text("Self Outpass Exit", size=11, weight=ft.FontWeight.BOLD)], spacing=5),
                    style=ft.ButtonStyle(bgcolor=ft.Colors.AMBER_600, color=ft.Colors.WHITE, shape=ft.RoundedRectangleBorder(radius=6), padding=ft.Padding.symmetric(horizontal=12, vertical=8)),
                    on_click=lambda _: self._open_log_dialog("Exit"),
                ),
            ]

        self.header_container.content = ft.Row(
            controls=[
                ft.Column(
                    controls=[
                        ft.Text("Student Gatepass & Movement Log", size=16, weight=ft.FontWeight.BOLD),
                        ft.Text("Daily gate entries, exits, timestamps, and quick outpasses (Market, Coaching, Library)", size=11, color=colors["text_muted"]),
                    ],
                    spacing=2,
                    expand=True,
                ),
                ft.Row(controls=action_controls, spacing=8) if action_controls else ft.Container(),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

        self._load_daily_data()

    def _load_daily_data(self):
        colors = get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)
        is_dark = self.app_page.theme_mode == ft.ThemeMode.DARK
        try:
            records = get_all_attendance(actor=self.user)
            if not records:
                self.stats_container.content = ft.Container()
                self.table_container.controls = [
                    ft.Container(
                        content=ft.Text("No daily gatepass logs found.", color=colors["text_muted"], size=12),
                        alignment=ft.Alignment.CENTER,
                        padding=30,
                    )
                ]
                self.app_page.update()
                return

            total_logs = len(records)
            outside_count = 0
            inside_count = 0

            processed_rows = []
            for r in records:
                aid = r[0]
                stu_code = r[1]
                stu_name = r[2]
                entry = r[3] if len(r) > 3 else None
                exit_val = r[4] if len(r) > 4 else None
                date_val = r[5] if len(r) > 5 else None
                if exit_val and not entry:
                    status = 'Exited'
                elif entry and not exit_val:
                    status = 'Present'
                elif exit_val and entry:
                    status = 'Present' if str(entry) >= str(exit_val) else 'Exited'
                else:
                    status = 'Present'
                remarks = r[6] if len(r) > 6 else '—'

                if status == 'Exited':
                    outside_count += 1
                else:
                    inside_count += 1

                # Apply filter
                if self.daily_filter == "Outside" and status != "Exited":
                    continue
                if self.daily_filter == "Inside" and status != "Present":
                    continue

                status_color = ft.Colors.GREEN_500 if status == "Present" else ft.Colors.AMBER_500

                if remarks and remarks != "—" and remarks.strip():
                    chip_label = _extract_remark_keyword(remarks) or "Remark"
                    remark_cell_content = ft.Container(
                        content=ft.Row(
                            controls=[
                                ft.Icon(ft.Icons.PLACE_ROUNDED, size=11, color=ft.Colors.INDIGO_400),
                                ft.Text(chip_label, size=11, weight=ft.FontWeight.W_600, color=ft.Colors.INDIGO_300 if is_dark else ft.Colors.INDIGO_700),
                                ft.Icon(ft.Icons.OPEN_IN_NEW_ROUNDED, size=10, color=ft.Colors.INDIGO_400),
                            ],
                            spacing=3,
                            alignment=ft.MainAxisAlignment.CENTER,
                            tight=True,
                        ),
                        padding=ft.Padding.symmetric(horizontal=8, vertical=3),
                        border_radius=6,
                        bgcolor=ft.Colors.with_opacity(0.12, ft.Colors.INDIGO_400),
                        border=ft.Border.all(1, ft.Colors.with_opacity(0.25, ft.Colors.INDIGO_400)),
                        on_click=lambda e, rem=remarks: self._show_remark_detail_dialog(rem),
                    )
                else:
                    remark_cell_content = ft.Text("—", color=colors["text_muted"], size=11)

                if status == "Exited" and self.user.get("role") in ("admin", "owner", "warden"):
                    status_cell = ft.Row(
                        controls=[
                            ft.Container(
                                content=ft.Text("Outside", size=10, weight=ft.FontWeight.BOLD, color=ft.Colors.AMBER_600),
                                padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                                border_radius=6,
                                bgcolor=ft.Colors.with_opacity(0.12, ft.Colors.AMBER_600),
                            ),
                            ft.Container(
                                content=ft.Row(
                                    controls=[
                                        ft.Icon(ft.Icons.LOGIN_ROUNDED, size=10, color=ft.Colors.WHITE),
                                        ft.Text("Mark In", size=10, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                                    ],
                                    spacing=2,
                                    tight=True,
                                ),
                                padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                                border_radius=5,
                                bgcolor=ft.Colors.GREEN_600,
                                on_click=lambda e, sid=stu_code, sname=stu_name: self._confirm_quick_entry(sid, sname),
                                ink=True,
                            ),
                        ],
                        spacing=4,
                        tight=True,
                    )
                else:
                    status_cell = ft.Container(
                        content=ft.Text("Inside" if status == "Present" else "Outside", size=10, weight=ft.FontWeight.BOLD, color=status_color),
                        padding=ft.Padding.symmetric(horizontal=7, vertical=2),
                        border_radius=6,
                        bgcolor=ft.Colors.with_opacity(0.12, status_color),
                    )

                cells = [
                    ft.Text(f"{stu_name} ({stu_code})", size=11, weight=ft.FontWeight.W_500, no_wrap=True, overflow=ft.TextOverflow.ELLIPSIS),
                    ft.Text(date_val or "—", size=11, no_wrap=True),
                    ft.Text(entry or "—", size=11, color=ft.Colors.GREEN_600, no_wrap=True),
                    ft.Text(exit_val or "—", size=11, color=ft.Colors.AMBER_600, no_wrap=True),
                    status_cell,
                    remark_cell_content,
                ]
                processed_rows.append(cells)

            # Telemetry KPI row
            self.stats_container.content = ft.Row(
                controls=[
                    self._build_mini_kpi("Movements Logged", str(total_logs), ft.Icons.SWAP_HORIZ_ROUNDED, colors["accent"], "All", self.daily_filter == "All", lambda _: self._set_daily_filter("All")),
                    self._build_mini_kpi("Currently Outside", str(outside_count), ft.Icons.LOGOUT_ROUNDED, ft.Colors.AMBER_600, "Outside", self.daily_filter == "Outside", lambda _: self._set_daily_filter("Outside")),
                    self._build_mini_kpi("Inside Campus", str(inside_count), ft.Icons.HOME_ROUNDED, ft.Colors.GREEN_600, "Inside", self.daily_filter == "Inside", lambda _: self._set_daily_filter("Inside")),
                ],
                spacing=10,
            )

            columns = [
                {"title": "STUDENT", "weight": 24},
                {"title": "DATE", "weight": 14},
                {"title": "ENTRY TIME", "weight": 16},
                {"title": "EXIT TIME", "weight": 16},
                {"title": "STATUS", "weight": 16},
                {"title": "PURPOSE / REMARKS", "weight": 14},
            ]

            table = build_responsive_table(
                columns=columns,
                rows=processed_rows,
                colors=colors,
                empty_message="No movement logs match the current filter.",
            )

            self.table_container.controls = [table]
            self.app_page.update()
        except Exception as err:
            self.table_container.controls = [ft.Text(f"Error loading daily attendance: {err}", color=ft.Colors.RED_400, size=11)]
            self.app_page.update()

    def _set_daily_filter(self, flt: str):
        self.daily_filter = flt
        self._load_daily_data()

    # =========================================================================
    # TAB 2: HOME LEAVE & OUTSTATION PASS
    # =========================================================================
    def _render_leave_view(self):
        colors = get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)
        is_admin = self.user.get("role") in ("admin", "owner", "warden")

        btn_apply = ft.FilledButton(
            content=ft.Row([ft.Icon(ft.Icons.ADD_ROUNDED, size=14), ft.Text("Apply Home Leave", size=11, weight=ft.FontWeight.BOLD)], spacing=5),
            style=ft.ButtonStyle(bgcolor=colors["accent"], color=ft.Colors.WHITE, shape=ft.RoundedRectangleBorder(radius=6), padding=ft.Padding.symmetric(horizontal=12, vertical=8)),
            on_click=lambda _: self._open_apply_leave_dialog(),
        )

        self.header_container.content = ft.Row(
            controls=[
                ft.Column(
                    controls=[
                        ft.Text("Student Home Leaves & Multi-Day Passes", size=16, weight=ft.FontWeight.BOLD),
                        ft.Text("Multi-day leaves for home visits, medical leaves, family functions, and vacation passes", size=11, color=colors["text_muted"]),
                    ],
                    spacing=2,
                    expand=True,
                ),
                btn_apply,
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

        self._load_leave_data()

    def _load_leave_data(self):
        colors = get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)
        is_dark = self.app_page.theme_mode == ft.ThemeMode.DARK
        is_admin = self.user.get("role") in ("admin", "owner", "warden")
        try:
            stats = get_leave_statistics(actor=self.user)
            leaves = get_all_leaves(actor=self.user, status_filter=self.leave_filter)

            # Telemetry KPI row
            self.stats_container.content = ft.Row(
                controls=[
                    self._build_mini_kpi("Total Leaves", str(stats.get("total_leaves", 0)), ft.Icons.FOLDER_SPECIAL_ROUNDED, colors["accent"], "All", self.leave_filter == "All", lambda _: self._set_leave_filter("All")),
                    self._build_mini_kpi("On Leave (Away)", str(stats.get("on_leave", 0)), ft.Icons.FLIGHT_TAKEOFF_ROUNDED, ft.Colors.ORANGE_600, "On Leave", self.leave_filter == "On Leave", lambda _: self._set_leave_filter("On Leave")),
                    self._build_mini_kpi("Pending Approval", str(stats.get("pending_approvals", 0)), ft.Icons.HOURGLASS_EMPTY_ROUNDED, ft.Colors.AMBER_600, "Pending", self.leave_filter == "Pending", lambda _: self._set_leave_filter("Pending")),
                    self._build_mini_kpi("Returned", str(stats.get("returned", 0)), ft.Icons.CHECK_CIRCLE_ROUNDED, ft.Colors.GREEN_600, "Returned", self.leave_filter == "Returned", lambda _: self._set_leave_filter("Returned")),
                ],
                spacing=10,
            )

            processed_rows = []
            for item in leaves:
                lid = item[0]
                stu_code = item[1]
                stu_name = item[2]
                ltype = item[3] or "Home Visit"
                start_d = item[4] or "—"
                end_d = item[5] or "—"
                days = item[6] or 1
                reason = item[7] or "—"
                dest = item[8] or "—"
                parent_phone = item[9] or "—"
                status = item[10] or "Pending"
                dept_time = item[11]
                ret_time = item[12]
                room_no = item[14] if len(item) > 14 and item[14] else None

                # Status color
                if status == "Approved":
                    status_bg = ft.Colors.with_opacity(0.12, ft.Colors.BLUE_600)
                    status_fg = ft.Colors.BLUE_600
                elif status == "On Leave":
                    status_bg = ft.Colors.with_opacity(0.12, ft.Colors.ORANGE_600)
                    status_fg = ft.Colors.ORANGE_600
                elif status == "Returned":
                    status_bg = ft.Colors.with_opacity(0.12, ft.Colors.GREEN_600)
                    status_fg = ft.Colors.GREEN_600
                elif status == "Rejected":
                    status_bg = ft.Colors.with_opacity(0.12, ft.Colors.RED_600)
                    status_fg = ft.Colors.RED_600
                else:  # Pending
                    status_bg = ft.Colors.with_opacity(0.12, ft.Colors.AMBER_600)
                    status_fg = ft.Colors.AMBER_600

                status_badge = ft.Container(
                    content=ft.Text(status, size=10, weight=ft.FontWeight.BOLD, color=status_fg),
                    padding=ft.Padding.symmetric(horizontal=7, vertical=2),
                    border_radius=6,
                    bgcolor=status_bg,
                )

                # Student Cell
                student_cell = ft.Column(
                    controls=[
                        ft.Text(f"{stu_name}", size=11, weight=ft.FontWeight.BOLD, no_wrap=True, overflow=ft.TextOverflow.ELLIPSIS),
                        ft.Row(
                            controls=[
                                ft.Text(stu_code, size=10, color=colors["text_muted"]),
                                ft.Container(
                                    content=ft.Text(f"R-{room_no}" if room_no else "Hostel", size=9, color=colors["text_muted"]),
                                    padding=ft.Padding.symmetric(horizontal=4, vertical=1),
                                    border_radius=4,
                                    bgcolor=ft.Colors.with_opacity(0.06, colors["text"]),
                                ) if room_no else ft.Container(),
                            ],
                            spacing=4,
                            tight=True,
                        ),
                    ],
                    spacing=1,
                    tight=True,
                )

                # Leave Type Badge
                type_badge = ft.Container(
                    content=ft.Text(ltype, size=10, weight=ft.FontWeight.W_600, color=colors["accent"]),
                    padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                    border_radius=5,
                    bgcolor=ft.Colors.with_opacity(0.09, colors["accent"]),
                )

                # Duration Cell
                duration_cell = ft.Column(
                    controls=[
                        ft.Text(f"{start_d} → {end_d}", size=10, weight=ft.FontWeight.W_500, no_wrap=True),
                        ft.Container(
                            content=ft.Text(f"{days} Day{'s' if days > 1 else ''}", size=9, weight=ft.FontWeight.BOLD, color=ft.Colors.INDIGO_400),
                            padding=ft.Padding.symmetric(horizontal=4, vertical=1),
                            border_radius=4,
                            bgcolor=ft.Colors.with_opacity(0.1, ft.Colors.INDIGO_400),
                        ),
                    ],
                    spacing=2,
                    tight=True,
                )

                # Reason / Destination Cell with Popup
                reason_cell = ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Text(reason[:18] + ("…" if len(reason) > 18 else ""), size=11, no_wrap=True),
                            ft.Icon(ft.Icons.INFO_OUTLINE_ROUNDED, size=12, color=colors["text_muted"]),
                        ],
                        spacing=3,
                        tight=True,
                    ),
                    on_click=lambda e, r=reason, d=dest, t=ltype, s=stu_name, dt=dept_time, rt=ret_time: self._show_leave_detail_dialog(s, t, r, d, dt, rt),
                    tooltip="Click to view destination and details",
                )

                # Parent Contact Cell
                contact_cell = ft.Text(parent_phone, size=11, color=colors["text_muted"], no_wrap=True)

                # Action Buttons
                actions = []
                if is_admin:
                    if status == "Pending":
                        actions.extend([
                            ft.IconButton(
                                icon=ft.Icons.CHECK_CIRCLE_ROUNDED,
                                icon_color=ft.Colors.GREEN_600,
                                icon_size=16,
                                tooltip="Approve Leave",
                                on_click=lambda e, lid=lid: self._confirm_status_change(lid, "Approved"),
                            ),
                            ft.IconButton(
                                icon=ft.Icons.CANCEL_ROUNDED,
                                icon_color=ft.Colors.RED_600,
                                icon_size=16,
                                tooltip="Reject Leave",
                                on_click=lambda e, lid=lid: self._confirm_status_change(lid, "Rejected"),
                            ),
                        ])
                    elif status == "Approved":
                        actions.append(
                            ft.FilledButton(
                                content=ft.Row([ft.Icon(ft.Icons.LOGOUT_ROUNDED, size=11), ft.Text("Depart", size=10, weight=ft.FontWeight.BOLD)], spacing=3, tight=True),
                                style=ft.ButtonStyle(bgcolor=ft.Colors.ORANGE_600, color=ft.Colors.WHITE, shape=ft.RoundedRectangleBorder(radius=5), padding=ft.Padding.symmetric(horizontal=6, vertical=3)),
                                tooltip="Mark Student Departed on Leave",
                                on_click=lambda e, lid=lid: self._confirm_status_change(lid, "On Leave"),
                            )
                        )
                    elif status == "On Leave":
                        actions.append(
                            ft.FilledButton(
                                content=ft.Row([ft.Icon(ft.Icons.LOGIN_ROUNDED, size=11), ft.Text("Return", size=10, weight=ft.FontWeight.BOLD)], spacing=3, tight=True),
                                style=ft.ButtonStyle(bgcolor=ft.Colors.GREEN_600, color=ft.Colors.WHITE, shape=ft.RoundedRectangleBorder(radius=5), padding=ft.Padding.symmetric(horizontal=6, vertical=3)),
                                tooltip="Mark Student Returned from Leave",
                                on_click=lambda e, lid=lid: self._confirm_status_change(lid, "Returned"),
                            )
                        )

                    # Delete action
                    actions.append(
                        ft.IconButton(
                            icon=ft.Icons.DELETE_OUTLINE_ROUNDED,
                            icon_color=ft.Colors.RED_400,
                            icon_size=15,
                            tooltip="Delete Record",
                            on_click=lambda e, lid=lid: self._confirm_delete_leave(lid),
                        )
                    )
                else:
                    # Student view actions
                    actions.append(
                        ft.IconButton(
                            icon=ft.Icons.VISIBILITY_OUTLINED,
                            icon_color=colors["accent"],
                            icon_size=16,
                            tooltip="View Leave Details",
                            on_click=lambda e, r=reason, d=dest, t=ltype, s=stu_name, dt=dept_time, rt=ret_time: self._show_leave_detail_dialog(s, t, r, d, dt, rt),
                        )
                    )

                action_row = ft.Row(controls=actions, spacing=2, tight=True)

                row_cells = [
                    student_cell,
                    type_badge,
                    duration_cell,
                    reason_cell,
                    contact_cell,
                    status_badge,
                    action_row,
                ]
                processed_rows.append(row_cells)

            columns = [
                {"title": "STUDENT", "weight": 20},
                {"title": "LEAVE TYPE", "weight": 14},
                {"title": "DURATION", "weight": 18},
                {"title": "REASON / DESTINATION", "weight": 18},
                {"title": "PARENT CONTACT", "weight": 12},
                {"title": "STATUS", "weight": 10},
                {"title": "ACTIONS", "weight": 8},
            ]

            table = build_responsive_table(
                columns=columns,
                rows=processed_rows,
                colors=colors,
                empty_message=f"No leave applications found under '{self.leave_filter}'.",
            )

            self.table_container.controls = [table]
            self.app_page.update()
        except Exception as err:
            self.table_container.controls = [ft.Text(f"Error loading leaves: {err}", color=ft.Colors.RED_400, size=11)]
            self.app_page.update()

    def _set_leave_filter(self, flt: str):
        self.leave_filter = flt
        self._load_leave_data()

    def _build_mini_kpi(self, title: str, count: str, icon: str, color_val, filter_val: str, is_active: bool, on_click) -> ft.Control:
        colors = get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)
        is_dark = self.app_page.theme_mode == ft.ThemeMode.DARK

        return ft.Container(
            content=ft.Row(
                controls=[
                    ft.Container(
                        content=ft.Icon(icon, size=16, color=color_val),
                        padding=6,
                        border_radius=7,
                        bgcolor=ft.Colors.with_opacity(0.12, color_val),
                    ),
                    ft.Column(
                        controls=[
                            ft.Text(title, size=10, color=colors["text_muted"], weight=ft.FontWeight.W_500),
                            ft.Text(count, size=14, weight=ft.FontWeight.BOLD),
                        ],
                        spacing=1,
                        tight=True,
                    ),
                ],
                spacing=8,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            padding=ft.Padding.symmetric(horizontal=12, vertical=8),
            border_radius=10,
            bgcolor=ft.Colors.with_opacity(0.15, color_val) if is_active else colors["surface"],
            border=ft.Border.all(1.5 if is_active else 1, color_val if is_active else colors["border"]),
            on_click=on_click,
            ink=True,
            expand=True,
        )

    # =========================================================================
    # DIALOGS
    # =========================================================================
    def _open_log_dialog(self, movement_type: str):
        is_student = self.user.get("role") == "student"
        sid_field = ft.TextField(
            label="Student ID (e.g. STU001)",
            value=self.user.get("student_id") or "" if is_student else "",
            read_only=is_student,
            border_radius=8,
            text_size=12,
            dense=True,
        )
        dlg_controls = [sid_field]
        dlg_height = 90
        remarks_field = None

        if movement_type == "Exit":
            remarks_field = ft.TextField(
                label="Destination / Purpose (Required) *",
                hint_text="e.g. Market, Hospital, Coaching, Library",
                border_radius=8,
                multiline=True,
                min_lines=2,
                max_lines=3,
                text_size=12,
                dense=True,
            )
            dlg_controls.append(remarks_field)
            dlg_height = 180

        dlg = ft.AlertDialog(
            title=ft.Row(
                controls=[
                    ft.Icon(
                        ft.Icons.LOGOUT_ROUNDED if movement_type == "Exit" else ft.Icons.LOGIN_ROUNDED,
                        color=ft.Colors.AMBER_600 if movement_type == "Exit" else ft.Colors.GREEN_600,
                        size=20,
                    ),
                    ft.Text(f"Record Gate {movement_type}", weight=ft.FontWeight.BOLD, size=15),
                ],
                spacing=8,
            ),
            content=ft.Container(
                content=ft.Column(dlg_controls, spacing=10),
                width=340,
                height=dlg_height,
            ),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dialog(dlg)),
                ft.FilledButton(
                    f"Record {movement_type}",
                    bgcolor=ft.Colors.AMBER_600 if movement_type == "Exit" else ft.Colors.GREEN_600,
                    color=ft.Colors.WHITE,
                    on_click=lambda _: self._submit_log(
                        dlg,
                        movement_type,
                        sid_field.value,
                        remarks_field.value if remarks_field else None,
                    ),
                ),
            ],
        )
        self.app_page.overlay.append(dlg)
        dlg.open = True
        self.app_page.update()

    def _open_apply_leave_dialog(self):
        is_student = self.user.get("role") == "student"
        today_str = datetime.now().strftime("%Y-%m-%d")

        # Student selection or display
        sid_field = ft.TextField(
            label="Student ID (e.g. STU006)",
            value=self.user.get("student_id") or "" if is_student else "",
            read_only=is_student,
            border_radius=8,
            text_size=12,
            dense=True,
        )

        leave_type_dropdown = ft.Dropdown(
            label="Leave Type",
            value="Home Visit",
            options=[
                ft.dropdown.Option("Home Visit", "🏡 Home Visit / Native Place"),
                ft.dropdown.Option("Medical Leave", "🏥 Medical / Health Emergency"),
                ft.dropdown.Option("Family Function", "🎉 Family Function / Wedding"),
                ft.dropdown.Option("Vacation", "🏖️ Vacation / Semester Break"),
                ft.dropdown.Option("Emergency", "⚠️ Personal Urgency / Emergency"),
                ft.dropdown.Option("Other", "📋 Other Outstation Leave"),
            ],
            border_radius=8,
            text_size=12,
            dense=True,
        )

        start_date_field = ft.TextField(
            label="Departure Date (YYYY-MM-DD)",
            value=today_str,
            hint_text="YYYY-MM-DD",
            border_radius=8,
            text_size=12,
            dense=True,
            expand=True,
        )

        end_date_field = ft.TextField(
            label="Return Date (YYYY-MM-DD)",
            hint_text="YYYY-MM-DD",
            border_radius=8,
            text_size=12,
            dense=True,
            expand=True,
        )

        reason_field = ft.TextField(
            label="Reason for Leave *",
            hint_text="Detailed reason for leaving hostel",
            multiline=True,
            min_lines=2,
            max_lines=3,
            border_radius=8,
            text_size=12,
            dense=True,
        )

        dest_field = ft.TextField(
            label="Destination City / Home Address",
            hint_text="e.g. Lucknow, Flat 204 Gomti Nagar",
            border_radius=8,
            text_size=12,
            dense=True,
        )

        parent_phone_field = ft.TextField(
            label="Parent / Guardian Contact Number",
            hint_text="10-digit mobile number",
            border_radius=8,
            text_size=12,
            dense=True,
        )

        def submit_leave(_):
            sid = sid_field.value.strip() if sid_field.value else ""
            if not sid:
                self._show_toast("Please provide a valid Student ID.", is_err=True)
                return
            if not start_date_field.value or not end_date_field.value:
                self._show_toast("Departure and Return dates are required.", is_err=True)
                return
            if not reason_field.value or not reason_field.value.strip():
                self._show_toast("Reason for leave is required.", is_err=True)
                return

            success, msg = apply_leave(
                student_id=sid,
                leave_type=leave_type_dropdown.value,
                start_date=start_date_field.value.strip(),
                end_date=end_date_field.value.strip(),
                reason=reason_field.value.strip(),
                destination_address=dest_field.value.strip() if dest_field.value else None,
                parent_contact=parent_phone_field.value.strip() if parent_phone_field.value else None,
                actor=self.user,
            )
            if success:
                dlg.open = False
                self._load_leave_data()
                self._show_toast(msg)
            else:
                self._show_toast(msg, is_err=True)

        dlg = ft.AlertDialog(
            title=ft.Row(
                controls=[
                    ft.Icon(ft.Icons.HOUSE_ROUNDED, color=get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)["accent"], size=20),
                    ft.Text("Apply Student Home Leave", weight=ft.FontWeight.BOLD, size=15),
                ],
                spacing=8,
            ),
            content=ft.Container(
                content=ft.Column(
                    controls=[
                        sid_field,
                        leave_type_dropdown,
                        ft.Row([start_date_field, end_date_field], spacing=8),
                        reason_field,
                        dest_field,
                        parent_phone_field,
                    ],
                    spacing=10,
                    scroll=ft.ScrollMode.AUTO,
                ),
                width=380,
                height=350,
            ),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dialog(dlg)),
                ft.FilledButton(
                    "Submit Application",
                    bgcolor=get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)["accent"],
                    color=ft.Colors.WHITE,
                    on_click=submit_leave,
                ),
            ],
        )
        self.app_page.overlay.append(dlg)
        dlg.open = True
        self.app_page.update()

    def _confirm_status_change(self, leave_id: int, new_status: str):
        colors = get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)

        action_labels = {
            "Approved": ("Approve Leave", ft.Colors.GREEN_600, ft.Icons.CHECK_ROUNDED),
            "Rejected": ("Reject Leave", ft.Colors.RED_600, ft.Icons.CANCEL_ROUNDED),
            "On Leave": ("Mark Departed", ft.Colors.ORANGE_600, ft.Icons.LOGOUT_ROUNDED),
            "Returned": ("Mark Returned", ft.Colors.GREEN_600, ft.Icons.LOGIN_ROUNDED),
        }
        title_text, btn_color, icon_name = action_labels.get(new_status, ("Update Status", colors["accent"], ft.Icons.EDIT_ROUNDED))

        def execute_change(_):
            dlg.open = False
            self.app_page.update()
            success, msg = update_leave_status(leave_id=leave_id, new_status=new_status, actor=self.user)
            if success:
                self._load_leave_data()
                self._show_toast(msg)
            else:
                self._show_toast(msg, is_err=True)

        dlg = ft.AlertDialog(
            title=ft.Row([ft.Icon(icon_name, color=btn_color, size=20), ft.Text(title_text, weight=ft.FontWeight.BOLD, size=15)], spacing=8),
            content=ft.Text(f"Are you sure you want to change this leave status to '{new_status}'?", size=12),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dialog(dlg)),
                ft.FilledButton(title_text, bgcolor=btn_color, color=ft.Colors.WHITE, on_click=execute_change),
            ],
        )
        self.app_page.overlay.append(dlg)
        dlg.open = True
        self.app_page.update()

    def _confirm_delete_leave(self, leave_id: int):
        def execute_delete(_):
            dlg.open = False
            self.app_page.update()
            success, msg = delete_leave(leave_id=leave_id, actor=self.user)
            if success:
                self._load_leave_data()
                self._show_toast(msg)
            else:
                self._show_toast(msg, is_err=True)

        dlg = ft.AlertDialog(
            title=ft.Row([ft.Icon(ft.Icons.DELETE_ROUNDED, color=ft.Colors.RED_600, size=20), ft.Text("Delete Leave Record", weight=ft.FontWeight.BOLD, size=15)], spacing=8),
            content=ft.Text("Are you sure you want to permanently delete this leave application?", size=12),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dialog(dlg)),
                ft.FilledButton("Delete", bgcolor=ft.Colors.RED_600, color=ft.Colors.WHITE, on_click=execute_delete),
            ],
        )
        self.app_page.overlay.append(dlg)
        dlg.open = True
        self.app_page.update()

    def _show_leave_detail_dialog(self, student_name, leave_type, reason, destination, dep_time, ret_time):
        colors = get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)

        dlg = ft.AlertDialog(
            title=ft.Row(
                controls=[
                    ft.Icon(ft.Icons.HOUSE_ROUNDED, color=colors["accent"], size=20),
                    ft.Text(f"Leave Details: {student_name}", weight=ft.FontWeight.BOLD, size=15),
                ],
                spacing=8,
            ),
            content=ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Text(f"Type: {leave_type}", size=12, weight=ft.FontWeight.BOLD),
                        ft.Text("Reason:", size=11, weight=ft.FontWeight.W_600, color=colors["text_muted"]),
                        ft.Container(
                            content=ft.Text(reason or "—", size=12),
                            padding=8,
                            border_radius=6,
                            bgcolor=colors["surface_alt"],
                        ),
                        ft.Text("Destination Address:", size=11, weight=ft.FontWeight.W_600, color=colors["text_muted"]),
                        ft.Container(
                            content=ft.Text(destination or "—", size=12),
                            padding=8,
                            border_radius=6,
                            bgcolor=colors["surface_alt"],
                        ),
                        ft.Text(f"Actual Departure: {dep_time or 'Not departed yet'}", size=11, color=colors["text_muted"]),
                        ft.Text(f"Actual Return: {ret_time or 'Not returned yet'}", size=11, color=colors["text_muted"]),
                    ],
                    spacing=8,
                    tight=True,
                ),
                width=340,
            ),
            actions=[
                ft.FilledButton("Close", bgcolor=colors["accent"], color=ft.Colors.WHITE, on_click=lambda _: self._close_dialog(dlg)),
            ],
        )
        self.app_page.overlay.append(dlg)
        dlg.open = True
        self.app_page.update()

    def _close_dialog(self, dlg):
        dlg.open = False
        self.app_page.update()

    def _submit_log(self, dlg, mtype, sid, remarks=None):
        sid_clean = (sid or "").strip()
        if not sid_clean:
            self._show_toast("Please enter a valid Student ID.", is_err=True)
            return

        if mtype == "Exit":
            rem_clean = (remarks or "").strip()
            if not rem_clean:
                self._show_toast("Destination / Purpose is required when marking exit!", is_err=True)
                return
            remarks = rem_clean
        else:
            remarks = None

        fn = mark_entry if mtype == "Entry" else mark_exit
        try:
            success, msg = fn(student_id=sid_clean, actor=self.user, remarks=remarks)
        except Exception as e:
            success, msg = False, str(e)
        if success:
            dlg.open = False
            self._load_daily_data()
            self._show_toast(f"{mtype} marked successfully!")
        else:
            self._show_toast(f"Failed: {msg}", is_err=True)

    def _show_remark_detail_dialog(self, remark_text):
        colors = get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)
        dlg = ft.AlertDialog(
            title=ft.Row(
                controls=[
                    ft.Icon(ft.Icons.PLACE_ROUNDED, color=ft.Colors.INDIGO_400, size=20),
                    ft.Text("Gatepass Exit Purpose", weight=ft.FontWeight.BOLD, size=15),
                ],
                spacing=8,
            ),
            content=ft.Container(
                content=ft.Text(remark_text or "—", size=13, weight=ft.FontWeight.W_500),
                padding=14,
                border_radius=8,
                bgcolor=colors["surface_alt"],
                border=ft.Border.all(1, colors["border"]),
                width=320,
            ),
            actions=[
                ft.FilledButton(
                    "Close",
                    bgcolor=colors["accent"],
                    color=ft.Colors.WHITE,
                    on_click=lambda _: self._close_dialog(dlg),
                ),
            ],
        )
        self.app_page.overlay.append(dlg)
        dlg.open = True
        self.app_page.update()

    def _confirm_quick_entry(self, student_id: str, student_name: str):
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        def do_entry(_):
            dlg.open = False
            self.app_page.update()
            success, msg = mark_entry(student_id=student_id, actor=self.user)
            if success:
                self._load_daily_data()
                self._show_toast(f"Entry recorded for {student_name} ({student_id}) successfully!")
            else:
                self._show_toast(f"Failed to record entry: {msg}", is_err=True)

        dlg = ft.AlertDialog(
            title=ft.Row(
                controls=[
                    ft.Icon(ft.Icons.LOGIN_ROUNDED, color=ft.Colors.GREEN_600, size=20),
                    ft.Text(f"Mark Gate Entry: {student_name}", weight=ft.FontWeight.BOLD, size=15),
                ],
                spacing=8,
            ),
            content=ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Text(f"Record hostel gate entry for student {student_name} ({student_id})?", size=12),
                        ft.Container(
                            content=ft.Row([
                                ft.Icon(ft.Icons.ACCESS_TIME_ROUNDED, size=13, color=ft.Colors.GREEN_600),
                                ft.Text(f"Entry Timestamp: {now_str}", size=11, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_600),
                            ], spacing=5),
                            padding=8,
                            border_radius=6,
                            bgcolor=ft.Colors.with_opacity(0.08, ft.Colors.GREEN_600),
                        ),
                        ft.Text("This will mark the student as present inside the hostel premises.", size=10, color=get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)["text_muted"]),
                    ],
                    spacing=6,
                    tight=True,
                ),
                width=340,
            ),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dialog(dlg)),
                ft.FilledButton(
                    content=ft.Row([
                        ft.Icon(ft.Icons.CHECK_ROUNDED, size=13, color=ft.Colors.WHITE),
                        ft.Text("Confirm Mark Entry", color=ft.Colors.WHITE, weight=ft.FontWeight.BOLD, size=11),
                    ], spacing=3, tight=True),
                    bgcolor=ft.Colors.GREEN_600,
                    on_click=do_entry,
                ),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        self.app_page.overlay.append(dlg)
        dlg.open = True
        self.app_page.update()

    def _show_toast(self, message: str, is_err: bool = False):
        try:
            sb = ft.SnackBar(
                content=ft.Text(message, color=ft.Colors.WHITE, size=12),
                bgcolor=ft.Colors.RED_600 if is_err else ft.Colors.GREEN_600,
                behavior=ft.SnackBarBehavior.FLOATING,
                shape=ft.RoundedRectangleBorder(radius=8),
                duration=ft.Duration(seconds=3),
                show_close_icon=True,
            )
            self.app_page.show_dialog(sb)
        except Exception:
            pass
