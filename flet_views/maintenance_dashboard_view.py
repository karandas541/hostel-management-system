"""Maintenance Manager & Technical Operations Dashboard.
Provides full facility lifecycle management: work order generation, technician scheduling,
preventive maintenance programs, equipment histories, and repair expenditure.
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
from services.maintenance_service import (
    get_maintenance_stats,
    get_all_work_orders,
    create_work_order,
    update_work_order_status,
    get_technicians_list,
    add_technician,
    toggle_technician_availability,
    get_maintenance_category_costs,
    request_spare_parts,
    get_preventive_maintenance_calendar,
    get_equipment_warranty_and_sla_tracking,
)
from services.inventory_service import get_inventory_items


class MaintenanceDashboardSubView(ft.Column):
    """Full-featured Maintenance & Technical Operations Dashboard."""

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
        self.work_orders = []
        self.technicians = []
        self.cost_breakdown = []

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
            self.stats = get_maintenance_stats(actor=self.user)
            self.work_orders = get_all_work_orders(status_filter=self.status_filter, actor=self.user)
            self.technicians = get_technicians_list(actor=self.user)
            self.cost_breakdown = get_maintenance_category_costs(actor=self.user)

            self._build_kpi_cards(colors)
            self._render_tab_bar(colors)
            self._render_active_tab(colors)
            self._safe_update()
        except Exception as e:
            self.tab_content_area.content = ft.Text(f"Error loading maintenance desk: {e}", color=ft.Colors.RED_400)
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
                                content=ft.Icon(ft.Icons.HANDYMAN_ROUNDED, size=24, color=ft.Colors.WHITE),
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
                                            ft.Text("Maintenance & Technical Desk", size=TEXT_XL, weight=ft.FontWeight.BOLD),
                                            build_status_badge("FACILITY & INFRASTRUCTURE", "warning", colors),
                                        ],
                                        spacing=8,
                                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                    ),
                                    ft.Text(
                                        f"Supervisor: {self.user.get('full_name', 'Anil Bisht')} · Work Orders · Technicians · Preventive Assets",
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
                                    ft.Icon(ft.Icons.BUILD_ROUNDED, size=15, color=ft.Colors.WHITE),
                                    ft.Text("New Work Order", size=TEXT_SM, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                                ], spacing=4),
                                style=ft.ButtonStyle(bgcolor=ft.Colors.INDIGO_600, shape=ft.RoundedRectangleBorder(radius=8), padding=ft.Padding.symmetric(horizontal=12, vertical=8)),
                                on_click=lambda _: self._open_add_work_order_dialog(),
                            ),
                            ft.IconButton(
                                icon=ft.Icons.DARK_MODE_ROUNDED if not is_dark else ft.Icons.LIGHT_MODE_ROUNDED,
                                tooltip="Toggle Theme",
                                icon_size=18,
                                on_click=lambda _: self.toggle_theme_fn() if self.toggle_theme_fn else None,
                            ),
                            ft.IconButton(
                                icon=ft.Icons.REFRESH_ROUNDED,
                                tooltip="Refresh Telemetry",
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
            ("Total Work Orders", f"{s.get('total_tickets', 0)} Orders", "Campus repair requests", ft.Icons.ASSIGNMENT_ROUNDED, ft.Colors.BLUE_600),
            ("Open / Pending", f"{s.get('pending_tickets', 0)} Active", "Awaiting assignment", ft.Icons.PENDING_ACTIONS_ROUNDED, ft.Colors.AMBER_600 if s.get('pending_tickets', 0) > 0 else ft.Colors.GREEN_600),
            ("In Progress", f"{s.get('in_progress', 0)} Repairing", "Technician on site", ft.Icons.HARDWARE_ROUNDED, ft.Colors.INDIGO_600),
            ("Resolved Work Orders", f"{s.get('resolved', 0)} Fixed", "100% Quality SLA verified", ft.Icons.CHECK_CIRCLE_ROUNDED, ft.Colors.GREEN_600),
            ("Available Technicians", f"{s.get('available_techs', 0)} / {s.get('tech_count', 0)} Ready", "Electricians, Plumbers, HVAC", ft.Icons.ENGINEERING_ROUNDED, ft.Colors.PURPLE_600),
            ("Total Repair Cost", f"₹{s.get('total_cost', 0):,.0f}", "Cumulative asset expenditure", ft.Icons.PAYMENTS_ROUNDED, ft.Colors.TEAL_600),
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
            ("🔧 Active Work Orders", 0),
            ("👷 Technician Roster", 1),
            ("📅 Preventive Maintenance & History", 2),
            ("💰 Maintenance Cost Analysis", 3),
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
            self.tab_content_area.content = self._build_work_orders_view(colors)
        elif self.selected_tab_idx == 1:
            self.tab_content_area.content = self._build_technicians_view(colors)
        elif self.selected_tab_idx == 2:
            self.tab_content_area.content = self._build_preventive_view(colors)
        elif self.selected_tab_idx == 3:
            self.tab_content_area.content = self._build_costs_view(colors)

    def _build_work_orders_view(self, colors: dict) -> ft.Control:
        columns = [
            {"title": "TICKET ID", "weight": 14},
            {"title": "FACILITY ASSET", "weight": 20},
            {"title": "ISSUE DETAILS", "weight": 26},
            {"title": "ASSIGNED TECHNICIAN", "weight": 18},
            {"title": "PRIORITY / TARGET", "weight": 16},
            {"title": "STATUS", "weight": 12},
            {"title": "ACTION", "weight": 14, "alignment": ft.Alignment.CENTER},
        ]
        rows = []
        for wo in self.work_orders:
            st = wo.get("status", "Open")
            st_type = "danger" if st == "Open" else ("warning" if st == "In Progress" else "success")
            badge = build_status_badge(st, st_type, colors)

            action_row = ft.Row([
                ft.IconButton(
                    icon=ft.Icons.HARDWARE_ROUNDED,
                    icon_size=16,
                    icon_color=ft.Colors.TEAL_600,
                    tooltip="Request Spare Parts from Store",
                    on_click=lambda _, w=wo: self._open_spare_parts_dialog(w),
                ),
                ft.IconButton(
                    icon=ft.Icons.CHECK_CIRCLE_OUTLINE_ROUNDED,
                    icon_size=16,
                    icon_color=ft.Colors.GREEN_600,
                    tooltip="Mark Resolved",
                    on_click=lambda _, tid=wo["ticket_id"]: self._change_status(tid, "Resolved"),
                ),
                ft.IconButton(
                    icon=ft.Icons.BUILD_CIRCLE_ROUNDED,
                    icon_size=16,
                    icon_color=ft.Colors.INDIGO_600,
                    tooltip="Mark In Progress",
                    on_click=lambda _, tid=wo["ticket_id"]: self._change_status(tid, "In Progress"),
                ),
            ], spacing=2, tight=True, alignment=ft.MainAxisAlignment.CENTER)

            rows.append([
                ft.Text(wo["ticket_id"], size=TEXT_SM, weight=ft.FontWeight.BOLD),
                ft.Column([
                    ft.Text(wo["facility_name"], size=TEXT_MD, weight=ft.FontWeight.BOLD),
                    ft.Text(f"Category: {wo.get('category', 'General')}", size=TEXT_XS, color=colors["text_muted"]),
                ], spacing=1),
                ft.Text(wo["issue_description"], size=TEXT_SM, no_wrap=True, overflow=ft.TextOverflow.ELLIPSIS),
                ft.Text(f"{wo.get('technician_name') or 'Unassigned'} ({wo.get('technician_trade') or '—'})", size=TEXT_SM),
                ft.Column([
                    build_status_badge(wo.get("priority", "Medium"), "danger" if wo.get("priority") == "High" else "info", colors),
                    ft.Text(f"Due: {wo.get('target_date') or '—'}", size=TEXT_XS, color=colors["text_muted"]),
                ], spacing=2),
                badge,
                action_row,
            ])

        table = build_responsive_table(
            columns=columns,
            rows=rows,
            colors=colors,
            empty_message="No maintenance work orders found matching filter.",
            empty_icon=ft.Icons.CHECK_CIRCLE_ROUNDED,
        )

        filters = ["All", "Open", "In Progress", "Resolved"]
        filter_chips = []
        for f in filters:
            is_sel = (self.status_filter == f)
            chip = ft.Container(
                content=ft.Text(f, size=TEXT_SM, color=ft.Colors.WHITE if is_sel else colors["text_muted"], weight=ft.FontWeight.BOLD if is_sel else ft.FontWeight.NORMAL),
                padding=ft.Padding.symmetric(horizontal=10, vertical=4),
                border_radius=6,
                bgcolor=ft.Colors.INDIGO_600 if is_sel else colors["surface_alt"],
                ink=True,
                on_click=lambda _, val=f: self._set_filter(val),
            )
            filter_chips.append(chip)

        return ft.Column([
            ft.Row([
                ft.Row(filter_chips, spacing=6),
                ft.Container(expand=True),
                ft.FilledButton(
                    content=ft.Row([ft.Icon(ft.Icons.ADD_ROUNDED, size=14), ft.Text("Create Work Order", size=TEXT_SM)], spacing=4),
                    style=ft.ButtonStyle(bgcolor=ft.Colors.INDIGO_600, shape=ft.RoundedRectangleBorder(radius=6)),
                    on_click=lambda _: self._open_add_work_order_dialog(),
                ),
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            table,
        ], spacing=10)

    def _set_filter(self, val: str):
        self.status_filter = val
        self.load_data()

    def _change_status(self, tid: str, new_st: str):
        ok, msg = update_work_order_status(tid, new_st, actor=self.user)
        self.app_page.snack_bar = ft.SnackBar(ft.Text(msg), bgcolor=ft.Colors.GREEN_600 if ok else ft.Colors.RED_600)
        self.app_page.snack_bar.open = True
        self.load_data()

    def _open_add_work_order_dialog(self):
        facility_in = ft.TextField(label="Facility Asset (e.g. Block A Water Geyser)", border_radius=8, dense=True)
        issue_in = ft.TextField(label="Defect / Breakdown Details", multiline=True, min_lines=2, border_radius=8)
        cat_in = ft.Dropdown(
            label="Discipline / Category",
            value="Electrical",
            options=[ft.dropdown.Option("Electrical"), ft.dropdown.Option("Plumbing"), ft.dropdown.Option("Carpentry"), ft.dropdown.Option("HVAC"), ft.dropdown.Option("Civil")],
            border_radius=8,
            dense=True,
        )
        prio_in = ft.Dropdown(
            label="Urgency / Priority",
            value="Medium",
            options=[ft.dropdown.Option("Low"), ft.dropdown.Option("Medium"), ft.dropdown.Option("High"), ft.dropdown.Option("Emergency")],
            border_radius=8,
            dense=True,
        )

        tech_opts = [ft.dropdown.Option(key=str(t["id"]), text=f"{t['name']} ({t['trade']})") for t in self.technicians]
        tech_in = ft.Dropdown(label="Assign Technician", options=tech_opts, value=tech_opts[0].key if tech_opts else None, border_radius=8, dense=True)
        est_cost_in = ft.TextField(label="Estimated Budget (₹)", value="1500", border_radius=8, dense=True)
        date_in = ft.TextField(label="Target Completion Date", value=datetime.now().strftime("%Y-%m-%d"), border_radius=8, dense=True)
        attach_date_picker(date_in, self.app_page)

        def save_order(_):
            tid = int(tech_in.value) if tech_in.value else None
            cost = float(est_cost_in.value or 0.0)
            ok, msg = create_work_order(facility_in.value, issue_in.value, cat_in.value, prio_in.value, tid, cost, date_in.value, actor=self.user)
            dlg.open = False
            self.app_page.snack_bar = ft.SnackBar(ft.Text(msg), bgcolor=ft.Colors.GREEN_600 if ok else ft.Colors.RED_600)
            self.app_page.snack_bar.open = True
            self.load_data()

        dlg = ft.AlertDialog(
            title=ft.Row([ft.Icon(ft.Icons.BUILD_ROUNDED, color=ft.Colors.INDIGO_600), ft.Text("Create Maintenance Work Order", size=TEXT_LG, weight=ft.FontWeight.BOLD)]),
            content=ft.Container(
                content=ft.Column([facility_in, issue_in, ft.Row([cat_in, prio_in]), tech_in, ft.Row([est_cost_in, date_in])], spacing=10, tight=True),
                width=450,
            ),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dialog(dlg)),
                ft.FilledButton("Dispatch Work Order", bgcolor=ft.Colors.INDIGO_600, on_click=save_order),
            ],
        )
        self._open_dialog(dlg)

    def _build_technicians_view(self, colors: dict) -> ft.Control:
        columns = [
            {"title": "ID", "weight": 6},
            {"title": "TECHNICIAN NAME", "weight": 26},
            {"title": "TRADE / SPECIALIZATION", "weight": 24},
            {"title": "DIRECT PHONE", "weight": 22},
            {"title": "AVAILABILITY", "weight": 14},
            {"title": "TOGGLE STATUS", "weight": 14, "alignment": ft.Alignment.CENTER},
        ]
        rows = []
        for t in self.technicians:
            avail = t.get("availability_status", "Available")
            badge = build_status_badge(avail, "success" if avail == "Available" else "warning", colors)
            new_st = "On Duty" if avail == "Available" else "Available"
            toggle_btn = ft.OutlinedButton(
                content=ft.Text("Mark Busy" if avail == "Available" else "Mark Free", size=TEXT_XS),
                on_click=lambda _, tid=t["id"], nst=new_st: self._toggle_tech(tid, nst),
            )
            rows.append([
                ft.Text(f"#{t['id']}", size=TEXT_SM, weight=ft.FontWeight.BOLD),
                ft.Text(t["name"], size=TEXT_MD, weight=ft.FontWeight.BOLD),
                ft.Text(t["trade"], size=TEXT_SM),
                ft.Row([ft.Icon(ft.Icons.PHONE_ROUNDED, size=13, color=ft.Colors.GREEN_600), ft.Text(t["phone"], size=TEXT_SM)], spacing=4),
                badge,
                toggle_btn,
            ])
        table = build_responsive_table(
            columns=columns,
            rows=rows,
            colors=colors,
            empty_message="No technicians registered.",
        )
        return ft.Column([
            ft.Row([
                ft.Text("On-Call Technical Staff & Tradesmen", size=TEXT_LG, weight=ft.FontWeight.BOLD),
                ft.Container(expand=True),
                ft.FilledButton(
                    content=ft.Row([ft.Icon(ft.Icons.PERSON_ADD_ROUNDED, size=14), ft.Text("Register Technician", size=TEXT_SM)], spacing=4),
                    style=ft.ButtonStyle(bgcolor=ft.Colors.INDIGO_600, shape=ft.RoundedRectangleBorder(radius=6)),
                    on_click=lambda _: self._open_add_tech_dialog(),
                ),
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            table,
        ], spacing=10)

    def _toggle_tech(self, tid: int, nst: str):
        ok, msg = toggle_technician_availability(tid, nst, actor=self.user)
        self.app_page.snack_bar = ft.SnackBar(ft.Text(msg), bgcolor=ft.Colors.GREEN_600 if ok else ft.Colors.RED_600)
        self.app_page.snack_bar.open = True
        self.load_data()

    def _open_add_tech_dialog(self):
        name_in = ft.TextField(label="Full Name", border_radius=8, dense=True)
        trade_in = ft.Dropdown(
            label="Trade Specialization",
            value="Electrician",
            options=[ft.dropdown.Option("Electrician"), ft.dropdown.Option("Plumber"), ft.dropdown.Option("Carpenter"), ft.dropdown.Option("HVAC Technician"), ft.dropdown.Option("Mason")],
            border_radius=8,
            dense=True,
        )
        phone_in = ft.TextField(label="Phone Number", border_radius=8, dense=True)

        def save_tech(_):
            ok, msg = add_technician(name_in.value, trade_in.value, phone_in.value, actor=self.user)
            dlg.open = False
            self.app_page.snack_bar = ft.SnackBar(ft.Text(msg), bgcolor=ft.Colors.GREEN_600 if ok else ft.Colors.RED_600)
            self.app_page.snack_bar.open = True
            self.load_data()

        dlg = ft.AlertDialog(
            title=ft.Row([ft.Icon(ft.Icons.ENGINEERING_ROUNDED, color=ft.Colors.INDIGO_600), ft.Text("Register New Technician", size=TEXT_LG, weight=ft.FontWeight.BOLD)]),
            content=ft.Container(
                content=ft.Column([name_in, trade_in, phone_in], spacing=10, tight=True),
                width=380,
            ),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dialog(dlg)),
                ft.FilledButton("Register", bgcolor=ft.Colors.INDIGO_600, on_click=save_tech),
            ],
        )
        self._open_dialog(dlg)

    def _build_preventive_view(self, colors: dict) -> ft.Control:
        schedules = get_preventive_maintenance_calendar(actor=self.user)
        columns = [
            {"title": "PREVENTIVE ASSET TASK", "weight": 30},
            {"title": "FREQUENCY & SLA", "weight": 26},
            {"title": "NEXT DUE", "weight": 14},
            {"title": "ASSIGNED TO", "weight": 18},
            {"title": "STATUS", "weight": 12},
        ]
        rows = []
        for s in schedules:
            st = s.get("status", "Scheduled")
            badge = build_status_badge(st, "success" if st == "Completed" else ("warning" if "Pending" in st else "info"), colors)
            rows.append([
                ft.Text(s.get("asset", ""), size=TEXT_MD, weight=ft.FontWeight.BOLD),
                ft.Text(f"{s.get('frequency', '')} • SLA: {s.get('sla', '48 Hours')}", size=TEXT_SM),
                ft.Text(s.get("next_due", ""), size=TEXT_SM),
                ft.Text(s.get("assigned_to", ""), size=TEXT_SM),
                badge,
            ])
        table = build_responsive_table(
            columns=columns,
            rows=rows,
            colors=colors,
            empty_message="No preventive maintenance schedules.",
        )

        warranty = get_equipment_warranty_and_sla_tracking(actor=self.user)
        warranty_rows = [
            [
                ft.Text(w.get("asset", ""), size=TEXT_MD, weight=ft.FontWeight.BOLD),
                ft.Text(w.get("vendor", ""), size=TEXT_SM),
                ft.Text(w.get("warranty_expiry", ""), size=TEXT_SM),
                build_status_badge(w.get("status", "Active"), "success", colors),
            ]
            for w in warranty.get("warranty_assets", [])
        ]
        warranty_table = build_responsive_table(
            columns=[
                {"title": "CRITICAL HOSTEL ASSET", "weight": 34},
                {"title": "VENDOR / PARTNER", "weight": 24},
                {"title": "WARRANTY EXPIRY", "weight": 18},
                {"title": "COVERAGE STATUS", "weight": 24},
            ],
            rows=warranty_rows,
            colors=colors,
            empty_message="No warrantied assets tracked.",
        )

        return ft.Column([
            ft.Row([
                ft.Text("Preventive Maintenance Calendar & SLA Metrics", size=TEXT_LG, weight=ft.FontWeight.BOLD),
                ft.Container(expand=True),
                ft.Text(
                    f"SLA Rate: {warranty.get('sla_compliance_rate_pct', 0):.1f}% • Avg Cost: ₹{warranty.get('average_repair_cost', 0):,.0f}",
                    size=TEXT_SM, weight=ft.FontWeight.BOLD, color=ft.Colors.TEAL_600,
                ),
            ]),
            table,
            ft.Text("Equipment Manufacturer Warranty & AMC Tracker", size=TEXT_LG, weight=ft.FontWeight.BOLD),
            warranty_table,
        ], spacing=10)

    def _build_costs_view(self, colors: dict) -> ft.Control:
        columns = [
            {"title": "DISCIPLINE / CATEGORY", "weight": 35},
            {"title": "WORK ORDERS LOGGED", "weight": 25},
            {"title": "CUMULATIVE EXPENDITURE", "weight": 40},
        ]
        rows = []
        for cat in self.cost_breakdown:
            rows.append([
                ft.Text(cat["category"], size=TEXT_MD, weight=ft.FontWeight.BOLD),
                ft.Text(f"{cat['count']} Work Orders", size=TEXT_SM),
                ft.Text(f"₹{cat['total_cost']:,.0f}", size=TEXT_MD, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_600),
            ])
        table = build_responsive_table(
            columns=columns,
            rows=rows,
            colors=colors,
            empty_message="No maintenance expenditure recorded yet.",
        )
        return ft.Column([
            ft.Row([
                ft.Text("Department-wise Maintenance Expenditure Analysis", size=TEXT_LG, weight=ft.FontWeight.BOLD),
            ]),
            table,
        ], spacing=10)

    def _open_spare_parts_dialog(self, wo: dict):
        inv_items = get_inventory_items()
        opts = [
            ft.dropdown.Option(str(it["id"]), f"{it['item_name']} ({it.get('quantity_on_hand', 0)} {it.get('unit', 'pcs')})")
            for it in inv_items
        ]
        if not opts:
            sb = ft.SnackBar(ft.Text("No inventory items available in Store."), bgcolor=ft.Colors.RED_600)
            if hasattr(self.app_page, "show_dialog"):
                self.app_page.show_dialog(sb)
            return

        item_dd = ft.Dropdown(label="Select Spare Part / Material", value=opts[0].key, options=opts, dense=True)
        qty_f = ft.TextField(label="Quantity Required", value="1", keyboard_type=ft.KeyboardType.NUMBER, dense=True)
        notes_f = ft.TextField(label="Usage / Repair Notes", value=f"Repair for {wo.get('facility_name', '')}", dense=True)

        def _submit(_):
            try:
                iid = int(item_dd.value)
                qty = float(qty_f.value or 1)
            except (TypeError, ValueError):
                return
            ok, msg = request_spare_parts(wo.get("id", 0), iid, qty, (notes_f.value or "").strip(), actor=self.user)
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
            title=ft.Text(f"Request Spare Parts for {wo.get('ticket_id', '')}", size=TEXT_LG, weight=ft.FontWeight.BOLD),
            content=ft.Container(ft.Column([item_dd, qty_f, notes_f], spacing=8, tight=True), width=400),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dialog(dlg)),
                ft.FilledButton("Issue from Store", bgcolor=ft.Colors.TEAL_700, color=ft.Colors.WHITE, on_click=_submit),
            ],
        )
        self._open_dialog(dlg)
