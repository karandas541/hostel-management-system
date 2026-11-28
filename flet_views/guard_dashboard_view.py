"""Security Guard & Main Gate Checkpost Dashboard.
Real-time student outpass tracking, biometric gate scanning, visitor passes,
curfew alerts, and emergency warden intercom.
"""

from datetime import datetime
import flet as ft

from flet_views.theme import get_colors, build_responsive_table
from services.guard_service import (
    get_guard_dashboard_stats,
    get_students_currently_outside,
    get_all_students_for_gate_lookup,
    record_student_gate_movement,
    get_visitor_logs,
    record_visitor_entry,
    mark_visitor_exit,
    get_security_incidents,
    record_security_incident,
    get_guard_shift_notes,
    save_guard_shift_note,
    record_quick_delivery,
    verify_qr_gate_pass,
    record_vehicle_entry,
    record_vehicle_exit,
    get_vehicle_entries,
    record_student_late_entry,
)
from services.attendance_service import get_today_attendance


class GuardDashboardSubView(ft.Column):
    """Modern compact SaaS Security Guard Checkpost Dashboard."""

    def __init__(self, page: ft.Page, user: dict, on_navigate=None, toggle_theme_fn=None, initial_tab=0):
        super().__init__()
        self.app_page = page
        self.user = user
        self.on_navigate = on_navigate
        self.toggle_theme_fn = toggle_theme_fn
        self.expand = True
        self.spacing = 10
        self.scroll = ft.ScrollMode.AUTO

        # State
        self.selected_tab_idx = initial_tab
        self.stats = {}
        self.outside_students = []
        self.lookup_students = []
        self.visitor_logs = []
        self.today_logs = []
        self.incidents = []
        self.shift_notes = []
        self.visitor_filter = "All"
        self.selected_student_for_scan = None

        # Containers
        self.header_area = ft.Container()
        self.kpi_container = ft.Row(wrap=True, spacing=10)
        self.scanner_container = ft.Container()
        self.tab_header_row = ft.Row(spacing=6)
        self.tab_content_area = ft.Container()

        self.controls = [
            self.header_area,
            self.kpi_container,
            self.scanner_container,
            ft.Container(content=self.tab_header_row, padding=ft.Padding.symmetric(vertical=2)),
            self.tab_content_area,
            ft.Container(height=24),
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
            self.stats = get_guard_dashboard_stats(self.user)
            self.outside_students = get_students_currently_outside(self.user)
            self.lookup_students = get_all_students_for_gate_lookup(self.user)
            self.visitor_logs = get_visitor_logs(self.user)
            self.today_logs = get_today_attendance(self.user)
            self.incidents = get_security_incidents(self.user)
            self.shift_notes = get_guard_shift_notes(self.user)

            self._build_header_card(colors)
            self._build_kpi_cards(colors)
            self._build_scanner_card(colors)
            self._update_tab_buttons()
            self._render_current_tab_content()
            self._safe_update()
        except Exception as e:
            self.tab_content_area.content = ft.Text(f"Error loading security desk: {e}", color=ft.Colors.RED_400)
            self._safe_update()

    def _build_header_card(self, colors: dict):
        is_curfew = self.stats.get("is_curfew", False)
        outside_count = self.stats.get("outside_students", 0)

        curfew_color = ft.Colors.RED_600 if is_curfew else ft.Colors.GREEN_600
        curfew_text = (
            f"NIGHT CURFEW ACTIVE (9 PM - 6 AM)"
            if is_curfew
            else "DAY SECURITY PROTOCOL (GATES OPEN)"
        )
        curfew_icon = ft.Icons.LOCK_CLOCK_ROUNDED if is_curfew else ft.Icons.SHIELD_ROUNDED

        self.header_area.content = ft.Container(
            content=ft.Row(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Container(
                                content=ft.Icon(ft.Icons.SECURITY_ROUNDED, size=16, color=ft.Colors.WHITE),
                                width=32,
                                height=32,
                                border_radius=8,
                                bgcolor=ft.Colors.BLUE_GREY_800,
                                alignment=ft.Alignment.CENTER,
                            ),
                            ft.Column(
                                controls=[
                                    ft.Row(
                                        controls=[
                                            ft.Text("MAIN GATE SECURITY DESK", size=13, weight=ft.FontWeight.BOLD),
                                            ft.Container(
                                                content=ft.Row([
                                                    ft.Icon(curfew_icon, size=10, color=curfew_color),
                                                    ft.Text(curfew_text, size=8.5, weight=ft.FontWeight.BOLD, color=curfew_color),
                                                ], spacing=3, tight=True),
                                                padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                                                border_radius=6,
                                                bgcolor=ft.Colors.with_opacity(0.12, curfew_color),
                                            ),
                                        ],
                                        spacing=6,
                                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                    ),
                                    ft.Text(
                                        f"Officer on Duty: {self.user.get('full_name', 'Security Guard')} · Checkpost 1 · Biometric Scanner Online",
                                        size=9.5,
                                        color=colors["text_muted"],
                                        no_wrap=True,
                                        overflow=ft.TextOverflow.ELLIPSIS,
                                    ),
                                ],
                                spacing=1,
                            ),
                        ],
                        spacing=8,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        expand=True,
                    ),
                    ft.Row(
                        controls=[
                            ft.OutlinedButton(
                                content=ft.Row([
                                    ft.Icon(ft.Icons.PERSON_ADD_ROUNDED, size=11),
                                    ft.Text("Log Visitor", size=9.5, weight=ft.FontWeight.BOLD),
                                ], spacing=3),
                                style=ft.ButtonStyle(
                                    shape=ft.RoundedRectangleBorder(radius=6),
                                    padding=ft.Padding.symmetric(horizontal=8, vertical=3),
                                ),
                                on_click=lambda _: self._open_add_visitor_dialog(),
                            ),
                            ft.FilledButton(
                                content=ft.Row([
                                    ft.Icon(ft.Icons.REFRESH_ROUNDED, size=11, color=ft.Colors.WHITE),
                                    ft.Text("Refresh", size=9.5, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                                ], spacing=3),
                                style=ft.ButtonStyle(
                                    bgcolor=ft.Colors.INDIGO_600,
                                    shape=ft.RoundedRectangleBorder(radius=6),
                                    padding=ft.Padding.symmetric(horizontal=8, vertical=3),
                                ),
                                on_click=lambda _: self.load_data(),
                            ),
                        ],
                        spacing=6,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            padding=ft.Padding.symmetric(horizontal=10, vertical=8),
            border_radius=10,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, colors["border"]),
        )

    def _build_kpi_cards(self, colors: dict):
        s = self.stats
        inside = s.get("inside_students", 0)
        outside = s.get("outside_students", 0)
        leave = s.get("on_leave", 0)
        visitors = s.get("active_visitors", 0)

        outside_color = ft.Colors.RED_500 if (outside > 0 and s.get("is_curfew")) else (ft.Colors.AMBER_600 if outside > 0 else ft.Colors.GREEN_600)

        self.kpi_container.controls = [
            self._create_kpi_card(
                "Hostel Occupancy",
                f"{inside} In Campus",
                f"Perimeter verified safe",
                ft.Icons.DOMAIN_VERIFICATION_ROUNDED,
                ft.Colors.GREEN_600,
                colors,
            ),
            self._create_kpi_card(
                "Outpass Watchlist",
                f"{outside} Outside",
                "Late Curfew Alert!" if (outside > 0 and s.get("is_curfew")) else ("Active Outpasses" if outside > 0 else "All students inside"),
                ft.Icons.DIRECTIONS_WALK_ROUNDED,
                outside_color,
                colors,
            ),
            self._create_kpi_card(
                "Approved Home Leave",
                f"{leave} on Leave",
                "Multi-day outstation passes",
                ft.Icons.HOUSE_ROUNDED,
                ft.Colors.BLUE_600,
                colors,
            ),
            self._create_kpi_card(
                "Active Visitors",
                f"{visitors} in Campus",
                "Passes active at gate",
                ft.Icons.BADGE_ROUNDED,
                ft.Colors.INDIGO_500,
                colors,
            ),
        ]

    def _create_kpi_card(self, title: str, value: str, subtext: str, icon, color, colors: dict) -> ft.Control:
        return ft.Container(
            content=ft.Row(
                controls=[
                    ft.Container(
                        content=ft.Icon(icon, size=18, color=color),
                        width=38,
                        height=38,
                        border_radius=10,
                        bgcolor=ft.Colors.with_opacity(0.12, color),
                        alignment=ft.Alignment.CENTER,
                    ),
                    ft.Column(
                        controls=[
                            ft.Text(title, size=11.5, weight=ft.FontWeight.W_500, color=colors["text_muted"], no_wrap=True),
                            ft.Text(value, size=18, weight=ft.FontWeight.BOLD, no_wrap=True, overflow=ft.TextOverflow.ELLIPSIS),
                            ft.Text(subtext, size=11, weight=ft.FontWeight.W_500, color=color, no_wrap=True, overflow=ft.TextOverflow.ELLIPSIS),
                        ],
                        spacing=1,
                        expand=True,
                    ),
                ],
                spacing=10,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            padding=ft.Padding.symmetric(horizontal=12, vertical=10),
            border_radius=10,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, colors["border"]),
            width=230,
        )

    def _build_scanner_card(self, colors: dict):
        """Express Gatepass & Biometric Check-in / Outpass Scanner Bar."""
        options = [
            ft.dropdown.Option(
                key=s["student_id"],
                text=f"{s['student_id']} - {s['name']} (Room {s['room']}) [{s['status']}]"
            )
            for s in self.lookup_students
        ]

        self.student_dd = ft.Dropdown(
            hint_text="Select student ID or scan biometric/barcode...",
            options=options,
            dense=True,
            border_radius=8,
            text_size=10.5,
            expand=3,
            on_select=self._on_student_selected,
        )

        self.remarks_input = ft.TextField(
            hint_text="Outpass purpose (Market, Coaching, Library, Medical)...",
            dense=True,
            border_radius=8,
            text_size=10.5,
            expand=3,
        )

        self.student_info_display = ft.Container(
            content=ft.Text("Select student to view gate status & photo badge.", size=10, color=colors["text_muted"]),
            expand=True,
            alignment=ft.Alignment.CENTER_LEFT,
        )

        self.qr_token_input = ft.TextField(
            hint_text="Enter or scan QR Gate Pass token (e.g. GP-STU005-XXXX)...",
            dense=True,
            border_radius=8,
            text_size=10.5,
            expand=3,
        )

        self.scanner_container.content = ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Row([
                                ft.Icon(ft.Icons.QR_CODE_SCANNER_ROUNDED, size=14, color=ft.Colors.INDIGO_600),
                                ft.Text("Express Gate Movement Scanner (Biometric & Outpass)", size=11, weight=ft.FontWeight.BOLD),
                            ], spacing=5),
                            ft.Text("Parent is instantly alerted on Entry & Exit", size=9.5, color=colors["text_muted"]),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                    ft.Row(
                        controls=[
                            self.student_dd,
                            self.remarks_input,
                            ft.FilledButton(
                                content=ft.Row([
                                    ft.Icon(ft.Icons.LOGIN_ROUNDED, size=11, color=ft.Colors.WHITE),
                                    ft.Text("Mark Entry", size=10, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                                ], spacing=3),
                                style=ft.ButtonStyle(
                                    bgcolor=ft.Colors.GREEN_600,
                                    shape=ft.RoundedRectangleBorder(radius=6),
                                    padding=ft.Padding.symmetric(horizontal=10, vertical=3),
                                ),
                                on_click=lambda _: self._execute_gate_action("Entry"),
                            ),
                            ft.FilledButton(
                                content=ft.Row([
                                    ft.Icon(ft.Icons.LOGOUT_ROUNDED, size=11, color=ft.Colors.WHITE),
                                    ft.Text("Mark Exit (Outpass)", size=10, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                                ], spacing=3),
                                style=ft.ButtonStyle(
                                    bgcolor=ft.Colors.AMBER_600,
                                    shape=ft.RoundedRectangleBorder(radius=6),
                                    padding=ft.Padding.symmetric(horizontal=10, vertical=3),
                                ),
                                on_click=lambda _: self._execute_gate_action("Exit"),
                            ),
                            ft.FilledButton(
                                content=ft.Row([
                                    ft.Icon(ft.Icons.NIGHTLIGHT_ROUNDED, size=11, color=ft.Colors.WHITE),
                                    ft.Text("Late Entry", size=10, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                                ], spacing=3),
                                style=ft.ButtonStyle(
                                    bgcolor=ft.Colors.RED_700,
                                    shape=ft.RoundedRectangleBorder(radius=6),
                                    padding=ft.Padding.symmetric(horizontal=10, vertical=3),
                                ),
                                on_click=lambda _: self._mark_late_entry(),
                            ),
                        ],
                        spacing=6,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    ft.Row(
                        controls=[
                            self.qr_token_input,
                            ft.FilledButton(
                                content=ft.Row([
                                    ft.Icon(ft.Icons.QR_CODE_2_ROUNDED, size=12, color=ft.Colors.WHITE),
                                    ft.Text("Verify QR Pass", size=10, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                                ], spacing=4),
                                style=ft.ButtonStyle(
                                    bgcolor=ft.Colors.TEAL_700,
                                    shape=ft.RoundedRectangleBorder(radius=6),
                                    padding=ft.Padding.symmetric(horizontal=12, vertical=4),
                                ),
                                on_click=lambda _: self._verify_qr_pass(),
                            ),
                        ],
                        spacing=6,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    self.student_info_display,
                ],
                spacing=6,
            ),
            padding=ft.Padding.symmetric(horizontal=10, vertical=8),
            border_radius=10,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, colors["border"]),
        )

    def _on_student_selected(self, e):
        colors = get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)
        code = self.student_dd.value
        if not code and e is not None:
            if hasattr(e, "control") and getattr(e.control, "value", None):
                code = e.control.value
            elif hasattr(e, "data") and e.data:
                code = e.data
        if not code:
            return

        student = next((s for s in self.lookup_students if s["student_id"] == code), None)
        if not student:
            return

        self.selected_student_for_scan = student
        status_color = ft.Colors.GREEN_600 if student["status"] == "In Campus" else (ft.Colors.AMBER_600 if student["status"] == "Outside" else ft.Colors.BLUE_600)

        self.student_info_display.content = ft.Row(
            controls=[
                ft.CircleAvatar(
                    content=ft.Text(student["name"][0].upper(), size=11, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                    radius=12,
                    bgcolor=ft.Colors.INDIGO_600,
                ),
                ft.Text(f"{student['name']} ({student['student_id']})", size=10.5, weight=ft.FontWeight.BOLD),
                ft.Text(f"Room: {student['room']} (Bed {student['bed']}) · Phone: {student['phone']}", size=9.5, color=colors["text_muted"]),
                ft.Container(
                    content=ft.Text(f"Current Status: {student['status']}", size=8.5, weight=ft.FontWeight.BOLD, color=status_color),
                    padding=ft.Padding.symmetric(horizontal=6, vertical=1),
                    border_radius=5,
                    bgcolor=ft.Colors.with_opacity(0.12, status_color),
                ),
            ],
            spacing=8,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )
        self._safe_update(self.student_info_display)

    def _execute_gate_action(self, action: str):
        student_code = self.student_dd.value
        if not student_code and self.selected_student_for_scan:
            student_code = self.selected_student_for_scan.get("student_id")
        if not student_code:
            self._show_toast("Please select a student first.", is_error=True)
            return

        remarks = self.remarks_input.value or f"Gate 1 {action}"

        ok, msg = record_student_gate_movement(student_code, action, remarks, actor=self.user)
        if ok:
            self._show_toast(f"✅ {action} recorded for {student_code}. Parent notified!")
            self.remarks_input.value = ""
            self.load_data()
        else:
            self._show_toast(f"❌ {msg}", is_error=True)

    def _show_toast(self, message: str, is_error=False):
        try:
            sb = ft.SnackBar(
                content=ft.Text(message, size=11, color=ft.Colors.WHITE),
                bgcolor=ft.Colors.RED_600 if is_error else ft.Colors.GREEN_700,
            )
            if hasattr(self.app_page, "show_dialog"):
                self.app_page.show_dialog(sb)
            else:
                self.app_page.snack_bar = sb
                self.app_page.snack_bar.open = True
            self.app_page.update()
        except Exception:
            pass

    def _update_tab_buttons(self):
        colors = get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)
        tabs = [
            ("🚨 Outside Watchlist", 0),
            ("📋 Today's Movements", 1),
            ("👥 Visitor & Delivery Log", 2),
            ("🚗 Vehicle Register", 5),
            ("⚠️ Security Incidents", 3),
            ("📞 Handover Briefing & SOS", 4),
        ]
        buttons = []
        for label, idx in tabs:
            is_active = (self.selected_tab_idx == idx)
            btn = ft.Container(
                content=ft.Text(
                    label,
                    size=9.5,
                    weight=ft.FontWeight.BOLD if is_active else ft.FontWeight.W_500,
                    color=ft.Colors.WHITE if is_active else colors["text_muted"],
                    no_wrap=True,
                    overflow=ft.TextOverflow.ELLIPSIS,
                    text_align=ft.TextAlign.CENTER,
                ),
                padding=ft.Padding.symmetric(horizontal=4, vertical=6),
                border_radius=7,
                bgcolor=ft.Colors.INDIGO_600 if is_active else ft.Colors.TRANSPARENT,
                border=ft.Border.all(1, ft.Colors.INDIGO_600 if is_active else colors["border"]),
                alignment=ft.Alignment.CENTER,
                expand=True,
                ink=True,
                on_click=lambda _, i=idx: self._on_switch_tab(i),
            )
            buttons.append(btn)

        self.tab_header_row.controls = buttons

    def _on_switch_tab(self, idx: int):
        self.selected_tab_idx = idx
        self._update_tab_buttons()
        self._render_current_tab_content()
        self._safe_update(self.tab_header_row)
        self._safe_update(self.tab_content_area)

    def _render_current_tab_content(self):
        colors = get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)
        if self.selected_tab_idx == 0:
            self.tab_content_area.content = self._build_outside_watchlist_tab(colors)
        elif self.selected_tab_idx == 1:
            self.tab_content_area.content = self._build_movements_tab(colors)
        elif self.selected_tab_idx == 2:
            self.tab_content_area.content = self._build_visitors_tab(colors)
        elif self.selected_tab_idx == 3:
            self.tab_content_area.content = self._build_incidents_tab(colors)
        elif self.selected_tab_idx == 5:
            self.tab_content_area.content = self._build_vehicles_tab(colors)
        else:
            self.tab_content_area.content = self._build_sos_tab(colors)

    # ── TAB 0: OUTSIDE WATCHLIST ──────────────────────────────────────────
    def _build_outside_watchlist_tab(self, colors: dict) -> ft.Control:
        if not self.outside_students:
            return ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Icon(ft.Icons.CHECK_CIRCLE_ROUNDED, size=28, color=ft.Colors.GREEN_600),
                        ft.Text("All Students Accounted For", size=12, weight=ft.FontWeight.BOLD),
                        ft.Text("Zero students currently outside on outpass. Perimeter secured.", size=10, color=colors["text_muted"]),
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=4,
                ),
                padding=24,
                alignment=ft.Alignment.CENTER,
                border_radius=10,
                bgcolor=colors["surface"],
                border=ft.Border.all(1, colors["border"]),
            )

        rows = []
        for s in self.outside_students:
            rows.append(
                ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Text(f"{s['name']} ({s['student_id']})", size=10.5, weight=ft.FontWeight.BOLD, expand=3),
                            ft.Text(f"Room {s['room_number']}", size=10, color=colors["text_muted"], expand=2),
                            ft.Text(f"Exit: {s['exit_time']}", size=10, color=ft.Colors.AMBER_600, weight=ft.FontWeight.W_500, expand=2),
                            ft.Text(s['duration'], size=10, color=ft.Colors.RED_500 if "h" in s['duration'] else colors["text_muted"], expand=2),
                            ft.Text(s['remarks'], size=9.5, color=colors["text_muted"], no_wrap=True, overflow=ft.TextOverflow.ELLIPSIS, expand=3),
                            ft.Text(f"Phone: {s['phone']}", size=9.5, color=colors["text_muted"], expand=2),
                            ft.Container(
                                content=ft.FilledButton(
                                    content=ft.Row([
                                        ft.Icon(ft.Icons.LOGIN_ROUNDED, size=10, color=ft.Colors.WHITE),
                                        ft.Text("Mark Entry", size=9.5, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                                    ], spacing=2),
                                    style=ft.ButtonStyle(
                                        bgcolor=ft.Colors.GREEN_600,
                                        shape=ft.RoundedRectangleBorder(radius=5),
                                        padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                                    ),
                                    on_click=lambda _, code=s['student_id']: self._quick_checkin(code),
                                ),
                                expand=2,
                                alignment=ft.Alignment.CENTER_RIGHT,
                            ),
                        ],
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    padding=ft.Padding.symmetric(horizontal=6, vertical=5),
                    border=ft.Border(bottom=ft.BorderSide(1, colors["border"])),
                )
            )

        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Row([
                                ft.Icon(ft.Icons.DIRECTIONS_WALK_ROUNDED, size=14, color=ft.Colors.AMBER_600),
                                ft.Text(f"Students Currently Outside on Outpass ({len(self.outside_students)})", size=11.5, weight=ft.FontWeight.BOLD),
                            ], spacing=6),
                            ft.Text("Curfew Closes at 9:00 PM Strict", size=9.5, color=ft.Colors.RED_500, weight=ft.FontWeight.BOLD),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                    ft.Column(controls=rows, spacing=0, scroll=ft.ScrollMode.AUTO, height=260),
                ],
                spacing=8,
            ),
            padding=12,
            border_radius=10,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, colors["border"]),
        )

    def _quick_checkin(self, student_code: str):
        ok, msg = record_student_gate_movement(student_code, "Entry", remarks="Gate 1 Return", actor=self.user)
        if ok:
            self._show_toast(f"✅ {student_code} checked back into hostel!")
            self.load_data()
        else:
            self._show_toast(f"❌ {msg}", is_error=True)

    # ── TAB 1: TODAY'S MOVEMENTS FEED ─────────────────────────────────────
    def _build_movements_tab(self, colors: dict) -> ft.Control:
        if not self.today_logs:
            return ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Icon(ft.Icons.NOTIFICATIONS_NONE_ROUNDED, size=28, color=colors["text_muted"]),
                        ft.Text("No gate movements recorded today yet.", size=11, color=colors["text_muted"]),
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=4,
                ),
                padding=24,
                alignment=ft.Alignment.CENTER,
                border_radius=10,
                bgcolor=colors["surface"],
                border=ft.Border.all(1, colors["border"]),
            )

        log_rows = []
        for r in self.today_logs:
            # (id, student_id, name, entry_time, exit_time, attendance_date, remarks)
            aid, stu_code, stu_name, entry_t, exit_t, att_date = r[:6]
            remarks = r[6] if len(r) > 6 else "—"

            if exit_t and not entry_t:
                badge = ft.Container(
                    content=ft.Text("OUTPASS EXIT", size=8.5, weight=ft.FontWeight.BOLD, color=ft.Colors.AMBER_600),
                    padding=ft.Padding.symmetric(horizontal=5, vertical=1),
                    border_radius=4,
                    bgcolor=ft.Colors.with_opacity(0.12, ft.Colors.AMBER_600),
                )
                time_str = f"Exit: {str(exit_t)[11:16]}"
                time_color = ft.Colors.AMBER_600
            elif entry_t and not exit_t:
                badge = ft.Container(
                    content=ft.Text("CAMPUS ENTRY", size=8.5, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_600),
                    padding=ft.Padding.symmetric(horizontal=5, vertical=1),
                    border_radius=4,
                    bgcolor=ft.Colors.with_opacity(0.12, ft.Colors.GREEN_600),
                )
                time_str = f"Entry: {str(entry_t)[11:16]}"
                time_color = ft.Colors.GREEN_600
            else:
                badge = ft.Container(
                    content=ft.Text("COMPLETED TRIP", size=8.5, weight=ft.FontWeight.BOLD, color=ft.Colors.BLUE_600),
                    padding=ft.Padding.symmetric(horizontal=5, vertical=1),
                    border_radius=4,
                    bgcolor=ft.Colors.with_opacity(0.12, ft.Colors.BLUE_600),
                )
                time_str = f"Out {str(exit_t)[11:16]} → In {str(entry_t)[11:16]}"
                time_color = colors["text"]

            log_rows.append(
                ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Text(f"{stu_name} ({stu_code})", size=10.5, weight=ft.FontWeight.BOLD, expand=3),
                            ft.Container(content=badge, expand=2),
                            ft.Text(time_str, size=10, weight=ft.FontWeight.W_500, color=time_color, expand=2),
                            ft.Text(remarks or "—", size=9.5, color=colors["text_muted"], no_wrap=True, overflow=ft.TextOverflow.ELLIPSIS, expand=3),
                            ft.Text("Gate 1 Main", size=9, color=colors["text_muted"], expand=1),
                        ],
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    padding=ft.Padding.symmetric(horizontal=6, vertical=5),
                    border=ft.Border(bottom=ft.BorderSide(1, colors["border"])),
                )
            )

        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Row([
                                ft.Icon(ft.Icons.HISTORY_ROUNDED, size=14, color=ft.Colors.INDIGO_600),
                                ft.Text(f"Continuous Gate Telemetry Feed ({len(self.today_logs)} movements today)", size=11.5, weight=ft.FontWeight.BOLD),
                            ], spacing=6),
                            ft.Text("Real-Time Parent SMS / In-App Notified", size=9.5, color=ft.Colors.GREEN_600, weight=ft.FontWeight.BOLD),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                    ft.Column(controls=log_rows, spacing=0, scroll=ft.ScrollMode.AUTO, height=260),
                ],
                spacing=8,
            ),
            padding=12,
            border_radius=10,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, colors["border"]),
        )

    # ── TAB 2: VISITOR & DELIVERY DESK ────────────────────────────────────
    def _build_visitors_tab(self, colors: dict) -> ft.Control:
        def _filter_btn(label, mode):
            is_active = (self.visitor_filter == mode)
            return ft.Container(
                content=ft.Text(label, size=9.5, weight=ft.FontWeight.BOLD if is_active else ft.FontWeight.W_500, color=ft.Colors.WHITE if is_active else colors["text_muted"]),
                padding=ft.Padding.symmetric(horizontal=8, vertical=4),
                border_radius=6,
                bgcolor=ft.Colors.INDIGO_600 if is_active else ft.Colors.TRANSPARENT,
                border=ft.Border.all(1, ft.Colors.INDIGO_600 if is_active else colors["border"]),
                ink=True,
                on_click=lambda _: self._set_visitor_filter(mode),
            )

        filter_row = ft.Row([
            _filter_btn("All Visitors & Deliveries", "All"),
            _filter_btn("Inside Campus", "Inside Campus"),
            _filter_btn("Exited", "Exited"),
        ], spacing=6)

        filtered_visitors = []
        for v in self.visitor_logs:
            if self.visitor_filter == "Inside Campus" and v["status"] != "Inside Campus":
                continue
            if self.visitor_filter == "Exited" and v["status"] == "Inside Campus":
                continue
            filtered_visitors.append(v)

        rows = []
        for v in filtered_visitors:
            is_inside = (v["status"] == "Inside Campus")
            status_color = ft.Colors.GREEN_600 if is_inside else colors["text_muted"]

            badge = ft.Container(
                content=ft.Text(v["status"], size=8.5, weight=ft.FontWeight.BOLD, color=status_color),
                padding=ft.Padding.symmetric(horizontal=5, vertical=1),
                border_radius=4,
                bgcolor=ft.Colors.with_opacity(0.12, status_color),
            )

            action_ctrl = ft.Container()
            if is_inside:
                action_ctrl = ft.FilledButton(
                    content=ft.Row([
                        ft.Icon(ft.Icons.LOGOUT_ROUNDED, size=10, color=ft.Colors.WHITE),
                        ft.Text("Mark Exit", size=9, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                    ], spacing=2),
                    style=ft.ButtonStyle(
                        bgcolor=ft.Colors.AMBER_600,
                        shape=ft.RoundedRectangleBorder(radius=5),
                        padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                    ),
                    on_click=lambda _, vid=v["id"]: self._checkout_visitor(vid),
                )

            rows.append(
                ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Column([
                                ft.Text(v["visitor_name"], size=10.5, weight=ft.FontWeight.BOLD),
                                ft.Text(f"Ph: {v['visitor_phone']}", size=9, color=colors["text_muted"]),
                            ], spacing=1, expand=2),
                            ft.Text(v["purpose"], size=9.5, no_wrap=True, overflow=ft.TextOverflow.ELLIPSIS, expand=2),
                            ft.Text(f"Ward: {v['student_code']}", size=9.5, color=colors["text_muted"], expand=2),
                            ft.Text(f"Veh: {v['vehicle_number'] or '—'}", size=9, color=colors["text_muted"], expand=1),
                            ft.Text(v["entry_time"], size=9, color=colors["text_muted"], expand=2),
                            ft.Container(content=badge, expand=1, alignment=ft.Alignment.CENTER),
                            ft.Container(content=action_ctrl, expand=1, alignment=ft.Alignment.CENTER_RIGHT),
                        ],
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    padding=ft.Padding.symmetric(horizontal=6, vertical=5),
                    border=ft.Border(bottom=ft.BorderSide(1, colors["border"])),
                )
            )

        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Row([
                                ft.Icon(ft.Icons.BADGE_ROUNDED, size=14, color=ft.Colors.INDIGO_600),
                                ft.Text("Campus Visitor, Delivery & Vendor Register", size=11.5, weight=ft.FontWeight.BOLD),
                            ], spacing=6),
                            ft.Row([
                                ft.OutlinedButton(
                                    content=ft.Row([
                                        ft.Icon(ft.Icons.DELIVERY_DINING_ROUNDED, size=11, color=ft.Colors.AMBER_600),
                                        ft.Text("+ Courier Delivery", size=9.5, weight=ft.FontWeight.BOLD, color=ft.Colors.AMBER_600),
                                    ], spacing=3),
                                    style=ft.ButtonStyle(
                                        shape=ft.RoundedRectangleBorder(radius=6),
                                        padding=ft.Padding.symmetric(horizontal=8, vertical=3),
                                    ),
                                    on_click=lambda _: self._open_quick_delivery_dialog(),
                                ),
                                ft.FilledButton(
                                    content=ft.Row([
                                        ft.Icon(ft.Icons.PERSON_ADD_ROUNDED, size=11, color=ft.Colors.WHITE),
                                        ft.Text("+ Visitor Pass", size=9.5, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                                    ], spacing=3),
                                    style=ft.ButtonStyle(
                                        bgcolor=ft.Colors.INDIGO_600,
                                        shape=ft.RoundedRectangleBorder(radius=6),
                                        padding=ft.Padding.symmetric(horizontal=8, vertical=3),
                                    ),
                                    on_click=lambda _: self._open_add_visitor_dialog(),
                                ),
                            ], spacing=6),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                    filter_row,
                    ft.Column(controls=rows, spacing=0, scroll=ft.ScrollMode.AUTO, height=260) if rows else ft.Text("No visitor or courier logs match criteria.", size=10, color=colors["text_muted"]),
                ],
                spacing=8,
            ),
            padding=12,
            border_radius=10,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, colors["border"]),
        )

    def _set_visitor_filter(self, mode: str):
        self.visitor_filter = mode
        colors = get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)
        self.tab_content_area.content = self._build_visitors_tab(colors)
        self._safe_update(self.tab_content_area)

    def _checkout_visitor(self, vid: int):
        ok, msg = mark_visitor_exit(vid, actor=self.user)
        if ok:
            self._show_toast("✅ Visitor marked exited from campus.")
            self.load_data()
        else:
            self._show_toast(f"❌ {msg}", is_error=True)

    def _open_add_visitor_dialog(self):
        name_in = ft.TextField(label="Visitor Full Name", text_size=11, dense=True, border_radius=6)
        phone_in = ft.TextField(label="Phone Number", text_size=11, dense=True, border_radius=6)
        purpose_in = ft.TextField(label="Purpose (Meeting Ward, Inspection, Vendor)", text_size=11, dense=True, border_radius=6)
        student_in = ft.TextField(label="Student ID (if visiting ward, e.g. STU005)", text_size=11, dense=True, border_radius=6)
        vehicle_in = ft.TextField(label="Vehicle Number (Optional)", text_size=11, dense=True, border_radius=6)
        proof_in = ft.Dropdown(
            label="ID Proof Type",
            value="Aadhaar / ID",
            options=[
                ft.dropdown.Option("Aadhaar / ID"),
                ft.dropdown.Option("Driving License"),
                ft.dropdown.Option("Company / Courier ID"),
                ft.dropdown.Option("Voter ID / Other"),
            ],
            dense=True,
            border_radius=6,
            text_size=11,
        )

        dlg = ft.AlertDialog(
            title=ft.Row([
                ft.Icon(ft.Icons.BADGE_ROUNDED, color=ft.Colors.INDIGO_600, size=16),
                ft.Text("Register Campus Visitor Pass", size=13, weight=ft.FontWeight.BOLD),
            ], spacing=6),
            content=ft.Container(
                content=ft.Column([
                    name_in,
                    phone_in,
                    purpose_in,
                    student_in,
                    vehicle_in,
                    proof_in,
                ], spacing=6, scroll=ft.ScrollMode.AUTO),
                width=360,
                height=260,
            ),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dlg(dlg)),
                ft.FilledButton(
                    "Issue Pass",
                    style=ft.ButtonStyle(bgcolor=ft.Colors.INDIGO_600),
                    on_click=lambda _: self._submit_visitor(
                        dlg, name_in.value, phone_in.value, purpose_in.value, student_in.value, vehicle_in.value, proof_in.value
                    ),
                ),
            ],
            scrollable=True,
        )
        if hasattr(self.app_page, "show_dialog"):
            self.app_page.show_dialog(dlg)
        else:
            self.app_page.overlay.append(dlg)
            dlg.open = True
            self.app_page.update()

    def _open_quick_delivery_dialog(self):
        service_dropdown = ft.Dropdown(
            label="Delivery Service",
            value="Zomato",
            options=[
                ft.dropdown.Option("Zomato"),
                ft.dropdown.Option("Swiggy"),
                ft.dropdown.Option("Amazon"),
                ft.dropdown.Option("Flipkart"),
                ft.dropdown.Option("Blinkit"),
                ft.dropdown.Option("Zepto"),
                ft.dropdown.Option("Porter"),
                ft.dropdown.Option("Other Courier"),
            ],
            dense=True,
            border_radius=6,
            text_size=11,
        )
        agent_name = ft.TextField(label="Delivery Agent / Rider Name", text_size=11, dense=True, border_radius=6)
        agent_phone = ft.TextField(label="Agent Phone Number", text_size=11, dense=True, border_radius=6)
        student_id_field = ft.TextField(label="Student Code (e.g. STU005)", text_size=11, dense=True, border_radius=6)
        details_field = ft.TextField(label="Parcel / Food Package Details", text_size=11, dense=True, border_radius=6, hint_text="e.g. Food packet, Document, Box")

        dlg = ft.AlertDialog(
            title=ft.Row([
                ft.Icon(ft.Icons.DELIVERY_DINING_ROUNDED, color=ft.Colors.AMBER_600, size=16),
                ft.Text("Log Quick Courier / Food Delivery", size=13, weight=ft.FontWeight.BOLD),
            ], spacing=6),
            content=ft.Container(
                content=ft.Column([
                    service_dropdown,
                    agent_name,
                    agent_phone,
                    student_id_field,
                    details_field,
                ], spacing=8, scroll=ft.ScrollMode.AUTO),
                width=360,
                height=250,
            ),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dlg(dlg)),
                ft.FilledButton(
                    "Save Delivery Record",
                    style=ft.ButtonStyle(bgcolor=ft.Colors.AMBER_600),
                    on_click=lambda _: self._submit_quick_delivery(
                        dlg, service_dropdown.value, agent_name.value, agent_phone.value, student_id_field.value, details_field.value
                    ),
                ),
            ],
            scrollable=True,
        )
        if hasattr(self.app_page, "show_dialog"):
            self.app_page.show_dialog(dlg)
        else:
            self.app_page.overlay.append(dlg)
            dlg.open = True
            self.app_page.update()

    def _submit_quick_delivery(self, dlg, service, name, phone, student_code, details):
        ok, msg = record_quick_delivery(
            service_name=service or "Courier",
            delivery_person_name=name or "Rider",
            phone=phone or "",
            student_code=student_code or "",
            parcel_details=details or "",
            actor=self.user,
        )
        if ok:
            dlg.open = False
            self._show_toast("✅ Courier delivery logged at security desk.")
            self.load_data()
        else:
            self._show_toast(f"❌ {msg}", is_error=True)

    def _close_dlg(self, dlg):
        dlg.open = False
        if hasattr(self.app_page, "close_dialog"):
            try:
                self.app_page.close_dialog()
            except Exception:
                pass
        self.app_page.update()

    def _submit_visitor(self, dlg, name, phone, purpose, student_code, vehicle, proof):
        ok, msg = record_visitor_entry(
            name, phone, purpose, student_code=student_code, vehicle_number=vehicle, id_proof_type=proof, actor=self.user
        )
        if ok:
            dlg.open = False
            self._show_toast("✅ Visitor pass created successfully.")
            self.load_data()
        else:
            self._show_toast(f"❌ {msg}", is_error=True)

    # ── TAB 3: SECURITY INCIDENTS & LATE CURFEW LOG ────────────────────────
    def _build_incidents_tab(self, colors: dict) -> ft.Control:
        inc_rows = []
        for inc in self.incidents:
            sev = inc.get("severity", "Medium")
            sev_color = ft.Colors.RED_600 if sev == "High" else (ft.Colors.AMBER_600 if sev == "Medium" else ft.Colors.BLUE_600)
            status_text = inc.get("status", "Logged")

            sev_badge = ft.Container(
                content=ft.Text(sev.upper(), size=8, weight=ft.FontWeight.BOLD, color=sev_color),
                padding=ft.Padding.symmetric(horizontal=5, vertical=1),
                border_radius=4,
                bgcolor=ft.Colors.with_opacity(0.12, sev_color),
            )

            status_badge = ft.Container(
                content=ft.Text(status_text, size=8.5, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_600 if status_text == "Resolved" else ft.Colors.AMBER_600),
                padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                border_radius=5,
                bgcolor=ft.Colors.with_opacity(0.12, ft.Colors.GREEN_600 if status_text == "Resolved" else ft.Colors.AMBER_600),
            )

            inc_rows.append(
                ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Container(content=sev_badge, width=65),
                            ft.Column([
                                ft.Text(f"{inc.get('title', 'Security Notice')} · {inc.get('incident_type', 'General')}", size=10.5, weight=ft.FontWeight.BOLD),
                                ft.Text(inc.get("description", "No details"), size=9.5, color=colors["text_muted"], no_wrap=True, overflow=ft.TextOverflow.ELLIPSIS),
                            ], spacing=1, expand=4),
                            ft.Text(f"Ward: {inc.get('student_code') or '—'}", size=9.5, color=colors["text_muted"], expand=2),
                            ft.Text(f"By: {inc.get('guard_name', 'Security')}", size=9, color=colors["text_muted"], expand=2),
                            ft.Text(inc.get("created_at", "—"), size=9, color=colors["text_muted"], expand=2),
                            ft.Container(content=status_badge, width=80, alignment=ft.Alignment.CENTER_RIGHT),
                        ],
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    padding=ft.Padding.symmetric(horizontal=8, vertical=6),
                    border=ft.Border(bottom=ft.BorderSide(1, colors["border"])),
                )
            )

        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Row([
                                ft.Icon(ft.Icons.REPORT_PROBLEM_ROUNDED, size=14, color=ft.Colors.RED_600),
                                ft.Text("Security Incidents, Late Entries & Gate Violations", size=11.5, weight=ft.FontWeight.BOLD),
                            ], spacing=6),
                            ft.FilledButton(
                                content=ft.Row([
                                    ft.Icon(ft.Icons.ADD_ALERT_ROUNDED, size=11, color=ft.Colors.WHITE),
                                    ft.Text("+ Log Incident / Late Curfew", size=9.5, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                                ], spacing=3),
                                style=ft.ButtonStyle(
                                    bgcolor=ft.Colors.RED_600,
                                    shape=ft.RoundedRectangleBorder(radius=6),
                                    padding=ft.Padding.symmetric(horizontal=8, vertical=3),
                                ),
                                on_click=lambda _: self._open_add_incident_dialog(),
                            ),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                    ft.Column(controls=inc_rows, spacing=0, scroll=ft.ScrollMode.AUTO, height=260) if inc_rows else ft.Text("No security incidents or curfew violations recorded.", size=10, color=colors["text_muted"]),
                ],
                spacing=8,
            ),
            padding=12,
            border_radius=10,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, colors["border"]),
        )

    def _open_add_incident_dialog(self):
        type_dropdown = ft.Dropdown(
            label="Incident Type",
            value="Late Night Curfew Entry",
            options=[
                ft.dropdown.Option("Late Night Curfew Entry"),
                ft.dropdown.Option("Unpermitted Visitor Entry"),
                ft.dropdown.Option("Gatepass Protocol Breach"),
                ft.dropdown.Option("Noise / Wing Indiscipline"),
                ft.dropdown.Option("Property Damage / Vandalism"),
                ft.dropdown.Option("Medical / Emergency SOS"),
                ft.dropdown.Option("Other Security Concern"),
            ],
            dense=True,
            border_radius=6,
            text_size=11,
        )
        sev_dropdown = ft.Dropdown(
            label="Severity",
            value="Medium",
            options=[
                ft.dropdown.Option("Low"),
                ft.dropdown.Option("Medium"),
                ft.dropdown.Option("High"),
            ],
            dense=True,
            border_radius=6,
            text_size=11,
        )
        student_code_in = ft.TextField(label="Student ID (if applicable, e.g. STU005)", text_size=11, dense=True, border_radius=6)
        title_in = ft.TextField(label="Incident Summary / Title", text_size=11, dense=True, border_radius=6)
        desc_in = ft.TextField(label="Incident Detailed Remarks", text_size=11, dense=True, border_radius=6, multiline=True, min_lines=2, max_lines=3)

        dlg = ft.AlertDialog(
            title=ft.Row([
                ft.Icon(ft.Icons.REPORT_PROBLEM_ROUNDED, color=ft.Colors.RED_600, size=16),
                ft.Text("Log Security Incident / Curfew Violation", size=13, weight=ft.FontWeight.BOLD),
            ], spacing=6),
            content=ft.Container(
                content=ft.Column([
                    type_dropdown,
                    sev_dropdown,
                    student_code_in,
                    title_in,
                    desc_in,
                ], spacing=8, scroll=ft.ScrollMode.AUTO),
                width=370,
                height=280,
            ),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dlg(dlg)),
                ft.FilledButton(
                    "Submit Report",
                    style=ft.ButtonStyle(bgcolor=ft.Colors.RED_600),
                    on_click=lambda _: self._submit_incident(
                        dlg, type_dropdown.value, title_in.value, desc_in.value, student_code_in.value, sev_dropdown.value
                    ),
                ),
            ],
            scrollable=True,
        )
        if hasattr(self.app_page, "show_dialog"):
            self.app_page.show_dialog(dlg)
        else:
            self.app_page.overlay.append(dlg)
            dlg.open = True
            self.app_page.update()

    def _submit_incident(self, dlg, incident_type, title, desc, student_code, severity):
        if not title:
            self._show_toast("Please provide an incident title.", is_error=True)
            return
        ok, msg = record_security_incident(
            incident_type=incident_type or "General",
            title=title,
            description=desc or "",
            student_code=student_code or None,
            severity=severity or "Medium",
            actor=self.user,
        )
        if ok:
            dlg.open = False
            self._show_toast("✅ Incident report recorded and alerted to warden.")
            self.load_data()
        else:
            self._show_toast(f"❌ {msg}", is_error=True)

    # ── TAB 4: SOS, HANDOVER NOTES & WARDEN INTERCOM ──────────────────────
    def _build_sos_tab(self, colors: dict) -> ft.Control:
        def _contact_card(role, name, phone, subtitle, icon, color):
            return ft.Container(
                content=ft.Row(
                    controls=[
                        ft.Container(
                            content=ft.Icon(icon, size=15, color=color),
                            width=30,
                            height=30,
                            border_radius=7,
                            bgcolor=ft.Colors.with_opacity(0.12, color),
                            alignment=ft.Alignment.CENTER,
                        ),
                        ft.Column(
                            controls=[
                                ft.Text(role.upper(), size=8, weight=ft.FontWeight.BOLD, color=color),
                                ft.Text(name, size=11, weight=ft.FontWeight.BOLD),
                                ft.Text(f"Call: {phone} · {subtitle}", size=9.5, color=colors["text_muted"]),
                            ],
                            spacing=1,
                            expand=True,
                        ),
                    ],
                    spacing=8,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                padding=10,
                border_radius=8,
                bgcolor=colors["surface_alt"],
                border=ft.Border.all(1, colors["border"]),
                expand=True,
            )

        row1 = ft.Row(
            controls=[
                _contact_card("Chief Hostel Warden", "Karan Das (Warden)", "7668030097", "Intercom Ext: #101", ft.Icons.ADMIN_PANEL_SETTINGS_ROUNDED, ft.Colors.INDIGO_600),
                _contact_card("Hostel Owner / Admin", "Rajesh Sharma (Owner)", "9876543210", "Intercom Ext: #100", ft.Icons.PERSON_PIN_ROUNDED, ft.Colors.GREEN_600),
            ],
            spacing=8,
        )

        row2 = ft.Row(
            controls=[
                _contact_card("Police Emergency Control", "City Police Station Checkpost", "112", "Emergency SOS Patrol", ft.Icons.LOCAL_POLICE_ROUNDED, ft.Colors.BLUE_700),
                _contact_card("Hostel Medical Center", "City Caretaker & First-Aid", "108 / 9876543288", "24x7 Ambulance On-Call", ft.Icons.LOCAL_HOSPITAL_ROUNDED, ft.Colors.RED_500),
            ],
            spacing=8,
        )

        # Shift Handover Briefing Notes Feed
        note_rows = []
        for n in self.shift_notes:
            shift_color = ft.Colors.AMBER_600 if n.get("shift") == "Night" else ft.Colors.BLUE_600
            note_rows.append(
                ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Container(
                                content=ft.Text(n.get("shift", "Day").upper(), size=8, weight=ft.FontWeight.BOLD, color=shift_color),
                                padding=ft.Padding.symmetric(horizontal=5, vertical=2),
                                border_radius=4,
                                bgcolor=ft.Colors.with_opacity(0.12, shift_color),
                            ),
                            ft.Column([
                                ft.Text(n.get("note", ""), size=10, weight=ft.FontWeight.W_500),
                                ft.Text(f"By {n.get('guard_name', 'Security')} · {n.get('created_at', '—')}", size=8.5, color=colors["text_muted"]),
                            ], spacing=1, expand=True),
                        ],
                        spacing=8,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    padding=ft.Padding.symmetric(horizontal=6, vertical=5),
                    border=ft.Border(bottom=ft.BorderSide(1, colors["border"])),
                )
            )

        note_input = ft.TextField(
            hint_text="Type handover briefing for incoming shift guard...",
            text_size=10,
            dense=True,
            border_radius=6,
            expand=True,
        )
        shift_dropdown = ft.Dropdown(
            value="Night" if self.stats.get("is_curfew") else "Evening",
            options=[ft.dropdown.Option("Morning"), ft.dropdown.Option("Evening"), ft.dropdown.Option("Night")],
            dense=True,
            border_radius=6,
            text_size=10,
            width=100,
        )

        handover_box = ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row([
                        ft.Icon(ft.Icons.FORUM_ROUNDED, size=14, color=ft.Colors.INDIGO_600),
                        ft.Text("Security Guard Shift Handover & Briefing Feed", size=11, weight=ft.FontWeight.BOLD),
                    ], spacing=5),
                    ft.Row([
                        shift_dropdown,
                        note_input,
                        ft.FilledButton(
                            content=ft.Row([
                                ft.Icon(ft.Icons.SEND_ROUNDED, size=11, color=ft.Colors.WHITE),
                                ft.Text("Post Note", size=9.5, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                            ], spacing=3),
                            style=ft.ButtonStyle(
                                bgcolor=ft.Colors.INDIGO_600,
                                shape=ft.RoundedRectangleBorder(radius=6),
                                padding=ft.Padding.symmetric(horizontal=8, vertical=3),
                            ),
                            on_click=lambda _: self._save_shift_note(note_input.value, shift_dropdown.value),
                        ),
                    ], spacing=6),
                    ft.Column(controls=note_rows, spacing=0, scroll=ft.ScrollMode.AUTO, height=140) if note_rows else ft.Text("No shift notes posted today.", size=9.5, color=colors["text_muted"]),
                ],
                spacing=8,
            ),
            padding=10,
            border_radius=8,
            bgcolor=colors["surface_alt"],
            border=ft.Border.all(1, colors["border"]),
        )

        protocols_box = ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row([
                        ft.Icon(ft.Icons.RULE_ROUNDED, size=14, color=ft.Colors.INDIGO_600),
                        ft.Text("Security Checkpost Operating Standard & Night Protocol", size=11, weight=ft.FontWeight.BOLD),
                    ], spacing=5),
                    ft.Text("1. Night Curfew begins at 9:00 PM. Gate 1 main barriers close strictly at 21:00 hrs.", size=9.5, color=colors["text_muted"]),
                    ft.Text("2. Any student returning past 9:00 PM requires late entry sign-off and warden notification.", size=9.5, color=colors["text_muted"]),
                    ft.Text("3. All delivery couriers must hand over parcels at security desk; no unauthorized entry to student wings.", size=9.5, color=colors["text_muted"]),
                    ft.Text("4. Every gate entry or outpass exit logs automatic real-time SMS / parent telemetry.", size=9.5, color=colors["text_muted"]),
                ],
                spacing=5,
            ),
            padding=10,
            border_radius=8,
            bgcolor=colors["surface_alt"],
            border=ft.Border.all(1, colors["border"]),
        )

        return ft.Container(
            content=ft.Column(controls=[row1, row2, handover_box, protocols_box], spacing=10),
            padding=12,
            border_radius=10,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, colors["border"]),
        )

    def _save_shift_note(self, note: str, shift: str):
        if not note or not note.strip():
            self._show_toast("Please enter a note before posting.", is_error=True)
            return
        ok, msg = save_guard_shift_note(note=note.strip(), shift=shift or "Day", actor=self.user)
        if ok:
            self._show_toast("✅ Handover note posted.")
            self.load_data()
        else:
            self._show_toast(f"❌ {msg}", is_error=True)

    def _verify_qr_pass(self):
        token = (self.qr_token_input.value or "").strip() if hasattr(self, "qr_token_input") else ""
        res = verify_qr_gate_pass(self.user, token)
        if res.get("valid"):
            self._show_toast(f"✅ {res.get('message', '')} (Room {res.get('room_number', '—')})")
            self.qr_token_input.value = ""
            self.load_data()
        else:
            self._show_toast(f"❌ {res.get('message', 'Invalid QR Gate Pass.')}", is_error=True)

    def _mark_late_entry(self):
        code = self.student_dd.value if hasattr(self, "student_dd") else None
        if not code:
            self._show_toast("Select a student first to mark late entry.", is_error=True)
            return
        reason = (self.remarks_input.value or "").strip() or "Late Curfew Entry"
        ok, msg = record_student_late_entry(self.user, code, reason)
        self._show_toast(msg, is_error=not ok)
        if ok:
            self.load_data()

    def _build_vehicles_tab(self, colors: dict) -> ft.Control:
        vehicles = get_vehicle_entries(self.user)
        rows = []
        for v in vehicles:
            is_in = (v.get("exit_time") == "Inside Campus")
            action_ctrl = (
                ft.FilledButton(
                    "Mark Exit",
                    style=ft.ButtonStyle(bgcolor=ft.Colors.AMBER_700, color=ft.Colors.WHITE, shape=ft.RoundedRectangleBorder(radius=6)),
                    on_click=lambda _, vid=v["id"]: self._checkout_vehicle(vid),
                )
                if is_in
                else ft.Text(f"Left {v.get('exit_time', '')}", size=9.5, color=ft.Colors.GREEN_600)
            )
            rows.append([
                ft.Text(f"{v.get('vehicle_number', '')}", size=10, weight=ft.FontWeight.BOLD),
                ft.Text(f"{v.get('vehicle_type', '')}", size=10),
                ft.Text(f"{v.get('driver_name', '')} ({v.get('driver_phone', '')})", size=9.5),
                ft.Text(f"{v.get('purpose', '')} • {v.get('student_or_visitor', '')}", size=9.5),
                ft.Text(f"{v.get('gate_number', 'Gate 1')} @ {v.get('entry_time', '')}", size=9.5, color=colors["text_muted"]),
                action_ctrl,
            ])

        table = build_responsive_table(
            columns=[
                {"title": "VEHICLE #", "weight": 15},
                {"title": "TYPE", "weight": 11},
                {"title": "DRIVER", "weight": 20},
                {"title": "PURPOSE", "weight": 20},
                {"title": "ENTRY GATE", "weight": 18},
                {"title": "STATUS / EXIT", "weight": 16, "alignment": ft.Alignment.CENTER},
            ],
            rows=rows,
            colors=colors,
            empty_message="No vehicle entries logged yet.",
            empty_icon=ft.Icons.DIRECTIONS_CAR_ROUNDED,
        )

        return ft.Container(
            content=ft.Column([
                ft.Row([
                    ft.Text("Campus Gate Vehicle Entry & Exit Register", size=12, weight=ft.FontWeight.BOLD, color=colors["text"]),
                    ft.FilledButton(
                        content=ft.Row([ft.Icon(ft.Icons.ADD_ROAD_ROUNDED, size=14, color=ft.Colors.WHITE), ft.Text("Log Vehicle Entry", size=10.5, color=ft.Colors.WHITE)], spacing=4),
                        style=ft.ButtonStyle(bgcolor=ft.Colors.INDIGO_600, shape=ft.RoundedRectangleBorder(radius=6)),
                        on_click=lambda _: self._open_vehicle_entry_dialog(),
                    ),
                ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                table,
            ], spacing=10),
            padding=12,
            border_radius=10,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, colors["border"]),
        )

    def _checkout_vehicle(self, entry_id: int):
        ok, msg = record_vehicle_exit(self.user, entry_id)
        self._show_toast(msg, is_error=not ok)
        if ok:
            self.load_data()

    def _open_vehicle_entry_dialog(self):
        vnum = ft.TextField(label="Vehicle Number (e.g. DL01AB1234)", dense=True)
        vtype = ft.Dropdown(label="Vehicle Type", value="Car", options=[ft.dropdown.Option("Car"), ft.dropdown.Option("Two-Wheeler"), ft.dropdown.Option("Delivery Van"), ft.dropdown.Option("Ambulance / Service")], dense=True)
        dname = ft.TextField(label="Driver Name", dense=True)
        dphone = ft.TextField(label="Driver Phone (10 digits)", dense=True)
        purpose = ft.TextField(label="Purpose of Visit / Delivery", dense=True)

        def _submit(_):
            ok, msg = record_vehicle_entry(self.user, (vnum.value or "").strip(), vtype.value or "Car", (dname.value or "").strip(), (dphone.value or "").strip(), (purpose.value or "").strip())
            self._close_dlg(dlg)
            self._show_toast(msg, is_error=not ok)
            if ok:
                self.load_data()

        dlg = ft.AlertDialog(
            title=ft.Text("Log Campus Vehicle Entry", weight=ft.FontWeight.BOLD),
            content=ft.Container(ft.Column([vnum, vtype, dname, dphone, purpose], spacing=8, tight=True), width=380),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dlg(dlg)),
                ft.FilledButton("Record Entry", on_click=_submit, bgcolor=ft.Colors.INDIGO_600, color=ft.Colors.WHITE),
            ],
        )
        if hasattr(self.app_page, "show_dialog"):
            self.app_page.show_dialog(dlg)
        else:
            self.app_page.overlay.append(dlg)
            dlg.open = True
            self._safe_update()
