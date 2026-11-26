"""Housekeeping Manager Operational Dashboard.
Oversees residential room cleaning schedules, washroom sanitization rosters,
common-area hygiene audits, and cleanliness grievance resolutions.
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
from services.housekeeping_service import (
    get_housekeeping_stats,
    get_housekeeping_tasks,
    schedule_cleaning_task,
    update_task_status,
    get_hygiene_complaints,
    record_laundry_batch,
    get_laundry_records,
    update_laundry_status,
    get_floor_cleaning_inspection_report,
)


class HousekeepingDashboardSubView(ft.Column):
    """Full-featured Housekeeping Operations Dashboard."""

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
        self.status_filter = "All"

        self.stats = {}
        self.tasks = []
        self.complaints = []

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
            self.stats = get_housekeeping_stats(actor=self.user)
            self.tasks = get_housekeeping_tasks(status=self.status_filter, actor=self.user)
            self.complaints = get_hygiene_complaints(actor=self.user)

            self._build_kpi_cards(colors)
            self._render_tab_bar(colors)
            self._render_active_tab(colors)
            self._safe_update()
        except Exception as e:
            self.tab_content_area.content = ft.Text(f"Error loading housekeeping desk: {e}", color=ft.Colors.RED_400)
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
                                content=ft.Icon(ft.Icons.CLEANING_SERVICES_ROUNDED, size=24, color=ft.Colors.WHITE),
                                width=46,
                                height=46,
                                border_radius=12,
                                bgcolor=ft.Colors.TEAL_600,
                                alignment=ft.Alignment.CENTER,
                            ),
                            ft.Column(
                                controls=[
                                    ft.Row(
                                        controls=[
                                            ft.Text("Housekeeping & Hygiene Command Desk", size=TEXT_XL, weight=ft.FontWeight.BOLD),
                                            build_status_badge("HYGIENE & SANITATION", "success", colors),
                                        ],
                                        spacing=8,
                                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                    ),
                                    ft.Text(
                                        f"Manager: {self.user.get('full_name', 'Geeta Devi')} · Daily Cleaning · Sanitization Rosters · Quality Inspections",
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
                            ft.FilledButton(
                                content=ft.Row([
                                    ft.Icon(ft.Icons.ADD_TASK_ROUNDED, size=15, color=ft.Colors.WHITE),
                                    ft.Text("Schedule Cleaning", size=TEXT_SM, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                                ], spacing=4),
                                style=ft.ButtonStyle(bgcolor=ft.Colors.TEAL_600, shape=ft.RoundedRectangleBorder(radius=8), padding=ft.Padding.symmetric(horizontal=12, vertical=8)),
                                on_click=lambda _: self._open_schedule_task_dialog(),
                            ),
                            ft.IconButton(
                                icon=ft.Icons.DARK_MODE_ROUNDED if not is_dark else ft.Icons.LIGHT_MODE_ROUNDED,
                                tooltip="Toggle Theme",
                                icon_size=18,
                                on_click=lambda _: self.toggle_theme_fn() if self.toggle_theme_fn else None,
                            ),
                            ft.IconButton(
                                icon=ft.Icons.REFRESH_ROUNDED,
                                tooltip="Refresh Hygiene Desk",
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
            ("Scheduled Tasks", f"{s.get('total_tasks', 0)} Tasks", "Daily hostel areas", ft.Icons.CHECKLIST_ROUNDED, ft.Colors.BLUE_600),
            ("Cleaned & Completed", f"{s.get('completed_tasks', 0)} Done", "Sanitized & inspected", ft.Icons.TASK_ALT_ROUNDED, ft.Colors.GREEN_600),
            ("Pending Cleaning", f"{s.get('pending_tasks', 0)} Areas", "In cleaning queue", ft.Icons.HOURGLASS_TOP_ROUNDED, ft.Colors.AMBER_600 if s.get('pending_tasks', 0) > 0 else ft.Colors.GREEN_600),
            ("Hygiene Rating", f"{s.get('avg_rating', 4.8)} / 5.0 ⭐", "Supervisory audits", ft.Icons.STAR_ROUNDED, ft.Colors.ORANGE_500),
            ("Hygiene Complaints", f"{s.get('hygiene_complaints', 0)} Open", "Washroom / Room tickets", ft.Icons.REPORT_PROBLEM_ROUNDED, ft.Colors.RED_500 if s.get('hygiene_complaints', 0) > 0 else ft.Colors.GREEN_600),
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
            ("🧹 Daily Cleaning Roster", 0),
            ("📋 Common-Area Checklists", 1),
            ("⚠️ Cleanliness Grievances", 2),
            ("⭐ Audit & Inspection Scorecard", 3),
            ("🧺 Linen & Laundry", 4),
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
                bgcolor=ft.Colors.TEAL_600 if is_active else ft.Colors.TRANSPARENT,
                border=ft.Border.all(1, ft.Colors.TEAL_600 if is_active else colors["border"]),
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
            self.tab_content_area.content = self._build_roster_view(colors)
        elif self.selected_tab_idx == 1:
            self.tab_content_area.content = self._build_checklists_view(colors)
        elif self.selected_tab_idx == 2:
            self.tab_content_area.content = self._build_grievances_view(colors)
        elif self.selected_tab_idx == 3:
            self.tab_content_area.content = self._build_inspection_view(colors)
        elif self.selected_tab_idx == 4:
            self.tab_content_area.content = self._build_laundry_view(colors)

    def _build_roster_view(self, colors: dict) -> ft.Control:
        columns = [
            {"title": "ID", "weight": 6},
            {"title": "HOSTEL AREA / ROOM", "weight": 22},
            {"title": "TASK TYPE", "weight": 20},
            {"title": "ASSIGNED HOUSEKEEPER", "weight": 20},
            {"title": "SCHEDULED TIME", "weight": 16},
            {"title": "STATUS", "weight": 14},
            {"title": "ACTION", "weight": 16, "alignment": ft.Alignment.CENTER},
        ]
        rows = []
        for t in self.tasks:
            st = t.get("status", "Scheduled")
            st_type = "success" if st == "Completed" else ("warning" if st == "In Progress" else "info")
            badge = build_status_badge(st, st_type, colors)

            action_ctrl = ft.Container()
            if st != "Completed":
                action_ctrl = ft.FilledButton(
                    content=ft.Row([ft.Icon(ft.Icons.CHECK_ROUNDED, size=13), ft.Text("Verify Cleaned", size=TEXT_XS)], spacing=2),
                    style=ft.ButtonStyle(bgcolor=ft.Colors.GREEN_600, shape=ft.RoundedRectangleBorder(radius=6), padding=ft.Padding.symmetric(horizontal=8, vertical=3)),
                    on_click=lambda _, tid=t["id"]: self._complete_task(tid),
                )
            else:
                rating = t.get("inspection_rating") or 5
                action_ctrl = ft.Text(f"{'⭐' * rating} Verified", size=TEXT_SM, color=ft.Colors.AMBER_600)

            rows.append([
                ft.Text(f"#{t['id']}", size=TEXT_SM, weight=ft.FontWeight.BOLD),
                ft.Text(t["area_name"], size=TEXT_MD, weight=ft.FontWeight.BOLD),
                ft.Text(t["task_type"], size=TEXT_SM),
                ft.Text(t["assigned_staff_name"], size=TEXT_SM),
                ft.Text(f"{t['scheduled_date']} · {t['scheduled_time']}", size=TEXT_SM),
                badge,
                action_ctrl,
            ])
        table = build_responsive_table(
            columns=columns,
            rows=rows,
            colors=colors,
            empty_message="No cleaning tasks currently scheduled.",
            empty_icon=ft.Icons.CLEANING_SERVICES_ROUNDED,
        )

        filters = ["All", "Scheduled", "In Progress", "Completed"]
        filter_chips = []
        for f in filters:
            is_sel = (self.status_filter == f)
            chip = ft.Container(
                content=ft.Text(f, size=TEXT_SM, color=ft.Colors.WHITE if is_sel else colors["text_muted"], weight=ft.FontWeight.BOLD if is_sel else ft.FontWeight.NORMAL),
                padding=ft.Padding.symmetric(horizontal=10, vertical=4),
                border_radius=6,
                bgcolor=ft.Colors.TEAL_600 if is_sel else colors["surface_alt"],
                ink=True,
                on_click=lambda _, val=f: self._set_filter(val),
            )
            filter_chips.append(chip)

        return ft.Column([
            ft.Row([
                ft.Row(filter_chips, spacing=6),
                ft.Container(expand=True),
                ft.FilledButton(
                    content=ft.Row([ft.Icon(ft.Icons.ADD_ROUNDED, size=14), ft.Text("Schedule Area Cleaning", size=TEXT_SM)], spacing=4),
                    style=ft.ButtonStyle(bgcolor=ft.Colors.TEAL_600, shape=ft.RoundedRectangleBorder(radius=6)),
                    on_click=lambda _: self._open_schedule_task_dialog(),
                ),
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            table,
        ], spacing=10)

    def _set_filter(self, val: str):
        self.status_filter = val
        self.load_data()

    def _complete_task(self, tid: int):
        ok, msg = update_task_status(tid, "Completed", inspection_rating=5, inspector_notes="Cleanliness standards approved by supervisor.", actor=self.user)
        self.app_page.snack_bar = ft.SnackBar(ft.Text(msg), bgcolor=ft.Colors.GREEN_600 if ok else ft.Colors.RED_600)
        self.app_page.snack_bar.open = True
        self.load_data()

    def _open_schedule_task_dialog(self):
        area_in = ft.TextField(label="Area Name / Room Number (e.g. Room 104, Floor 1 Washroom)", border_radius=8, dense=True)
        type_in = ft.Dropdown(
            label="Cleaning Protocol",
            value="Daily Deep Cleaning",
            options=[ft.dropdown.Option("Daily Deep Cleaning"), ft.dropdown.Option("Bathroom Sanitization"), ft.dropdown.Option("Mopping & Dusting"), ft.dropdown.Option("Linen Change")],
            border_radius=8,
            dense=True,
        )
        staff_in = ft.TextField(label="Assigned Housekeeping Staff Member", value="Sunita Devi", border_radius=8, dense=True)
        date_in = ft.TextField(label="Scheduled Date", value=datetime.now().strftime("%Y-%m-%d"), border_radius=8, dense=True)
        attach_date_picker(date_in, self.app_page)
        time_in = ft.TextField(label="Scheduled Slot", value="10:30 AM", border_radius=8, dense=True)

        def save_task(_):
            ok, msg = schedule_cleaning_task(area_in.value, type_in.value, staff_in.value, date_in.value, time_in.value, actor=self.user)
            dlg.open = False
            self.app_page.snack_bar = ft.SnackBar(ft.Text(msg), bgcolor=ft.Colors.GREEN_600 if ok else ft.Colors.RED_600)
            self.app_page.snack_bar.open = True
            self.load_data()

        dlg = ft.AlertDialog(
            title=ft.Row([ft.Icon(ft.Icons.CLEANING_SERVICES_ROUNDED, color=ft.Colors.TEAL_600), ft.Text("Schedule Housekeeping Task", size=TEXT_LG, weight=ft.FontWeight.BOLD)]),
            content=ft.Container(
                content=ft.Column([area_in, type_in, staff_in, ft.Row([date_in, time_in])], spacing=10, tight=True),
                width=420,
            ),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: setattr(dlg, "open", False) or self.app_page.update()),
                ft.FilledButton("Confirm Schedule", bgcolor=ft.Colors.TEAL_600, on_click=save_task),
            ],
        )
        self.app_page.dialog = dlg
        dlg.open = True
        self.app_page.update()

    def _build_checklists_view(self, colors: dict) -> ft.Control:
        items = [
            ("Block A & B Corridors", "Sweeping, high-pressure floor mopping with disinfectant", "Daily 07:00 AM & 04:00 PM", "Verified"),
            ("Common Bathrooms (Floors 1-3)", "Anti-bacterial chemical scrub, mirror polish, soap refilling", "Every 4 Hours", "Verified"),
            ("Hostel Dining Hall & Mess Wash Area", "Degreaser floor wash, table sanitization", "After Every Meal", "Verified"),
            ("Study Lounge & Recreation Room", "Dusting, upholstery vacuum, waste bin clearing", "Daily 02:00 PM", "Verified"),
            ("Water Cooler & RO Dispenser Stations", "Drip tray cleaning, sanitizer wipe", "Twice Daily", "Verified"),
        ]
        columns = [
            {"title": "COMMON AREA ZONE", "weight": 28},
            {"title": "MANDATORY CLEANING PROTOCOL", "weight": 34},
            {"title": "FREQUENCY REQUIREMENT", "weight": 22},
            {"title": "COMPLIANCE SLA", "weight": 16},
        ]
        rows = []
        for zone, prot, freq, comp in items:
            rows.append([
                ft.Text(zone, size=TEXT_MD, weight=ft.FontWeight.BOLD),
                ft.Text(prot, size=TEXT_SM),
                ft.Text(freq, size=TEXT_SM),
                build_status_badge(comp, "success", colors),
            ])
        table = build_responsive_table(
            columns=columns,
            rows=rows,
            colors=colors,
            empty_message="No checklist areas defined.",
        )
        return ft.Column([
            ft.Row([ft.Text("Institutional Hygiene & Sanitization Checklists", size=TEXT_LG, weight=ft.FontWeight.BOLD)]),
            table,
        ], spacing=10)

    def _build_grievances_view(self, colors: dict) -> ft.Control:
        columns = [
            {"title": "ID", "weight": 6},
            {"title": "STUDENT ID", "weight": 14},
            {"title": "COMPLAINT TITLE", "weight": 26},
            {"title": "CATEGORY", "weight": 16},
            {"title": "DESCRIPTION", "weight": 26},
            {"title": "STATUS", "weight": 12},
        ]
        rows = []
        for c in self.complaints:
            st = c.get("status", "Pending")
            badge = build_status_badge(st, "danger" if st == "Pending" else "success", colors)
            rows.append([
                ft.Text(f"#{c['id']}", size=TEXT_SM, weight=ft.FontWeight.BOLD),
                ft.Text(c.get("student_id") or "Resident", size=TEXT_MD, weight=ft.FontWeight.BOLD),
                ft.Text(c["title"], size=TEXT_MD),
                ft.Text(c.get("category") or "Cleanliness", size=TEXT_SM),
                ft.Text(c.get("description") or "—", size=TEXT_SM, no_wrap=True, overflow=ft.TextOverflow.ELLIPSIS),
                badge,
            ])
        table = build_responsive_table(
            columns=columns,
            rows=rows,
            colors=colors,
            empty_message="No active cleanliness grievances logged by students.",
            empty_icon=ft.Icons.THUMB_UP_ALT_ROUNDED,
        )
        return ft.Column([
            ft.Row([ft.Text("Student Cleanliness & Washroom Grievance Tickets", size=TEXT_LG, weight=ft.FontWeight.BOLD)]),
            table,
        ], spacing=10)

    def _build_inspection_view(self, colors: dict) -> ft.Control:
        report = get_floor_cleaning_inspection_report(actor=self.user)
        columns = [
            {"title": "HOSTEL FLOOR / ZONE", "weight": 38},
            {"title": "HYGIENE RATING", "weight": 26},
            {"title": "INSPECTION STATUS", "weight": 36},
        ]
        rows = []
        for fr in report.get("floor_ratings", []):
            rows.append([
                ft.Text(fr.get("floor", ""), size=TEXT_MD, weight=ft.FontWeight.BOLD),
                ft.Text(fr.get("rating", ""), size=TEXT_MD, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_600),
                build_status_badge(fr.get("status", "Verified"), "success", colors),
            ])
        table = build_responsive_table(
            columns=columns,
            rows=rows,
            colors=colors,
            empty_message="No audit data recorded.",
        )
        return ft.Column([
            ft.Row([
                ft.Text("Hostel Supervisory Inspection Audit & Scorecards", size=TEXT_LG, weight=ft.FontWeight.BOLD),
                ft.Container(expand=True),
                ft.Text(
                    f"Completed: {report.get('completed_tasks', 0)}/{report.get('total_tasks', 0)} • Avg Rating: {report.get('average_cleanliness_rating', 4.8)}/5.0 • Pending Alerts: {report.get('pending_cleaning_alerts', 0)}",
                    size=TEXT_SM, weight=ft.FontWeight.BOLD, color=ft.Colors.TEAL_600,
                ),
            ]),
            table,
        ], spacing=10)

    def _build_laundry_view(self, colors: dict) -> ft.Control:
        batches = get_laundry_records(actor=self.user)
        columns = [
            {"title": "BATCH #", "weight": 15},
            {"title": "LINEN / ITEM TYPE", "weight": 22},
            {"title": "QTY", "weight": 10},
            {"title": "ISSUED / RETURN", "weight": 23},
            {"title": "STATUS", "weight": 14},
            {"title": "ACTION", "weight": 16, "alignment": ft.Alignment.CENTER},
        ]
        rows = []
        for b in batches:
            st = b.get("status", "In Wash")
            st_type = "success" if st == "Returned" else "warning"
            action_btn = (
                ft.FilledButton(
                    "Mark Returned",
                    style=ft.ButtonStyle(bgcolor=ft.Colors.TEAL_600, color=ft.Colors.WHITE, shape=ft.RoundedRectangleBorder(radius=6)),
                    on_click=lambda _, bid=b["id"]: self._mark_laundry_returned(bid),
                )
                if st != "Returned"
                else ft.Text("Clean Linen Stored", size=TEXT_XS, color=ft.Colors.GREEN_600)
            )
            rows.append([
                ft.Text(b.get("batch_number", ""), size=TEXT_SM, weight=ft.FontWeight.BOLD),
                ft.Column([
                    ft.Text(b.get("item_type", ""), size=TEXT_MD, weight=ft.FontWeight.BOLD),
                    ft.Text(b.get("notes", ""), size=TEXT_XS, color=colors["text_muted"]),
                ], spacing=1),
                ft.Text(str(b.get("quantity", 0)), size=TEXT_MD, weight=ft.FontWeight.BOLD),
                ft.Text(f"Out: {b.get('issued_date', '')} | Back: {b.get('return_date', '')}", size=TEXT_XS, color=colors["text_muted"]),
                build_status_badge(st, st_type, colors),
                action_btn,
            ])

        table = build_responsive_table(
            columns=columns,
            rows=rows,
            colors=colors,
            empty_message="No linen/laundry batches logged yet.",
        )
        return ft.Column([
            ft.Row([
                ft.Text("Linen & Laundry Batch Register", size=TEXT_LG, weight=ft.FontWeight.BOLD),
                ft.FilledButton(
                    content=ft.Row([ft.Icon(ft.Icons.ADD_ROUNDED, size=14), ft.Text("Dispatch Laundry Batch", size=TEXT_SM)], spacing=4),
                    style=ft.ButtonStyle(bgcolor=ft.Colors.TEAL_700, color=ft.Colors.WHITE, shape=ft.RoundedRectangleBorder(radius=6)),
                    on_click=lambda _: self._open_laundry_dialog(),
                ),
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            table,
        ], spacing=10)

    def _mark_laundry_returned(self, batch_id: int):
        ok, msg = update_laundry_status(batch_id, "Returned", actor=self.user)
        sb = ft.SnackBar(ft.Text(msg, color=ft.Colors.WHITE), bgcolor=ft.Colors.GREEN_600 if ok else ft.Colors.RED_600)
        if hasattr(self.app_page, "show_dialog"):
            self.app_page.show_dialog(sb)
        else:
            self.app_page.snack_bar = sb
            sb.open = True
        self.load_data()

    def _open_laundry_dialog(self):
        bnum = ft.TextField(label="Batch Code", value=f"LND-{datetime.now().strftime('%m%d-%H%M')}", dense=True)
        itype = ft.Dropdown(label="Linen Item Type", value="Bed Sheets & Pillow Covers", options=[ft.dropdown.Option("Bed Sheets & Pillow Covers"), ft.dropdown.Option("Hostel Blankets"), ft.dropdown.Option("Dining Aprons & Napkins"), ft.dropdown.Option("Curtains & Mats")], dense=True)
        qty_f = ft.TextField(label="Quantity (Pieces)", value="40", keyboard_type=ft.KeyboardType.NUMBER, dense=True)
        notes_f = ft.TextField(label="Wash Cycle Notes", value="Weekly floor linen disinfection", dense=True)

        def _submit(_):
            try:
                q = int(qty_f.value or 1)
            except ValueError:
                q = 1
            ok, msg = record_laundry_batch((bnum.value or "").strip(), itype.value or "Bed Sheets", q, (notes_f.value or "").strip(), actor=self.user)
            dlg.open = False
            if hasattr(self.app_page, "pop_dialog"):
                try:
                    self.app_page.pop_dialog()
                except Exception:
                    pass
            sb = ft.SnackBar(ft.Text(msg, color=ft.Colors.WHITE), bgcolor=ft.Colors.GREEN_600 if ok else ft.Colors.RED_600)
            if hasattr(self.app_page, "show_dialog"):
                self.app_page.show_dialog(sb)
            else:
                self.app_page.snack_bar = sb
                sb.open = True
            self.load_data()

        dlg = ft.AlertDialog(
            title=ft.Text("Log Linen / Laundry Dispatch Batch", size=TEXT_LG, weight=ft.FontWeight.BOLD),
            content=ft.Container(ft.Column([bnum, itype, qty_f, notes_f], spacing=8, tight=True), width=380),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: setattr(dlg, "open", False) or self.app_page.update()),
                ft.FilledButton("Dispatch Batch", bgcolor=ft.Colors.TEAL_700, color=ft.Colors.WHITE, on_click=_submit),
            ],
        )
        if hasattr(self.app_page, "show_dialog"):
            self.app_page.show_dialog(dlg)
        else:
            self.app_page.overlay.append(dlg)
            dlg.open = True
            self.app_page.update()
