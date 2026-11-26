"""Receptionist & Front Desk Operational Dashboard.
Provides hostel front-office management including admission enquiries, visitor appointments,
courier parcels, vacant room search, and emergency directory.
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
from services.receptionist_service import (
    get_receptionist_stats,
    get_guest_enquiries,
    create_guest_enquiry,
    update_enquiry_status,
    get_visitor_appointments,
    create_visitor_appointment,
    update_appointment_status,
    get_emergency_directory,
    add_emergency_contact,
    convert_enquiry_to_admission,
    get_admission_pipeline_crm,
    upload_student_document,
    get_student_documents,
    generate_digital_id_card,
    get_reception_students_lookup,
)
from services.guard_service import get_courier_parcels, record_quick_delivery, update_courier_parcel_status
from services.room_service import get_all_rooms


class ReceptionistDashboardSubView(ft.Column):
    """Full-featured Receptionist & Front Desk Dashboard."""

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
        self.enquiry_filter = "All"
        self.search_query = ""

        self.stats = {}
        self.enquiries = []
        self.appointments = []
        self.parcels = []
        self.rooms = []
        self.directory = []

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

    def _open_dialog(self, dlg):
        try:
            self.app_page.show_dialog(dlg)
        except Exception:
            dlg.open = True
            if dlg not in self.app_page.overlay:
                self.app_page.overlay.append(dlg)
            self._safe_update()

    def _close_dialog(self, dlg):
        try:
            self.app_page.pop_dialog()
        except Exception:
            pass
        try:
            dlg.open = False
        except Exception:
            pass
        try:
            if dlg in self.app_page.overlay:
                self.app_page.overlay.remove(dlg)
        except Exception:
            pass
        self._safe_update()

    def load_data(self):
        colors = get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)
        try:
            self.stats = get_receptionist_stats(actor=self.user)
            self.enquiries = get_guest_enquiries(status=self.enquiry_filter, actor=self.user)
            self.appointments = get_visitor_appointments(actor=self.user)
            self.parcels = get_courier_parcels(actor=self.user)
            self.rooms = get_all_rooms(actor=self.user)
            self.directory = get_emergency_directory(actor=self.user)

            self._build_kpi_cards(colors)
            self._render_tab_bar(colors)
            self._render_active_tab(colors)
            self._safe_update()
        except Exception as e:
            self.tab_content_area.content = ft.Text(f"Error loading front desk: {e}", color=ft.Colors.RED_400)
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
                                content=ft.Icon(ft.Icons.DESK_ROUNDED, size=24, color=ft.Colors.WHITE),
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
                                            ft.Text("Front Desk & Reception Desk", size=TEXT_XL, weight=ft.FontWeight.BOLD),
                                            build_status_badge("RECEPTION & ADMISSIONS", "info", colors),
                                        ],
                                        spacing=8,
                                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                    ),
                                    ft.Text(
                                        f"Officer on Duty: {self.user.get('full_name', 'Pooja Negi')} · Central Front Office · Visitor & Enquiry Desk",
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
                                    ft.Icon(ft.Icons.PERSON_ADD_ROUNDED, size=15, color=ft.Colors.WHITE),
                                    ft.Text("New Enquiry", size=TEXT_SM, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                                ], spacing=4),
                                style=ft.ButtonStyle(bgcolor=ft.Colors.INDIGO_600, shape=ft.RoundedRectangleBorder(radius=8), padding=ft.Padding.symmetric(horizontal=12, vertical=8)),
                                on_click=lambda _: self._open_add_enquiry_dialog(),
                            ),
                            ft.IconButton(
                                icon=ft.Icons.DARK_MODE_ROUNDED if not is_dark else ft.Icons.LIGHT_MODE_ROUNDED,
                                tooltip="Toggle Theme",
                                icon_size=18,
                                on_click=lambda _: self.toggle_theme_fn() if self.toggle_theme_fn else None,
                            ),
                            ft.IconButton(
                                icon=ft.Icons.REFRESH_ROUNDED,
                                tooltip="Refresh Desk",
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
            ("Total Enquiries", f"{s.get('total_enquiries', 0)} Leads", "Campus inquiries logged", ft.Icons.CONTACT_SUPPORT_ROUNDED, ft.Colors.BLUE_600),
            ("Pending Follow-ups", f"{s.get('pending_enquiries', 0)} Active", "Action required today", ft.Icons.PENDING_ACTIONS_ROUNDED, ft.Colors.AMBER_600 if s.get('pending_enquiries', 0) > 0 else ft.Colors.GREEN_600),
            ("Admitted Students", f"{s.get('admitted_enquiries', 0)} Joined", "Converted admissions", ft.Icons.HOW_TO_REG_ROUNDED, ft.Colors.GREEN_600),
            ("Visitor Appointments", f"{s.get('today_appointments', 0)} Today", "Guard checkpost synced", ft.Icons.EVENT_AVAILABLE_ROUNDED, ft.Colors.PURPLE_600),
            ("Parcels at Desk", f"{s.get('pending_parcels', 0)} Awaiting", "Uncollected deliveries", ft.Icons.LOCAL_SHIPPING_ROUNDED, ft.Colors.ORANGE_600 if s.get('pending_parcels', 0) > 0 else ft.Colors.GREEN_600),
            ("Vacant Beds", f"{s.get('vacant_beds', 0)} Ready", "Immediate allocation", ft.Icons.HOTEL_ROUNDED, ft.Colors.TEAL_600),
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
            ("📋 Admission Enquiries", 0),
            ("🤝 Visitor Appointments", 1),
            ("📦 Courier & Parcel Desk", 2),
            ("🛏️ Live Room Availability", 3),
            ("🚨 Emergency Directory", 4),
            ("🪪 Docs & Digital IDs", 5),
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
            self.tab_content_area.content = self._build_enquiries_view(colors)
        elif self.selected_tab_idx == 1:
            self.tab_content_area.content = self._build_appointments_view(colors)
        elif self.selected_tab_idx == 2:
            self.tab_content_area.content = self._build_parcels_view(colors)
        elif self.selected_tab_idx == 3:
            self.tab_content_area.content = self._build_rooms_availability_view(colors)
        elif self.selected_tab_idx == 4:
            self.tab_content_area.content = self._build_emergency_directory_view(colors)
        elif self.selected_tab_idx == 5:
            self.tab_content_area.content = self._build_docs_and_id_view(colors)

    def _build_enquiries_view(self, colors: dict) -> ft.Control:
        columns = [
            {"title": "ID", "weight": 6},
            {"title": "ENQUIRER NAME", "weight": 18},
            {"title": "CONTACT & EMAIL", "weight": 22},
            {"title": "SUBJECT / QUERY", "weight": 28},
            {"title": "STATUS", "weight": 12},
            {"title": "ACTION", "weight": 14, "alignment": ft.Alignment.CENTER},
        ]
        rows = []
        for enq in self.enquiries:
            st = enq.get("status", "New")
            st_type = "info" if st == "New" else ("warning" if st == "In Progress" else ("success" if st == "Admitted" else "neutral"))
            badge = build_status_badge(st, st_type, colors)

            action_row = ft.Row([
                ft.IconButton(
                    icon=ft.Icons.PERSON_ADD_ALT_1_ROUNDED,
                    icon_size=16,
                    icon_color=ft.Colors.TEAL_600,
                    tooltip="Convert Enquiry to Admission",
                    on_click=lambda _, eq=enq: self._open_convert_admission_dialog(eq),
                ),
                ft.IconButton(
                    icon=ft.Icons.CHECK_CIRCLE_ROUNDED,
                    icon_size=16,
                    icon_color=ft.Colors.GREEN_600,
                    tooltip="Mark Answered",
                    on_click=lambda _, eid=enq["id"]: self._change_enquiry_status(eid, "Answered"),
                ),
                ft.IconButton(
                    icon=ft.Icons.REFRESH_ROUNDED,
                    icon_size=16,
                    icon_color=ft.Colors.AMBER_600,
                    tooltip="Reopen Enquiry",
                    on_click=lambda _, eid=enq["id"]: self._change_enquiry_status(eid, "Open"),
                ),
                ft.IconButton(
                    icon=ft.Icons.CANCEL_ROUNDED,
                    icon_size=16,
                    icon_color=ft.Colors.GREY_500,
                    tooltip="Close Enquiry",
                    on_click=lambda _, eid=enq["id"]: self._change_enquiry_status(eid, "Closed"),
                ),
            ], spacing=2, tight=True, alignment=ft.MainAxisAlignment.CENTER)

            rows.append([
                ft.Text(f"#{enq['id']}", size=TEXT_SM, weight=ft.FontWeight.BOLD),
                ft.Text(enq["enquirer_name"], size=TEXT_MD, weight=ft.FontWeight.BOLD),
                ft.Column([
                    ft.Text(enq["contact_number"], size=TEXT_SM, weight=ft.FontWeight.W_500),
                    ft.Text(enq.get("email") or "No email", size=TEXT_XS, color=colors["text_muted"]),
                ], spacing=1),
                ft.Column([
                    ft.Text(enq["subject"], size=TEXT_MD, weight=ft.FontWeight.W_500),
                    ft.Text(enq.get("details") or "", size=TEXT_XS, color=colors["text_muted"], no_wrap=True, overflow=ft.TextOverflow.ELLIPSIS),
                ], spacing=1),
                badge,
                action_row,
            ])

        table = build_responsive_table(
            columns=columns,
            rows=rows,
            colors=colors,
            empty_message="No admission enquiries found in this category.",
            empty_icon=ft.Icons.CONTACT_SUPPORT_ROUNDED,
        )

        filters = ["All", "Open", "Answered", "Closed"]
        filter_chips = []
        for f in filters:
            is_sel = (self.enquiry_filter == f)
            chip = ft.Container(
                content=ft.Text(f, size=TEXT_SM, color=ft.Colors.WHITE if is_sel else colors["text_muted"], weight=ft.FontWeight.BOLD if is_sel else ft.FontWeight.NORMAL),
                padding=ft.Padding.symmetric(horizontal=10, vertical=4),
                border_radius=6,
                bgcolor=ft.Colors.INDIGO_600 if is_sel else colors["surface_alt"],
                ink=True,
                on_click=lambda _, val=f: self._set_enquiry_filter(val),
            )
            filter_chips.append(chip)

        crm = get_admission_pipeline_crm(actor=self.user)
        crm_banner = ft.Container(
            content=ft.Row([
                ft.Text(f"CRM Pipeline: {crm.get('total_leads', 0)} Leads", size=TEXT_SM, weight=ft.FontWeight.BOLD, color=colors["text"]),
                ft.Text(f"Open: {crm.get('open_leads', 0)}", size=TEXT_SM, color=ft.Colors.INDIGO_500, weight=ft.FontWeight.BOLD),
                ft.Text(f"In Progress: {crm.get('in_progress', 0)}", size=TEXT_SM, color=ft.Colors.AMBER_600, weight=ft.FontWeight.BOLD),
                ft.Text(f"Converted: {crm.get('converted_admissions', 0)} ({crm.get('conversion_rate_pct', 0)}%)", size=TEXT_SM, color=ft.Colors.GREEN_600, weight=ft.FontWeight.BOLD),
            ], spacing=16, wrap=True),
            padding=ft.Padding.symmetric(horizontal=12, vertical=8),
            border_radius=8,
            bgcolor=colors["surface_alt"],
            border=ft.Border.all(1, colors["border"]),
        )

        return ft.Column(
            controls=[
                crm_banner,
                ft.Row(
                    controls=[
                        ft.Row(filter_chips, spacing=6),
                        ft.Container(expand=True),
                        ft.FilledButton(
                            content=ft.Row([ft.Icon(ft.Icons.ADD_ROUNDED, size=14), ft.Text("Log Enquiry", size=TEXT_SM)], spacing=4),
                            style=ft.ButtonStyle(bgcolor=ft.Colors.INDIGO_600, shape=ft.RoundedRectangleBorder(radius=6)),
                            on_click=lambda _: self._open_add_enquiry_dialog(),
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
                table,
            ],
            spacing=10,
        )

    def _set_enquiry_filter(self, val: str):
        self.enquiry_filter = val
        self.load_data()

    def _change_enquiry_status(self, eid: int, status: str):
        ok, msg = update_enquiry_status(eid, status, actor=self.user)
        self.app_page.snack_bar = ft.SnackBar(ft.Text(msg), bgcolor=ft.Colors.GREEN_600 if ok else ft.Colors.RED_600)
        self.app_page.snack_bar.open = True
        self.load_data()

    def _open_add_enquiry_dialog(self):
        name_in = ft.TextField(label="Enquirer Full Name", border_radius=8, dense=True)
        phone_in = ft.TextField(label="Contact Number", border_radius=8, dense=True)
        email_in = ft.TextField(label="Email Address", border_radius=8, dense=True)
        subj_in = ft.TextField(label="Admission Course / Subject", border_radius=8, dense=True)
        details_in = ft.TextField(label="Detailed Query / Preference", multiline=True, min_lines=2, border_radius=8)

        def save_enquiry(_):
            ok, msg = create_guest_enquiry(name_in.value, phone_in.value, email_in.value, subj_in.value, details_in.value, actor=self.user)
            dlg.open = False
            self.app_page.snack_bar = ft.SnackBar(ft.Text(msg), bgcolor=ft.Colors.GREEN_600 if ok else ft.Colors.RED_600)
            self.app_page.snack_bar.open = True
            self.load_data()

        dlg = ft.AlertDialog(
            title=ft.Row([ft.Icon(ft.Icons.CONTACT_SUPPORT_ROUNDED, color=ft.Colors.INDIGO_600), ft.Text("Log New Admission Enquiry", size=TEXT_LG, weight=ft.FontWeight.BOLD)]),
            content=ft.Container(
                content=ft.Column([name_in, phone_in, email_in, subj_in, details_in], spacing=10, tight=True),
                width=440,
            ),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dialog(dlg)),
                ft.FilledButton("Save Enquiry", bgcolor=ft.Colors.INDIGO_600, on_click=save_enquiry),
            ],
        )
        self._open_dialog(dlg)

    def _build_appointments_view(self, colors: dict) -> ft.Control:
        columns = [
            {"title": "ID", "weight": 6},
            {"title": "VISITOR NAME & PHONE", "weight": 24},
            {"title": "HOST STAFF / RESIDENT", "weight": 20},
            {"title": "SCHEDULED DATE & TIME", "weight": 20},
            {"title": "PURPOSE", "weight": 20},
            {"title": "STATUS", "weight": 10},
        ]
        rows = []
        for app in self.appointments:
            st = app.get("status", "Scheduled")
            st_type = "info" if st == "Scheduled" else ("success" if st == "Completed" else "warning")
            badge = build_status_badge(st, st_type, colors)
            rows.append([
                ft.Text(f"#{app['id']}", size=TEXT_SM, weight=ft.FontWeight.BOLD),
                ft.Column([
                    ft.Text(app["visitor_name"], size=TEXT_MD, weight=ft.FontWeight.BOLD),
                    ft.Text(app["visitor_phone"], size=TEXT_XS, color=colors["text_muted"]),
                ], spacing=1),
                ft.Text(app["host_name"], size=TEXT_MD),
                ft.Text(f"{app['appointment_date']} at {app['appointment_time']}", size=TEXT_SM),
                ft.Text(app["purpose"], size=TEXT_SM, no_wrap=True, overflow=ft.TextOverflow.ELLIPSIS),
                badge,
            ])
        table = build_responsive_table(
            columns=columns,
            rows=rows,
            colors=colors,
            empty_message="No visitor appointments scheduled.",
            empty_icon=ft.Icons.EVENT_BUSY_ROUNDED,
        )
        return ft.Column([
            ft.Row([
                ft.Text("Scheduled Visitor & Guardian Appointments", size=TEXT_LG, weight=ft.FontWeight.BOLD),
                ft.Container(expand=True),
                ft.FilledButton(
                    content=ft.Row([ft.Icon(ft.Icons.EVENT_ROUNDED, size=14), ft.Text("Schedule Appointment", size=TEXT_SM)], spacing=4),
                    style=ft.ButtonStyle(bgcolor=ft.Colors.INDIGO_600, shape=ft.RoundedRectangleBorder(radius=6)),
                    on_click=lambda _: self._open_schedule_appointment_dialog(),
                ),
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            table,
        ], spacing=10)

    def _open_schedule_appointment_dialog(self):
        vname = ft.TextField(label="Visitor Full Name", border_radius=8, dense=True)
        vphone = ft.TextField(label="Visitor Phone Number", border_radius=8, dense=True)
        hname = ft.TextField(label="Host Name / Official", value="Karan Das (Warden)", border_radius=8, dense=True)
        adate = ft.TextField(label="Date (YYYY-MM-DD)", value=datetime.now().strftime("%Y-%m-%d"), border_radius=8, dense=True)
        attach_date_picker(adate, self.app_page)
        atime = ft.TextField(label="Time", value="11:00 AM", border_radius=8, dense=True)
        purp = ft.TextField(label="Meeting Purpose", border_radius=8, dense=True)

        def save_appt(_):
            ok, msg = create_visitor_appointment(vname.value, vphone.value, hname.value, adate.value, atime.value, purp.value, actor=self.user)
            dlg.open = False
            self.app_page.snack_bar = ft.SnackBar(ft.Text(msg), bgcolor=ft.Colors.GREEN_600 if ok else ft.Colors.RED_600)
            self.app_page.snack_bar.open = True
            self.load_data()

        dlg = ft.AlertDialog(
            title=ft.Row([ft.Icon(ft.Icons.EVENT_AVAILABLE_ROUNDED, color=ft.Colors.INDIGO_600), ft.Text("Schedule Visitor Appointment", size=TEXT_LG, weight=ft.FontWeight.BOLD)]),
            content=ft.Container(
                content=ft.Column([vname, vphone, hname, adate, atime, purp], spacing=10, tight=True),
                width=420,
            ),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dialog(dlg)),
                ft.FilledButton("Confirm Appointment", bgcolor=ft.Colors.INDIGO_600, on_click=save_appt),
            ],
        )
        self._open_dialog(dlg)

    def _build_parcels_view(self, colors: dict) -> ft.Control:
        columns = [
            {"title": "ID", "weight": 6},
            {"title": "RECIPIENT", "weight": 22},
            {"title": "COURIER & TRACKING", "weight": 24},
            {"title": "TYPE / CONTENTS", "weight": 18},
            {"title": "STATUS", "weight": 14},
            {"title": "ACTION", "weight": 16, "alignment": ft.Alignment.CENTER},
        ]
        rows = []
        for p in self.parcels:
            st = p.get("status", "Received")
            st_type = "warning" if st in ("Received", "Pending Collection") else "success"
            badge = build_status_badge(st, st_type, colors)

            action_ctrl = ft.Container()
            if st != "Delivered":
                action_ctrl = ft.FilledButton(
                    content=ft.Text("Mark Collected", size=TEXT_XS, color=ft.Colors.WHITE, weight=ft.FontWeight.BOLD),
                    style=ft.ButtonStyle(bgcolor=ft.Colors.GREEN_600, shape=ft.RoundedRectangleBorder(radius=6), padding=ft.Padding.symmetric(horizontal=8, vertical=3)),
                    on_click=lambda _, pid=p["id"]: self._mark_parcel_collected(pid),
                )
            else:
                action_ctrl = ft.Text("Collected", size=TEXT_SM, color=colors["text_muted"])

            rows.append([
                ft.Text(f"#{p['id']}", size=TEXT_SM, weight=ft.FontWeight.BOLD),
                ft.Column([
                    ft.Text(p["recipient_name"], size=TEXT_MD, weight=ft.FontWeight.BOLD),
                    ft.Text(f"{p.get('recipient_type', 'Student')} #{p.get('recipient_id', '—')}", size=TEXT_XS, color=colors["text_muted"]),
                ], spacing=1),
                ft.Column([
                    ft.Text(p["courier_company"], size=TEXT_MD),
                    ft.Text(f"AWB: {p.get('tracking_number') or '—'}", size=TEXT_XS, color=colors["text_muted"]),
                ], spacing=1),
                ft.Text(p.get("parcel_type") or "General", size=TEXT_SM),
                badge,
                action_ctrl,
            ])
        table = build_responsive_table(
            columns=columns,
            rows=rows,
            colors=colors,
            empty_message="No courier parcels logged at front desk.",
            empty_icon=ft.Icons.LOCAL_SHIPPING_ROUNDED,
        )
        return ft.Column([
            ft.Row([
                ft.Text("Incoming Courier, Speedpost & Parcel Intake", size=TEXT_LG, weight=ft.FontWeight.BOLD),
                ft.Container(expand=True),
                ft.FilledButton(
                    content=ft.Row([ft.Icon(ft.Icons.ADD_BOX_ROUNDED, size=14), ft.Text("Log Received Parcel", size=TEXT_SM)], spacing=4),
                    style=ft.ButtonStyle(bgcolor=ft.Colors.INDIGO_600, shape=ft.RoundedRectangleBorder(radius=6)),
                    on_click=lambda _: self._open_log_parcel_dialog(),
                ),
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            table,
        ], spacing=10)

    def _mark_parcel_collected(self, pid: int):
        ok, msg = update_courier_parcel_status(pid, "Collected", actor=self.user)
        self.app_page.snack_bar = ft.SnackBar(ft.Text(msg), bgcolor=ft.Colors.GREEN_600 if ok else ft.Colors.RED_600)
        self.app_page.snack_bar.open = True
        self.load_data()

    def _open_log_parcel_dialog(self):
        rname = ft.TextField(label="Student / Recipient Full Name", border_radius=8, dense=True)
        rtype = ft.Dropdown(label="Recipient Type", value="Student", options=[ft.dropdown.Option("Student"), ft.dropdown.Option("Staff")], border_radius=8, dense=True)
        rid = ft.TextField(label="Student Code / Room No", border_radius=8, dense=True)
        courier = ft.TextField(label="Courier Service (e.g. BlueDart, Amazon, Speedpost)", border_radius=8, dense=True)
        tracking = ft.TextField(label="Tracking AWB Number", border_radius=8, dense=True)
        ptype = ft.Dropdown(label="Parcel Category", value="Package", options=[ft.dropdown.Option("Package"), ft.dropdown.Option("Document"), ft.dropdown.Option("Medicine"), ft.dropdown.Option("Fragile")], border_radius=8, dense=True)

        def save_parcel(_):
            ok, msg = record_quick_delivery(rtype.value, rid.value, rname.value, courier.value, tracking.value, ptype.value, actor=self.user)
            dlg.open = False
            self.app_page.snack_bar = ft.SnackBar(ft.Text(msg), bgcolor=ft.Colors.GREEN_600 if ok else ft.Colors.RED_600)
            self.app_page.snack_bar.open = True
            self.load_data()

        dlg = ft.AlertDialog(
            title=ft.Row([ft.Icon(ft.Icons.LOCAL_SHIPPING_ROUNDED, color=ft.Colors.INDIGO_600), ft.Text("Log Inbound Courier Parcel", size=TEXT_LG, weight=ft.FontWeight.BOLD)]),
            content=ft.Container(
                content=ft.Column([rname, rtype, rid, courier, tracking, ptype], spacing=10, tight=True),
                width=420,
            ),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dialog(dlg)),
                ft.FilledButton("Intake Parcel", bgcolor=ft.Colors.INDIGO_600, on_click=save_parcel),
            ],
        )
        self._open_dialog(dlg)

    def _build_rooms_availability_view(self, colors: dict) -> ft.Control:
        def _norm_room(r):
            if isinstance(r, dict):
                return {
                    "room_number": r.get("room_number", ""),
                    "block": r.get("block", "A"),
                    "floor": r.get("floor", 1),
                    "capacity": r.get("capacity", 2),
                    "occupied": r.get("occupied_beds", r.get("occupied", 0)),
                    "available": r.get("available_beds", r.get("available", 0)),
                }
            return {
                "room_number": str(r[1]) if len(r) > 1 else "",
                "floor": r[2] if len(r) > 2 else 1,
                "capacity": r[3] if len(r) > 3 else 2,
                "occupied": r[4] if len(r) > 4 else 0,
                "available": r[5] if len(r) > 5 else 0,
                "block": r[8] if len(r) > 8 else "A",
            }
        rooms_list = [_norm_room(r) for r in self.rooms]
        vacant_rooms = [r for r in rooms_list if r["available"] > 0]
        columns = [
            {"title": "ROOM NO", "weight": 14},
            {"title": "BLOCK / FLOOR", "weight": 20},
            {"title": "CAPACITY", "weight": 16},
            {"title": "OCCUPIED", "weight": 16},
            {"title": "AVAILABLE BEDS", "weight": 18},
            {"title": "STATUS", "weight": 16},
        ]
        rows = []
        for r in rooms_list:
            avail = r["available"]
            st = "Vacant Ready" if avail > 0 else "Fully Occupied"
            badge = build_status_badge(st, "success" if avail > 0 else "neutral", colors)
            rows.append([
                ft.Text(f"Room {r['room_number']}", size=TEXT_MD, weight=ft.FontWeight.BOLD),
                ft.Text(f"Block {r.get('block', 'A')} · Floor {r.get('floor', 1)}", size=TEXT_SM),
                ft.Text(f"{r.get('capacity', 2)} Beds", size=TEXT_SM),
                ft.Text(f"{r.get('occupied', 0)} Beds", size=TEXT_SM),
                ft.Text(f"{avail} Available", size=TEXT_MD, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_600 if avail > 0 else colors["text_muted"]),
                badge,
            ])
        table = build_responsive_table(
            columns=columns,
            rows=rows,
            colors=colors,
            empty_message="No rooms configured in hostel inventory.",
        )
        return ft.Column([
            ft.Row([
                ft.Text(f"Live Hostel Room Inventory ({len(vacant_rooms)} Rooms with Vacancies)", size=TEXT_LG, weight=ft.FontWeight.BOLD),
            ]),
            table,
        ], spacing=10)

    def _build_emergency_directory_view(self, colors: dict) -> ft.Control:
        columns = [
            {"title": "PRIORITY", "weight": 10},
            {"title": "CONTACT NAME & OFFICIAL", "weight": 26},
            {"title": "DEPARTMENT / SERVICE", "weight": 22},
            {"title": "TELEPHONE NUMBER", "weight": 22},
            {"title": "SPECIAL INSTRUCTIONS", "weight": 20},
        ]
        rows = []
        for d in self.directory:
            prio = d.get("priority_order", 1)
            prio_badge = build_status_badge(f"Tier {prio}", "danger" if prio == 1 else "warning", colors)
            rows.append([
                prio_badge,
                ft.Text(d["contact_name"], size=TEXT_MD, weight=ft.FontWeight.BOLD),
                ft.Text(d["department"], size=TEXT_SM),
                ft.Row([
                    ft.Icon(ft.Icons.PHONE_ROUNDED, size=14, color=ft.Colors.GREEN_600),
                    ft.Text(d["phone_number"], size=TEXT_MD, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_600),
                ], spacing=4),
                ft.Text(d.get("notes") or "Available 24x7", size=TEXT_SM, color=colors["text_muted"]),
            ])
        table = build_responsive_table(
            columns=columns,
            rows=rows,
            colors=colors,
            empty_message="No emergency contacts configured.",
        )
        return ft.Column([
            ft.Row([
                ft.Text("Central Campus Emergency Contact Directory", size=TEXT_LG, weight=ft.FontWeight.BOLD),
                ft.Container(expand=True),
                ft.FilledButton(
                    content=ft.Row([ft.Icon(ft.Icons.PHONE_IN_TALK_ROUNDED, size=14), ft.Text("Add Emergency Contact", size=TEXT_SM)], spacing=4),
                    style=ft.ButtonStyle(bgcolor=ft.Colors.INDIGO_600, shape=ft.RoundedRectangleBorder(radius=6)),
                    on_click=lambda _: self._open_add_emergency_contact_dialog(),
                ),
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            table,
        ], spacing=10)

    def _open_add_emergency_contact_dialog(self):
        cname = ft.TextField(label="Official / Service Name", border_radius=8, dense=True)
        cdept = ft.TextField(label="Department / Agency (e.g. Police, Hospital, Fire)", border_radius=8, dense=True)
        cphone = ft.TextField(label="Direct Helpline Phone Number", border_radius=8, dense=True)
        cprio = ft.Dropdown(label="Priority Order", value="1", options=[ft.dropdown.Option("1"), ft.dropdown.Option("2"), ft.dropdown.Option("3")], border_radius=8, dense=True)
        cnotes = ft.TextField(label="Notes / Availability", border_radius=8, dense=True)

        def save_contact(_):
            ok, msg = add_emergency_contact(cname.value, cdept.value, cphone.value, int(cprio.value), cnotes.value, actor=self.user)
            dlg.open = False
            self.app_page.snack_bar = ft.SnackBar(ft.Text(msg), bgcolor=ft.Colors.GREEN_600 if ok else ft.Colors.RED_600)
            self.app_page.snack_bar.open = True
            self.load_data()

        dlg = ft.AlertDialog(
            title=ft.Row([ft.Icon(ft.Icons.CONTACT_PHONE_ROUNDED, color=ft.Colors.INDIGO_600), ft.Text("Add Emergency Contact", size=TEXT_LG, weight=ft.FontWeight.BOLD)]),
            content=ft.Container(
                content=ft.Column([cname, cdept, cphone, cprio, cnotes], spacing=10, tight=True),
                width=420,
            ),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dialog(dlg)),
                ft.FilledButton("Save Contact", bgcolor=ft.Colors.INDIGO_600, on_click=save_contact),
            ],
        )
        self._open_dialog(dlg)

    def _open_convert_admission_dialog(self, enq: dict):
        room_f = ft.TextField(label="Assign Room Number (Optional, e.g. 101)", border_radius=8, dense=True)

        def _submit(_):
            ok, msg = convert_enquiry_to_admission(enq["id"], (room_f.value or "").strip() or None, actor=self.user)
            self._close_dialog(dlg)
            if self.app_page:
                sb = ft.SnackBar(ft.Text(msg, color=ft.Colors.WHITE), bgcolor=ft.Colors.GREEN_600 if ok else ft.Colors.RED_600)
                if hasattr(self.app_page, "show_dialog"):
                    self.app_page.show_dialog(sb)
                else:
                    self.app_page.snack_bar = sb
                    sb.open = True
            self.load_data()

        dlg = ft.AlertDialog(
            title=ft.Text(f"Convert Enquiry #{enq['id']} ({enq.get('enquirer_name', '')}) to Admission", size=TEXT_LG, weight=ft.FontWeight.BOLD),
            content=ft.Container(ft.Column([
                ft.Text("This creates an official resident student account, marks the enquiry converted, and notifies Admin/Warden & Owner.", size=TEXT_SM),
                room_f,
            ], spacing=10, tight=True), width=420),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dialog(dlg)),
                ft.FilledButton("Convert to Admission", bgcolor=ft.Colors.TEAL_700, color=ft.Colors.WHITE, on_click=_submit),
            ],
        )
        self._open_dialog(dlg)

    def _build_docs_and_id_view(self, colors: dict) -> ft.Control:
        students = get_reception_students_lookup(actor=self.user)
        if not students:
            return ft.Text("No active students found.", size=TEXT_MD, color=colors["text_muted"])

        sel_code = getattr(self, "selected_doc_student_code", None)
        if not sel_code or not any(s["student_id"] == sel_code for s in students):
            sel_code = students[0]["student_id"]
            self.selected_doc_student_code = sel_code

        sel_student = next(s for s in students if s["student_id"] == sel_code)
        dd_opts = [ft.dropdown.Option(s["student_id"], f"{s['student_id']} - {s['name']} (Room {s['room_number']})") for s in students]

        def _on_pick(e):
            self.selected_doc_student_code = e.control.value
            self._render_active_tab(colors)
            self._safe_update()

        student_picker = ft.Dropdown(label="Select Student Profile", value=sel_code, options=dd_opts, dense=True, expand=True, on_select=_on_pick)

        id_card = generate_digital_id_card(sel_code)
        id_box = ft.Container(
            content=ft.Column([
                ft.Row([
                    ft.Icon(ft.Icons.BADGE_ROUNDED, size=20, color=ft.Colors.INDIGO_600),
                    ft.Text("Verified Digital Hostel ID Card Preview", size=TEXT_LG, weight=ft.FontWeight.BOLD),
                ], spacing=8),
                ft.Divider(height=1, color=colors["border"]),
                ft.Text(f"Name: {id_card.get('name', '—')} ({id_card.get('student_id', '—')})", size=TEXT_MD, weight=ft.FontWeight.BOLD),
                ft.Text(f"Course: {id_card.get('course', '—')} • {id_card.get('year', '—')}", size=TEXT_SM, color=colors["text_muted"]),
                ft.Text(f"Room: {id_card.get('room_number', '—')} • Phone: {id_card.get('phone', '—')} • Emergency: {id_card.get('emergency_contact', '—')}", size=TEXT_SM, color=colors["text_muted"]),
                ft.Text(f"Barcode Credential: {id_card.get('barcode', '—')} • Status: {id_card.get('status', 'Active')}", size=TEXT_SM, color=ft.Colors.TEAL_600, weight=ft.FontWeight.BOLD),
            ], spacing=4),
            padding=14,
            border_radius=10,
            bgcolor=colors["surface_alt"],
            border=ft.Border.all(1.5, ft.Colors.INDIGO_400),
            expand=True,
        )

        docs = get_student_documents(sel_student["id"])
        doc_rows = []
        for d in docs:
            st = d.get("verification_status", d.get("status", "Pending"))
            st_col = ft.Colors.GREEN_600 if st == "Verified" else ft.Colors.AMBER_600
            doc_rows.append(
                ft.Container(
                    content=ft.Row([
                        ft.Icon(ft.Icons.INSERT_DRIVE_FILE_ROUNDED, size=15, color=ft.Colors.INDIGO_500),
                        ft.Column([
                            ft.Text(f"{d.get('doc_type', '')}", size=TEXT_SM, weight=ft.FontWeight.BOLD),
                            ft.Text(f"File: {d.get('file_name', '')}", size=TEXT_XS, color=colors["text_muted"]),
                        ], spacing=1, expand=True),
                        ft.Text(str(st).upper(), size=TEXT_XS, weight=ft.FontWeight.BOLD, color=st_col),
                    ], spacing=8),
                    padding=8,
                    border_radius=6,
                    bgcolor=colors["surface"],
                    border=ft.Border.all(1, colors["border"]),
                )
            )
        if not doc_rows:
            doc_rows.append(ft.Text("No documents uploaded yet for this student.", size=TEXT_SM, color=colors["text_muted"]))

        docs_box = ft.Container(
            content=ft.Column([
                ft.Row([
                    ft.Text("Admission Document Checklist", size=TEXT_LG, weight=ft.FontWeight.BOLD),
                    ft.FilledButton(
                        content=ft.Row([ft.Icon(ft.Icons.UPLOAD_FILE_ROUNDED, size=14), ft.Text("Upload Document", size=TEXT_SM)], spacing=4),
                        style=ft.ButtonStyle(bgcolor=ft.Colors.INDIGO_600, color=ft.Colors.WHITE, shape=ft.RoundedRectangleBorder(radius=6)),
                        on_click=lambda _: self._open_upload_doc_dialog(sel_student),
                    ),
                ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                ft.Column(doc_rows, spacing=6),
            ], spacing=8),
            padding=14,
            border_radius=10,
            bgcolor=colors["surface_alt"],
            border=ft.Border.all(1, colors["border"]),
            expand=True,
        )

        return ft.Column([
            ft.Row([student_picker], spacing=10),
            ft.Row([id_box, docs_box], spacing=12, vertical_alignment=ft.CrossAxisAlignment.START),
        ], spacing=12)

    def _open_upload_doc_dialog(self, student: dict):
        dtype = ft.Dropdown(label="Document Type", value="Aadhar / National ID", options=[ft.dropdown.Option("Aadhar / National ID"), ft.dropdown.Option("College Admission Letter"), ft.dropdown.Option("Parent Consent Form"), ft.dropdown.Option("Medical Fitness Certificate"), ft.dropdown.Option("Passport Photo")], dense=True)
        fname = ft.TextField(label="Document File Reference / Serial #", hint_text="e.g. aadhar_stu005.pdf", dense=True)

        def _submit(_):
            ok, msg = upload_student_document(student["id"], dtype.value or "Document", (fname.value or "doc.pdf").strip(), actor=self.user)
            self._close_dialog(dlg)
            if self.app_page:
                sb = ft.SnackBar(ft.Text(msg, color=ft.Colors.WHITE), bgcolor=ft.Colors.GREEN_600 if ok else ft.Colors.RED_600)
                if hasattr(self.app_page, "show_dialog"):
                    self.app_page.show_dialog(sb)
                else:
                    self.app_page.snack_bar = sb
                    sb.open = True
            self.load_data()

        dlg = ft.AlertDialog(
            title=ft.Text(f"Log Document for {student['name']} ({student['student_id']})", size=TEXT_LG, weight=ft.FontWeight.BOLD),
            content=ft.Container(ft.Column([dtype, fname], spacing=8, tight=True), width=380),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dialog(dlg)),
                ft.FilledButton("Save Document", bgcolor=ft.Colors.INDIGO_600, color=ft.Colors.WHITE, on_click=_submit),
            ],
        )
        self._open_dialog(dlg)
