"""Parent Safety Portal & Student Welfare Dashboard.
Provides parents with real-time child campus whereabouts, gatepass logs,
attendance telemetry, fee statements, and warden emergency contacts.
"""

from datetime import datetime
import flet as ft

from flet_views.theme import get_colors
from services.parent_service import (
    get_parent_child_overview,
    get_child_attendance_records,
    get_child_leaves,
    get_child_fee_statements,
    submit_parent_leave_consent,
    submit_parent_welfare_concern,
    get_parent_welfare_concerns,
    send_parent_warden_message,
    get_parent_warden_messages,
    schedule_parent_meeting,
    get_parent_meetings,
)
from services.mess_service import get_mess_menu_by_day
from services.notification_service import (
    get_user_notifications,
    mark_all_as_read,
    mark_notification_as_read,
)


class ParentDashboardSubView(ft.Column):
    """Modern compact SaaS Parent Welfare Portal."""

    def __init__(self, page: ft.Page, user: dict, on_navigate=None, toggle_theme_fn=None):
        super().__init__()
        self.app_page = page
        self.user = user
        self.on_navigate = on_navigate
        self.toggle_theme_fn = toggle_theme_fn
        self.expand = True
        self.spacing = 12
        self.scroll = ft.ScrollMode.AUTO

        # State
        self.selected_tab_idx = 0
        self.overview = {}
        self.attendance_logs = []
        self.leaves = []
        self.fee_data = {}
        self.today_menu = {}

        # Containers
        self.header_area = ft.Container()
        self.kpi_container = ft.Row(wrap=True, spacing=10)
        self.tab_header_row = ft.Row(spacing=6)
        self.tab_content_area = ft.Container()

        self.controls = [
            self.header_area,
            self.kpi_container,
            ft.Container(content=self.tab_header_row, padding=ft.Padding.symmetric(vertical=4)),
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
            self.overview = get_parent_child_overview(self.user) or {}
            self.attendance_logs = get_child_attendance_records(self.user, limit=15)
            self.leaves = get_child_leaves(self.user)
            self.fee_data = get_child_fee_statements(self.user)

            today_name = datetime.now().strftime("%A")
            self.today_menu = get_mess_menu_by_day(today_name, actor=self.user)

            self._build_header_card(colors)
            self._build_kpi_cards(colors)
            self._update_tab_buttons()
            self._render_current_tab_content()
            self._safe_update()
        except Exception as e:
            self.tab_content_area.content = ft.Text(f"Error loading parent portal: {e}", color=ft.Colors.RED_400)
            self._safe_update()

    def _build_header_card(self, colors: dict):
        o = self.overview
        stu_name = o.get("name", "Student")
        stu_code = o.get("student_id", "—")
        room_no = o.get("room_number", "—")
        bed_no = o.get("bed_number", "—")
        course = o.get("course", "—")
        branch = o.get("branch", "—")
        year = o.get("year", 1)

        self.header_area.content = ft.Container(
            content=ft.Row(
                controls=[
                    ft.Row(
                        controls=[
                            ft.CircleAvatar(
                                content=ft.Text(stu_name[0].upper() if stu_name else "S", size=13, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                                bgcolor=ft.Colors.INDIGO_600,
                                radius=16,
                            ),
                            ft.Column(
                                controls=[
                                    ft.Row(
                                        controls=[
                                            ft.Text(f"{stu_name} ({stu_code})", size=12.5, weight=ft.FontWeight.BOLD, no_wrap=True),
                                            ft.Container(
                                                content=ft.Text("WARD / CHILD", size=8, weight=ft.FontWeight.BOLD, color=ft.Colors.INDIGO_600),
                                                padding=ft.Padding.symmetric(horizontal=5, vertical=1),
                                                border_radius=5,
                                                bgcolor=ft.Colors.with_opacity(0.12, ft.Colors.INDIGO_600),
                                            ),
                                        ],
                                        spacing=6,
                                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                    ),
                                    ft.Text(
                                        f"Course: {course} ({branch}) · Year {year} · Room {room_no} (Bed #{bed_no})",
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
                            ft.Container(
                                content=ft.Row(
                                    controls=[
                                        ft.Icon(ft.Icons.SHIELD_ROUNDED, size=11, color=ft.Colors.GREEN_600),
                                        ft.Text("CAMPUS SAFETY VERIFIED", size=8.5, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_600),
                                    ],
                                    spacing=4,
                                    tight=True,
                                ),
                                padding=ft.Padding.symmetric(horizontal=6, vertical=3),
                                border_radius=6,
                                bgcolor=ft.Colors.with_opacity(0.12, ft.Colors.GREEN_600),
                            ),
                            ft.OutlinedButton(
                                content=ft.Row(
                                    controls=[
                                        ft.Icon(ft.Icons.REFRESH_ROUNDED, size=11),
                                        ft.Text("Refresh", size=9.5, weight=ft.FontWeight.BOLD),
                                    ],
                                    spacing=3,
                                ),
                                style=ft.ButtonStyle(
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
        o = self.overview
        safety_status = o.get("current_status", "In Campus")
        if "Inside" in safety_status:
            safety_status = "In Campus"
        elif "Out" in safety_status or "Exit" in safety_status:
            safety_status = "Outside Campus"

        status_color_name = o.get("status_color", "green")
        status_color = ft.Colors.GREEN_600 if status_color_name == "green" else (ft.Colors.AMBER_600 if status_color_name == "amber" else ft.Colors.BLUE_600)

        att_rate = o.get("attendance_rate", 100.0)
        pending_fee = o.get("pending_fees", 0.0)
        warden = o.get("warden", {})

        status_detail = o.get("status_details", "Campus perimeter secured")
        if len(status_detail) > 28:
            status_detail = status_detail[:26] + ".."

        self.kpi_container.controls = [
            self._create_kpi_card(
                "Safety Whereabouts",
                safety_status,
                status_detail,
                ft.Icons.LOCATION_ON_ROUNDED,
                status_color,
                colors,
            ),
            self._create_kpi_card(
                "Monthly Attendance",
                f"{att_rate:.0f}% Verified",
                f"{o.get('present_days', 0)} Check-ins",
                ft.Icons.CHECKLIST_ROUNDED,
                ft.Colors.GREEN_600,
                colors,
            ),
            self._create_kpi_card(
                "Fee Dues Status",
                f"₹{pending_fee:,.0f} Due" if pending_fee > 0 else "All Cleared",
                "Official Receipts Ready",
                ft.Icons.PAYMENTS_ROUNDED,
                ft.Colors.RED_500 if pending_fee > 0 else ft.Colors.GREEN_600,
                colors,
            ),
            self._create_kpi_card(
                "Hostel Warden Desk",
                warden.get("name", "Karan Das"),
                f"Call: {warden.get('phone', '—')}",
                ft.Icons.SUPPORT_AGENT_ROUNDED,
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

    def _update_tab_buttons(self):
        colors = get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)
        tabs = [
            ("🛡️ Gatepass & Logs", 0),
            ("📅 Attendance & Mess", 1),
            ("💳 Fee Receipts", 2),
            ("🔔 Safety Alerts", 3),
            ("📞 Warden Helpline", 4),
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
            self.tab_content_area.content = self._build_movement_tab(colors)
        elif self.selected_tab_idx == 1:
            self.tab_content_area.content = self._build_attendance_mess_tab(colors)
        elif self.selected_tab_idx == 2:
            self.tab_content_area.content = self._build_fees_tab(colors)
        elif self.selected_tab_idx == 3:
            self.tab_content_area.content = self._build_alerts_tab(colors)
        else:
            self.tab_content_area.content = self._build_helpline_tab(colors)

    # ── TAB 0: MOVEMENT & GATEPASS LOGS ────────────────────────────────────
    def _build_movement_tab(self, colors: dict) -> ft.Control:
        # Leaves section
        leave_rows = []
        for lv in self.leaves:
            status_color = ft.Colors.GREEN_600 if lv["status"] == "Returned" else (ft.Colors.AMBER_600 if lv["status"] == "On Leave" else ft.Colors.BLUE_600)
            status_badge = ft.Container(
                content=ft.Text(lv["status"], size=9, weight=ft.FontWeight.BOLD, color=status_color),
                padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                border_radius=6,
                bgcolor=ft.Colors.with_opacity(0.12, status_color),
            )

            leave_rows.append(
                ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Text(f"{lv['leave_type']} ({lv['days']}d)", size=11, weight=ft.FontWeight.BOLD, expand=2),
                            ft.Text(f"{lv['start_date']} → {lv['end_date']}", size=10.5, color=colors["text_muted"], expand=2),
                            ft.Text(lv["reason"], size=10.5, no_wrap=True, overflow=ft.TextOverflow.ELLIPSIS, expand=3),
                            ft.Text(lv["destination"], size=10, color=colors["text_muted"], no_wrap=True, overflow=ft.TextOverflow.ELLIPSIS, expand=2),
                            ft.Container(content=status_badge, expand=1, alignment=ft.Alignment.CENTER_RIGHT),
                        ],
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    padding=ft.Padding.symmetric(horizontal=6, vertical=6),
                    border=ft.Border(bottom=ft.BorderSide(1, colors["border"])),
                )
            )

        leaves_box = ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Row([
                                ft.Icon(ft.Icons.HOME_WORK_ROUNDED, size=15, color=ft.Colors.INDIGO_600),
                                ft.Text("Official Home Leaves & Out-of-Campus Records", size=12, weight=ft.FontWeight.BOLD),
                            ], spacing=6),
                            ft.FilledButton(
                                content=ft.Row([
                                    ft.Icon(ft.Icons.ADD_ROUNDED, size=12, color=ft.Colors.WHITE),
                                    ft.Text("Apply Home Leave Consent", size=10, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                                ], spacing=3, tight=True),
                                style=ft.ButtonStyle(
                                    bgcolor=ft.Colors.INDIGO_600,
                                    shape=ft.RoundedRectangleBorder(radius=6),
                                    padding=ft.Padding.symmetric(horizontal=8, vertical=3),
                                ),
                                on_click=lambda _: self._open_apply_leave_dialog(colors),
                            ),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                    ft.Column(controls=leave_rows, spacing=0) if leave_rows else ft.Text("No multi-day home leaves recorded.", size=10.5, color=colors["text_muted"]),
                ],
                spacing=8,
            ),
            padding=14,
            border_radius=10,
            bgcolor=colors["surface_alt"],
            border=ft.Border.all(1, colors["border"]),
        )

        # Gatepass movement logs
        gatepass_rows = []
        for att in self.attendance_logs:
            status_color = ft.Colors.GREEN_600 if att["status"] == "In Campus" else ft.Colors.BLUE_600
            badge = ft.Container(
                content=ft.Text(att["status"], size=9, weight=ft.FontWeight.BOLD, color=status_color),
                padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                border_radius=6,
                bgcolor=ft.Colors.with_opacity(0.12, status_color),
            )

            gatepass_rows.append(
                ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Text(att["date"], size=10.5, weight=ft.FontWeight.W_500, expand=2),
                            ft.Text(f"Out: {att['exit_time']}", size=10, color=ft.Colors.RED_500 if att['exit_time'] != "—" else colors["text_muted"], expand=2),
                            ft.Text(f"In: {att['entry_time']}", size=10, color=ft.Colors.GREEN_600 if att['entry_time'] != "—" else colors["text_muted"], expand=2),
                            ft.Text(att["remarks"], size=10, color=colors["text_muted"], no_wrap=True, overflow=ft.TextOverflow.ELLIPSIS, expand=3),
                            ft.Container(content=badge, expand=1, alignment=ft.Alignment.CENTER_RIGHT),
                        ],
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    padding=ft.Padding.symmetric(horizontal=6, vertical=5),
                    border=ft.Border(bottom=ft.BorderSide(1, colors["border"])),
                )
            )

        gatepass_box = ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Icon(ft.Icons.DOOR_SLIDING_ROUNDED, size=15, color=ft.Colors.GREEN_600),
                            ft.Text("Daily Biometric Gatepass Movements (Last 15 Logs)", size=12, weight=ft.FontWeight.BOLD),
                        ],
                        spacing=6,
                    ),
                    ft.Column(controls=gatepass_rows, spacing=0, scroll=ft.ScrollMode.AUTO, height=220) if gatepass_rows else ft.Text("No recent gatepass logs found.", size=10.5, color=colors["text_muted"]),
                ],
                spacing=8,
            ),
            padding=14,
            border_radius=10,
            bgcolor=colors["surface_alt"],
            border=ft.Border.all(1, colors["border"]),
        )

        return ft.Container(
            content=ft.Column(controls=[leaves_box, gatepass_box], spacing=12),
            padding=14,
            border_radius=12,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, colors["border"]),
        )

    # ── TAB 1: ATTENDANCE & TODAY'S MESS MENU ──────────────────────────────
    def _build_attendance_mess_tab(self, colors: dict) -> ft.Control:
        o = self.overview
        att_rate = o.get("attendance_rate", 100.0)
        present = o.get("present_days", 0)

        # Attendance Meter Box
        att_box = ft.Container(
            content=ft.Row(
                controls=[
                    ft.Column(
                        controls=[
                            ft.Text("Biometric Attendance Health", size=13, weight=ft.FontWeight.BOLD),
                            ft.Text(f"Verified {present} check-ins. Daily hostel presence verified by wardens.", size=10.5, color=colors["text_muted"]),
                            ft.ProgressBar(value=min(1.0, att_rate / 100.0), color=ft.Colors.GREEN_600, bgcolor=colors["surface"], height=6),
                        ],
                        spacing=6,
                        expand=True,
                    ),
                    ft.Container(
                        content=ft.Column(
                            controls=[
                                ft.Text(f"{att_rate:.1f}%", size=20, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_600),
                                ft.Text("Present Rate", size=9.5, color=colors["text_muted"]),
                            ],
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                            spacing=0,
                        ),
                        padding=12,
                        border_radius=8,
                        bgcolor=ft.Colors.with_opacity(0.1, ft.Colors.GREEN_600),
                    ),
                ],
                spacing=16,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            padding=14,
            border_radius=10,
            bgcolor=colors["surface_alt"],
            border=ft.Border.all(1, colors["border"]),
        )

        # Mess Menu Serving
        tm = self.today_menu or {}
        today_name = datetime.now().strftime("%A")

        def _meal_card(name, item, icon, color):
            return ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Row(
                            controls=[
                                ft.Icon(icon, size=14, color=color),
                                ft.Text(name, size=10.5, weight=ft.FontWeight.BOLD),
                            ],
                            spacing=6,
                        ),
                        ft.Text(item or "Nutritious balanced diet", size=10, color=colors["text_muted"], no_wrap=True, overflow=ft.TextOverflow.ELLIPSIS),
                    ],
                    spacing=4,
                ),
                padding=10,
                border_radius=8,
                bgcolor=colors["surface_alt"],
                border=ft.Border.all(1, colors["border"]),
                expand=True,
            )

        mess_cards = ft.Row(
            controls=[
                _meal_card("BREAKFAST", tm.get("breakfast", "Paratha / Milk"), ft.Icons.FREE_BREAKFAST_ROUNDED, ft.Colors.AMBER_500),
                _meal_card("LUNCH", tm.get("lunch", "Dal, Roti, Rice, Sabzi"), ft.Icons.LUNCH_DINING_ROUNDED, ft.Colors.GREEN_500),
                _meal_card("SNACKS", tm.get("snacks", "Tea & Cookies"), ft.Icons.COOKIE_ROUNDED, ft.Colors.ORANGE_500),
                _meal_card("DINNER", tm.get("dinner", "Paneer / Dal, Roti, Kheer"), ft.Icons.DINNER_DINING_ROUNDED, ft.Colors.INDIGO_400),
            ],
            spacing=8,
        )

        mess_box = ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Icon(ft.Icons.RESTAURANT_ROUNDED, size=15, color=ft.Colors.AMBER_600),
                            ft.Text(f"Today's Mess Serving ({today_name}) - Student Nutrition", size=12, weight=ft.FontWeight.BOLD),
                        ],
                        spacing=6,
                    ),
                    mess_cards,
                ],
                spacing=10,
            ),
            padding=14,
            border_radius=10,
            bgcolor=colors["surface_alt"],
            border=ft.Border.all(1, colors["border"]),
        )

        return ft.Container(
            content=ft.Column(controls=[att_box, mess_box], spacing=12),
            padding=14,
            border_radius=12,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, colors["border"]),
        )

    # ── TAB 2: FEES & DIGITAL RECEIPTS ─────────────────────────────────────
    def _build_fees_tab(self, colors: dict) -> ft.Control:
        o = self.overview
        total_assessed = o.get("total_fees", 0.0)
        total_paid = o.get("paid_fees", 0.0)
        pending = o.get("pending_fees", 0.0)
        receipts = self.fee_data.get("receipts", [])

        # Fee status alert
        summary_row = ft.Container(
            content=ft.Row(
                controls=[
                    ft.Column([
                        ft.Text("Total Assessed", size=9.5, color=colors["text_muted"]),
                        ft.Text(f"₹{total_assessed:,.0f}", size=13, weight=ft.FontWeight.BOLD),
                    ], spacing=1),
                    ft.Container(width=1, height=28, bgcolor=colors["border"]),
                    ft.Column([
                        ft.Text("Amount Cleared", size=9.5, color=colors["text_muted"]),
                        ft.Text(f"₹{total_paid:,.0f}", size=13, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_600),
                    ], spacing=1),
                    ft.Container(width=1, height=28, bgcolor=colors["border"]),
                    ft.Column([
                        ft.Text("Outstanding Balance", size=9.5, color=colors["text_muted"]),
                        ft.Text(f"₹{pending:,.0f}", size=13, weight=ft.FontWeight.BOLD, color=ft.Colors.RED_500 if pending > 0 else ft.Colors.GREEN_600),
                    ], spacing=1),
                ],
                alignment=ft.MainAxisAlignment.SPACE_EVENLY,
            ),
            padding=12,
            border_radius=10,
            bgcolor=colors["surface_alt"],
            border=ft.Border.all(1, colors["border"]),
        )

        # Receipt rows
        rcpt_controls = []
        for r in receipts:
            # r: (pid, rcpt_no, fee_id, stu_code, stu_name, amt, pmode, pdate, inv_total, inv_status, remaining_pending, rtype)
            pid, rcpt_no, fee_id, stu_code, stu_name, amt, pmode, pdate, inv_total, inv_status, remaining_pending, rtype = r

            rcpt_controls.append(
                ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Container(
                                content=ft.Row([
                                    ft.Icon(ft.Icons.RECEIPT_ROUNDED, size=11, color=ft.Colors.GREEN_600),
                                    ft.Text(f"#{rcpt_no}", size=10.5, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_600),
                                ], spacing=3, tight=True),
                                padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                                border_radius=6,
                                bgcolor=ft.Colors.with_opacity(0.12, ft.Colors.GREEN_600),
                                expand=2,
                            ),
                            ft.Text(f"INV-{fee_id:04d}", size=11, weight=ft.FontWeight.W_500, expand=2),
                            ft.Text(f"₹{amt:,.0f}", size=11, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_600, expand=2),
                            ft.Text(pmode or "UPI", size=10, color=colors["text_muted"], expand=2),
                            ft.Text(pdate or "—", size=10, color=colors["text_muted"], expand=2),
                            ft.OutlinedButton(
                                content=ft.Row([
                                    ft.Icon(ft.Icons.RECEIPT_LONG_ROUNDED, size=11, color=ft.Colors.INDIGO_600),
                                    ft.Text("View Slip", size=10, weight=ft.FontWeight.BOLD, color=ft.Colors.INDIGO_600),
                                ], spacing=3, tight=True),
                                style=ft.ButtonStyle(
                                    shape=ft.RoundedRectangleBorder(radius=6),
                                    padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                                ),
                                on_click=lambda _, item=r: self._open_receipt_voucher(item),
                            ),
                        ],
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    padding=ft.Padding.symmetric(horizontal=6, vertical=5),
                    border=ft.Border(bottom=ft.BorderSide(1, colors["border"])),
                )
            )

        receipts_box = ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Icon(ft.Icons.VERIFIED_ROUNDED, size=15, color=ft.Colors.GREEN_600),
                            ft.Text("Verified Fee Payment Slips & Continuous Receipts", size=12, weight=ft.FontWeight.BOLD),
                        ],
                        spacing=6,
                    ),
                    ft.Column(controls=rcpt_controls, spacing=0, scroll=ft.ScrollMode.AUTO, height=220) if rcpt_controls else ft.Text("No payment receipts recorded yet.", size=10.5, color=colors["text_muted"]),
                    ft.Container(
                        content=ft.Row([
                            ft.Icon(ft.Icons.INFO_OUTLINE_ROUNDED, size=13, color=ft.Colors.AMBER_600),
                            ft.Text("Note: All official fee payments are accepted solely at the Hostel Accounts & Cashier Desk.", size=10, color=colors["text_muted"]),
                        ], spacing=6),
                        padding=6,
                    ),
                ],
                spacing=8,
            ),
            padding=14,
            border_radius=10,
            bgcolor=colors["surface_alt"],
            border=ft.Border.all(1, colors["border"]),
        )

        return ft.Container(
            content=ft.Column(controls=[summary_row, receipts_box], spacing=12),
            padding=14,
            border_radius=12,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, colors["border"]),
        )

    # ── TAB 3: SAFETY ALERTS & NOTIFICATIONS ──────────────────────────────
    def _build_alerts_tab(self, colors: dict) -> ft.Control:
        notifs = []
        try:
            notifs = get_user_notifications(self.user["id"], actor=self.user)
        except Exception:
            notifs = []

        cards = []
        for n in notifs:
            nid = n[0]
            title = n[1]
            msg = n[2]
            is_read = bool(n[3]) if len(n) > 3 else False
            created = n[4] if len(n) > 4 else "Recently"

            # Alert category styling
            if "Exit" in title:
                icon = ft.Icons.LOGOUT_ROUNDED
                icon_color = ft.Colors.AMBER_600
                badge_bg = ft.Colors.with_opacity(0.12, ft.Colors.AMBER_600)
            elif "Arrival" in title or "Entry" in title:
                icon = ft.Icons.LOGIN_ROUNDED
                icon_color = ft.Colors.GREEN_600
                badge_bg = ft.Colors.with_opacity(0.12, ft.Colors.GREEN_600)
            elif "Fee" in title or "Receipt" in title:
                icon = ft.Icons.RECEIPT_ROUNDED
                icon_color = ft.Colors.INDIGO_600
                badge_bg = ft.Colors.with_opacity(0.12, ft.Colors.INDIGO_600)
            elif "Leave" in title:
                icon = ft.Icons.HOUSE_ROUNDED
                icon_color = ft.Colors.BLUE_600
                badge_bg = ft.Colors.with_opacity(0.12, ft.Colors.BLUE_600)
            else:
                icon = ft.Icons.NOTIFICATIONS_ACTIVE_ROUNDED if not is_read else ft.Icons.NOTIFICATIONS_NONE_ROUNDED
                icon_color = ft.Colors.INDIGO_500 if not is_read else colors["text_muted"]
                badge_bg = ft.Colors.with_opacity(0.12, icon_color)

            card = ft.Container(
                content=ft.Row(
                    controls=[
                        ft.Container(
                            content=ft.Icon(icon, size=15, color=icon_color),
                            width=30,
                            height=30,
                            border_radius=8,
                            bgcolor=badge_bg,
                            alignment=ft.Alignment.CENTER,
                        ),
                        ft.Column(
                            controls=[
                                ft.Row(
                                    controls=[
                                        ft.Text(title, size=11, weight=ft.FontWeight.BOLD if not is_read else ft.FontWeight.W_500),
                                        ft.Container(
                                            content=ft.Text("NEW", size=8, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                                            padding=ft.Padding.symmetric(horizontal=5, vertical=1),
                                            border_radius=6,
                                            bgcolor=ft.Colors.INDIGO_600,
                                            visible=not is_read,
                                        ),
                                    ],
                                    spacing=6,
                                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                ),
                                ft.Text(msg, size=10.5, color=colors["text"]),
                                ft.Text(str(created or "Just now"), size=9, color=colors["text_muted"]),
                            ],
                            spacing=2,
                            expand=True,
                        ),
                        ft.IconButton(
                            icon=ft.Icons.CHECK_ROUNDED,
                            icon_size=14,
                            tooltip="Mark as read",
                            visible=not is_read,
                            on_click=lambda _, notif_id=nid: self._mark_alert_read(notif_id),
                        ),
                    ],
                    spacing=10,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                padding=10,
                border_radius=8,
                bgcolor=colors["surface_alt"] if is_read else colors["accent_soft"],
                border=ft.Border.all(1, colors["border"] if is_read else colors["accent"]),
            )
            cards.append(card)

        header_row = ft.Row(
            controls=[
                ft.Row([
                    ft.Icon(ft.Icons.NOTIFICATIONS_ACTIVE_ROUNDED, size=15, color=ft.Colors.INDIGO_600),
                    ft.Text("Real-Time Child Safety Feed & Campus Notifications", size=12, weight=ft.FontWeight.BOLD),
                ], spacing=6),
                ft.OutlinedButton(
                    content=ft.Row([ft.Icon(ft.Icons.DONE_ALL_ROUNDED, size=12), ft.Text("Mark all read", size=10)], spacing=4, tight=True),
                    style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=6), padding=ft.Padding.symmetric(horizontal=8, vertical=4)),
                    on_click=lambda _: self._mark_all_alerts_read(),
                ),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

        empty_box = ft.Container(
            content=ft.Column(
                controls=[
                    ft.Icon(ft.Icons.NOTIFICATIONS_NONE_ROUNDED, size=30, color=colors["text_muted"]),
                    ft.Text("No new child alerts at this moment.", size=11, color=colors["text_muted"]),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=6,
            ),
            padding=30,
            alignment=ft.Alignment.CENTER,
        )

        return ft.Container(
            content=ft.Column(
                controls=[
                    header_row,
                    ft.Column(controls=cards, spacing=8, scroll=ft.ScrollMode.AUTO, height=280) if cards else empty_box,
                ],
                spacing=10,
            ),
            padding=14,
            border_radius=12,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, colors["border"]),
        )

    def _mark_alert_read(self, nid: int):
        mark_notification_as_read(nid, actor=self.user)
        self._render_current_tab_content()
        self._safe_update(self.tab_content_area)

    def _mark_all_alerts_read(self):
        mark_all_as_read(self.user["id"], actor=self.user)
        self._render_current_tab_content()
        self._safe_update(self.tab_content_area)

    # ── TAB 4: WARDEN & EMERGENCY HELPLINE ─────────────────────────────────
    def _build_helpline_tab(self, colors: dict) -> ft.Control:
        o = self.overview
        warden = o.get("warden", {})

        def _contact_card(role, name, phone, timing, icon, color):
            return ft.Container(
                content=ft.Row(
                    controls=[
                        ft.Container(
                            content=ft.Icon(icon, size=16, color=color),
                            width=32,
                            height=32,
                            border_radius=8,
                            bgcolor=ft.Colors.with_opacity(0.12, color),
                            alignment=ft.Alignment.CENTER,
                        ),
                        ft.Column(
                            controls=[
                                ft.Text(role.upper(), size=8.5, weight=ft.FontWeight.BOLD, color=color),
                                ft.Text(name, size=12, weight=ft.FontWeight.BOLD),
                                ft.Text(f"Call: {phone} · {timing}", size=10, color=colors["text_muted"]),
                            ],
                            spacing=1,
                            expand=True,
                        ),
                    ],
                    spacing=10,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                padding=12,
                border_radius=10,
                bgcolor=colors["surface_alt"],
                border=ft.Border.all(1, colors["border"]),
                expand=True,
            )

        row1 = ft.Row(
            controls=[
                _contact_card("Chief Warden (Wing A & B)", warden.get("name", "Karan Das (Warden)"), warden.get("phone", "9876543210"), "Available: 8 AM - 10 PM", ft.Icons.ADMIN_PANEL_SETTINGS_ROUNDED, ft.Colors.INDIGO_600),
                _contact_card("Hostel Security Gate", "Campus Main Checkpost", "9876543299", "24x7 Security Patrol", ft.Icons.SECURITY_ROUNDED, ft.Colors.GREEN_600),
            ],
            spacing=10,
        )

        row2 = ft.Row(
            controls=[
                _contact_card("Accounts & Cashier Desk", "Ramesh Verma (Accountant)", "9876543212", "Office: 9 AM - 5 PM", ft.Icons.PAYMENTS_ROUNDED, ft.Colors.AMBER_600),
                _contact_card("Campus Medical Center", "Hostel First-Aid Clinic", "9876543288", "Emergency On-Call", ft.Icons.LOCAL_HOSPITAL_ROUNDED, ft.Colors.RED_500),
            ],
            spacing=10,
        )

        # Parent Welfare Inquiries Box
        concerns = get_parent_welfare_concerns(self.user)
        concern_rows = []
        for c in concerns:
            status_color = ft.Colors.GREEN_600 if c["status"] == "Resolved" else ft.Colors.AMBER_600
            badge = ft.Container(
                content=ft.Text(c["status"].upper(), size=8.5, weight=ft.FontWeight.BOLD, color=status_color),
                padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                border_radius=5,
                bgcolor=ft.Colors.with_opacity(0.12, status_color),
            )
            concern_rows.append(
                ft.Container(
                    content=ft.Row([
                        ft.Text(f"#{c['id']}", size=10, weight=ft.FontWeight.BOLD, color=colors["text_muted"], expand=1),
                        ft.Text(c["category"], size=10.5, weight=ft.FontWeight.BOLD, expand=3),
                        ft.Text(c["description"], size=10, color=colors["text"], no_wrap=True, overflow=ft.TextOverflow.ELLIPSIS, expand=4),
                        ft.Text(c["remarks"], size=9.5, color=colors["text_muted"], no_wrap=True, overflow=ft.TextOverflow.ELLIPSIS, expand=3),
                        ft.Container(content=badge, expand=1, alignment=ft.Alignment.CENTER_RIGHT),
                    ]),
                    padding=ft.Padding.symmetric(horizontal=6, vertical=5),
                    border=ft.Border(bottom=ft.BorderSide(1, colors["border"])),
                )
            )

        welfare_box = ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Row([
                                ft.Icon(ft.Icons.VOLUNTEER_ACTIVISM_ROUNDED, size=15, color=ft.Colors.INDIGO_600),
                                ft.Text("Parent Welfare Inquiries & Warden Communications", size=12, weight=ft.FontWeight.BOLD),
                            ], spacing=6),
                            ft.FilledButton(
                                content=ft.Row([
                                    ft.Icon(ft.Icons.CHAT_ROUNDED, size=12, color=ft.Colors.WHITE),
                                    ft.Text("Message Warden / Concern", size=10, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                                ], spacing=3, tight=True),
                                style=ft.ButtonStyle(
                                    bgcolor=ft.Colors.INDIGO_600,
                                    shape=ft.RoundedRectangleBorder(radius=6),
                                    padding=ft.Padding.symmetric(horizontal=8, vertical=3),
                                ),
                                on_click=lambda _: self._open_welfare_concern_dialog(colors),
                            ),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                    ft.Column(controls=concern_rows, spacing=0, scroll=ft.ScrollMode.AUTO, height=140) if concern_rows else ft.Text("No active welfare inquiries submitted.", size=10.5, color=colors["text_muted"]),
                ],
                spacing=8,
            ),
            padding=14,
            border_radius=10,
            bgcolor=colors["surface_alt"],
            border=ft.Border.all(1, colors["border"]),
        )

        rules_box = ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row([
                        ft.Icon(ft.Icons.GAVEL_ROUNDED, size=15, color=ft.Colors.INDIGO_600),
                        ft.Text("Hostel Campus Policy & Safety Rules for Parents", size=12, weight=ft.FontWeight.BOLD),
                    ], spacing=6),
                    ft.Text("• Campus Gates close strictly at 9:00 PM every evening for student security.", size=10.5, color=colors["text_muted"]),
                    ft.Text("• Daily gatepass allows student outing up to 8:30 PM with biometric entry.", size=10.5, color=colors["text_muted"]),
                    ft.Text("• For multi-day home leave, parent telephonic confirmation is verified prior to warden sign-off.", size=10.5, color=colors["text_muted"]),
                ],
                spacing=6,
            ),
            padding=14,
            border_radius=10,
            bgcolor=colors["surface_alt"],
            border=ft.Border.all(1, colors["border"]),
        )

        # Parent-Warden Direct Chat & Meeting Scheduling
        messages = get_parent_warden_messages(self.user)
        msg_rows = []
        for m in messages[-8:]:
            is_parent = m.get("sender_role", "").lower() == "parent"
            sender_lbl = "You (Parent)" if is_parent else "Hostel Warden"
            sender_col = ft.Colors.INDIGO_600 if is_parent else ft.Colors.TEAL_600
            msg_rows.append(
                ft.Container(
                    content=ft.Row([
                        ft.Text(sender_lbl, size=10, weight=ft.FontWeight.BOLD, color=sender_col, width=95),
                        ft.Text(m.get("message", ""), size=10.5, color=colors["text"], expand=True),
                        ft.Text(str(m.get("created_at", ""))[:16], size=9, color=colors["text_muted"]),
                    ], spacing=8),
                    padding=ft.Padding.symmetric(horizontal=8, vertical=5),
                    border_radius=6,
                    bgcolor=colors["surface"],
                    border=ft.Border.all(1, colors["border"]),
                )
            )

        meetings = get_parent_meetings(self.user)
        meeting_rows = []
        for mtg in meetings[:6]:
            st = mtg.get("status", "Scheduled")
            st_col = ft.Colors.GREEN_600 if st in ("Confirmed", "Completed") else ft.Colors.AMBER_600
            meeting_rows.append(
                ft.Container(
                    content=ft.Row([
                        ft.Icon(ft.Icons.EVENT_ROUNDED, size=15, color=ft.Colors.TEAL_600),
                        ft.Column([
                            ft.Text(f"{mtg.get('date', '')} at {mtg.get('time', '')} • {mtg.get('purpose', '')}", size=10.5, weight=ft.FontWeight.BOLD, color=colors["text"]),
                            ft.Text(mtg.get("remarks", ""), size=9.5, color=colors["text_muted"]),
                        ], spacing=1, expand=True),
                        ft.Text(st.upper(), size=9, weight=ft.FontWeight.BOLD, color=st_col),
                    ], spacing=8, vertical_alignment=ft.CrossAxisAlignment.CENTER),
                    padding=8,
                    border_radius=6,
                    bgcolor=colors["surface"],
                    border=ft.Border.all(1, colors["border"]),
                )
            )

        comm_meeting_row = ft.Row([
            ft.Container(
                content=ft.Column([
                    ft.Row([
                        ft.Row([ft.Icon(ft.Icons.FORUM_ROUNDED, size=15, color=ft.Colors.TEAL_600), ft.Text("Parent–Warden Direct Messages", size=12, weight=ft.FontWeight.BOLD)], spacing=6),
                        ft.FilledButton(
                            "Send Message",
                            style=ft.ButtonStyle(bgcolor=ft.Colors.TEAL_700, color=ft.Colors.WHITE, shape=ft.RoundedRectangleBorder(radius=6)),
                            on_click=lambda _: self._open_warden_message_dialog(colors),
                        ),
                    ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                    ft.Column(msg_rows, spacing=4, scroll=ft.ScrollMode.AUTO, height=130) if msg_rows else ft.Text("No direct messages with Warden yet.", size=10.5, color=colors["text_muted"]),
                ], spacing=8),
                padding=14,
                border_radius=10,
                bgcolor=colors["surface_alt"],
                border=ft.Border.all(1, colors["border"]),
                expand=True,
            ),
            ft.Container(
                content=ft.Column([
                    ft.Row([
                        ft.Row([ft.Icon(ft.Icons.CALENDAR_TODAY_ROUNDED, size=15, color=ft.Colors.INDIGO_600), ft.Text("Warden Meetings & Conferences", size=12, weight=ft.FontWeight.BOLD)], spacing=6),
                        ft.FilledButton(
                            "Schedule Meeting",
                            style=ft.ButtonStyle(bgcolor=ft.Colors.INDIGO_600, color=ft.Colors.WHITE, shape=ft.RoundedRectangleBorder(radius=6)),
                            on_click=lambda _: self._open_schedule_meeting_dialog(colors),
                        ),
                    ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                    ft.Column(meeting_rows, spacing=4, scroll=ft.ScrollMode.AUTO, height=130) if meeting_rows else ft.Text("No parent meetings scheduled yet.", size=10.5, color=colors["text_muted"]),
                ], spacing=8),
                padding=14,
                border_radius=10,
                bgcolor=colors["surface_alt"],
                border=ft.Border.all(1, colors["border"]),
                expand=True,
            ),
        ], spacing=12, vertical_alignment=ft.CrossAxisAlignment.START)

        return ft.Container(
            content=ft.Column(controls=[row1, row2, welfare_box, comm_meeting_row, rules_box], spacing=12),
            padding=14,
            border_radius=12,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, colors["border"]),
        )

    # ── DIALOGS: APPLY LEAVE & WELFARE CONCERN ───────────────────────────
    def _open_apply_leave_dialog(self, colors: dict):
        today_str = datetime.now().strftime("%Y-%m-%d")
        start_in = ft.TextField(label="Departure Date (YYYY-MM-DD)", value=today_str, text_size=11, dense=True, border_radius=6)
        end_in = ft.TextField(label="Return Date (YYYY-MM-DD)", hint_text="YYYY-MM-DD", text_size=11, dense=True, border_radius=6)
        type_drop = ft.Dropdown(
            label="Leave Category",
            value="Home Visit",
            options=[
                ft.dropdown.Option("Home Visit"),
                ft.dropdown.Option("Medical Leave"),
                ft.dropdown.Option("Vacation Pass"),
                ft.dropdown.Option("Family Function"),
            ],
            text_size=11,
            dense=True,
            border_radius=6,
        )
        dest_in = ft.TextField(label="Destination City / Address", value="Home Address", text_size=11, dense=True, border_radius=6)
        reason_in = ft.TextField(label="Reason / Permission Note", hint_text="e.g. Festival family gathering, hometown travel", multiline=True, min_lines=2, text_size=11, dense=True, border_radius=6)

        def _submit(_):
            ok, msg = submit_parent_leave_consent(
                self.user,
                leave_type=type_drop.value,
                start_date=start_in.value,
                end_date=end_in.value,
                reason=reason_in.value,
                destination=dest_in.value,
            )
            dlg.open = False
            self.app_page.update()
            if ok:
                self._show_toast(msg, is_error=False)
                self.load_data()
            else:
                self._show_toast(msg, is_error=True)

        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Row([
                ft.Icon(ft.Icons.HOME_WORK_ROUNDED, color=ft.Colors.INDIGO_600),
                ft.Text("Apply Home Leave Consent", weight=ft.FontWeight.BOLD, size=15),
            ], spacing=6),
            content=ft.Container(
                content=ft.Column([type_drop, start_in, end_in, dest_in, reason_in], spacing=10, tight=True, scroll=ft.ScrollMode.AUTO),
                width=380,
                height=280,
            ),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dlg(dlg)),
                ft.FilledButton("Submit Consent", bgcolor=ft.Colors.INDIGO_600, on_click=_submit),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        self.app_page.show_dialog(dlg)

    def _open_welfare_concern_dialog(self, colors: dict):
        cat_drop = ft.Dropdown(
            label="Inquiry Category",
            value="Health & Medical Care",
            options=[
                ft.dropdown.Option("Health & Medical Care"),
                ft.dropdown.Option("Room & Accommodation"),
                ft.dropdown.Option("Mess Food & Nutrition"),
                ft.dropdown.Option("Academic & Counseling Support"),
                ft.dropdown.Option("General Welfare Inquiry"),
            ],
            text_size=11,
            dense=True,
            border_radius=6,
        )
        prio_drop = ft.Dropdown(
            label="Urgency Level",
            value="Medium",
            options=[
                ft.dropdown.Option("Medium"),
                ft.dropdown.Option("High"),
                ft.dropdown.Option("Urgent"),
            ],
            text_size=11,
            dense=True,
            border_radius=6,
        )
        desc_in = ft.TextField(
            label="Concern Details / Message to Warden",
            hint_text="Please describe your child's health, room adjustment, or welfare request...",
            multiline=True,
            min_lines=3,
            text_size=11,
            dense=True,
            border_radius=6,
        )

        def _submit(_):
            ok, msg = submit_parent_welfare_concern(
                self.user,
                category=cat_drop.value,
                description=desc_in.value,
                priority=prio_drop.value,
            )
            dlg.open = False
            self.app_page.update()
            if ok:
                self._show_toast(msg, is_error=False)
                self.load_data()
            else:
                self._show_toast(msg, is_error=True)

        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Row([
                ft.Icon(ft.Icons.VOLUNTEER_ACTIVISM_ROUNDED, color=ft.Colors.INDIGO_600),
                ft.Text("Message Chief Hostel Warden", weight=ft.FontWeight.BOLD, size=15),
            ], spacing=6),
            content=ft.Container(
                content=ft.Column([cat_drop, prio_drop, desc_in], spacing=10, tight=True, scroll=ft.ScrollMode.AUTO),
                width=380,
                height=250,
            ),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dlg(dlg)),
                ft.FilledButton("Send to Warden", bgcolor=ft.Colors.INDIGO_600, on_click=_submit),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        self.app_page.show_dialog(dlg)

    def _close_dlg(self, dlg):
        dlg.open = False
        if hasattr(self.app_page, "close_dialog"):
            try:
                self.app_page.close_dialog()
            except Exception:
                pass
        self.app_page.update()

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

    # ── MODAL: VIEW RECEIPT SLIP & DOWNLOAD ────────────────────────────────
    def _open_receipt_voucher(self, record):
        from flet_views.fees_view import FeesSubView
        fees_helper = FeesSubView(self.app_page, self.user)
        fees_helper._open_receipt_voucher(record)

    def _open_warden_message_dialog(self, colors: dict):
        msg_f = ft.TextField(label="Message to Hostel Warden", multiline=True, min_lines=3, max_lines=5, dense=True)

        def _submit(_):
            ok, msg = send_parent_warden_message(self.user, msg_f.value or "")
            self._close_dlg(dlg)
            self._show_toast(msg, is_error=not ok)
            if ok:
                self.load_data()

        dlg = ft.AlertDialog(
            title=ft.Text("Message Hostel Warden", weight=ft.FontWeight.BOLD),
            content=ft.Container(msg_f, width=400),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dlg(dlg)),
                ft.FilledButton("Send Message", on_click=_submit, bgcolor=ft.Colors.TEAL_700, color=ft.Colors.WHITE),
            ],
        )
        self.app_page.show_dialog(dlg)

    def _open_schedule_meeting_dialog(self, colors: dict):
        today_str = datetime.now().strftime("%Y-%m-%d")
        date_f = ft.TextField(label="Preferred Date (YYYY-MM-DD)", value=today_str, dense=True)
        time_f = ft.TextField(label="Preferred Time (e.g. 11:00 AM)", value="11:00 AM", dense=True)
        purpose_f = ft.TextField(label="Meeting Purpose", multiline=True, min_lines=2, dense=True)

        def _submit(_):
            ok, msg = schedule_parent_meeting(self.user, (date_f.value or "").strip(), (time_f.value or "").strip(), (purpose_f.value or "").strip())
            self._close_dlg(dlg)
            self._show_toast(msg, is_error=not ok)
            if ok:
                self.load_data()

        dlg = ft.AlertDialog(
            title=ft.Text("Schedule Parent–Warden Meeting", weight=ft.FontWeight.BOLD),
            content=ft.Container(ft.Column([date_f, time_f, purpose_f], spacing=8, tight=True), width=380),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dlg(dlg)),
                ft.FilledButton("Request Meeting", on_click=_submit, bgcolor=ft.Colors.INDIGO_600, color=ft.Colors.WHITE),
            ],
        )
        self.app_page.show_dialog(dlg)
