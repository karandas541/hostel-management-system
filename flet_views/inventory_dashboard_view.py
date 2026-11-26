"""Inventory & Central Store Operations Dashboard.
Oversees general hostel assets, stationary, furniture, electrical supplies, cleaning chemicals,
purchase orders, vendor directory, and stock issuance logs.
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
from services.inventory_service import (
    get_inventory_stats,
    get_inventory_items,
    add_inventory_item,
    update_item_stock,
    get_inventory_transactions,
    get_purchase_orders,
    create_purchase_order,
    update_po_status,
    get_vendors_list,
    get_inventory_categories,
    record_goods_received_note,
    get_goods_received_notes,
    record_damaged_goods,
    get_damaged_goods_register,
    issue_department_stock,
    get_automatic_reorder_suggestions,
    get_monthly_inventory_valuation,
)


class InventoryDashboardSubView(ft.Column):
    """Full-featured Central Store & Inventory Dashboard."""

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
        self.category_filter = "All"
        self.search_query = ""

        self.stats = {}
        self.items = []
        self.categories = []
        self.vendors = []
        self.purchase_orders = []
        self.transactions = []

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
            self.stats = get_inventory_stats(actor=self.user)
            self.items = get_inventory_items(category_filter=self.category_filter, search_query=self.search_query, actor=self.user)
            self.categories = get_inventory_categories(actor=self.user)
            self.vendors = get_vendors_list(actor=self.user)
            self.purchase_orders = get_purchase_orders(actor=self.user)
            self.transactions = get_inventory_transactions(actor=self.user)

            self._build_kpi_cards(colors)
            self._render_tab_bar(colors)
            self._render_active_tab(colors)
            self._safe_update()
        except Exception as e:
            self.tab_content_area.content = ft.Text(f"Error loading inventory desk: {e}", color=ft.Colors.RED_400)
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
                                content=ft.Icon(ft.Icons.INVENTORY_2_ROUNDED, size=24, color=ft.Colors.WHITE),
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
                                            ft.Text("Central Store & General Inventory", size=TEXT_XL, weight=ft.FontWeight.BOLD),
                                            build_status_badge("STORE & ASSET OPS", "info", colors),
                                        ],
                                        spacing=8,
                                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                    ),
                                    ft.Text(
                                        f"Store Manager: {self.user.get('full_name', 'Manish Rawat')} · Assets · Purchase Orders · Stock Issuance · Vendors",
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
                                    ft.Icon(ft.Icons.ADD_SHOPPING_CART_ROUNDED, size=15, color=ft.Colors.WHITE),
                                    ft.Text("Add New Item", size=TEXT_SM, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                                ], spacing=4),
                                style=ft.ButtonStyle(bgcolor=ft.Colors.INDIGO_600, shape=ft.RoundedRectangleBorder(radius=8), padding=ft.Padding.symmetric(horizontal=12, vertical=8)),
                                on_click=lambda _: self._open_add_item_dialog(),
                            ),
                            ft.IconButton(
                                icon=ft.Icons.DARK_MODE_ROUNDED if not is_dark else ft.Icons.LIGHT_MODE_ROUNDED,
                                tooltip="Toggle Theme",
                                icon_size=18,
                                on_click=lambda _: self.toggle_theme_fn() if self.toggle_theme_fn else None,
                            ),
                            ft.IconButton(
                                icon=ft.Icons.REFRESH_ROUNDED,
                                tooltip="Refresh Store",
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
            ("Tracked Stock Items", f"{s.get('total_items', 0)} SKUs", "General hostel inventory", ft.Icons.CATEGORY_ROUNDED, ft.Colors.BLUE_600),
            ("Low Stock Alerts", f"{s.get('low_stock', 0)} Items", "Below safety threshold", ft.Icons.WARNING_AMBER_ROUNDED, ft.Colors.RED_500 if s.get('low_stock', 0) > 0 else ft.Colors.GREEN_600),
            ("Total Stock Valuation", f"₹{s.get('total_valuation', 0):,.0f}", "Current inventory asset worth", ft.Icons.ACCOUNT_BALANCE_ROUNDED, ft.Colors.TEAL_600),
            ("Active Purchase Orders", f"{s.get('pending_pos', 0)} POs", "Awaiting fulfillment", ft.Icons.SHOPPING_BAG_ROUNDED, ft.Colors.AMBER_600 if s.get('pending_pos', 0) > 0 else ft.Colors.GREEN_600),
            ("Approved Vendors", f"{s.get('active_vendors', 0)} Partners", "Electrical, sanitary, stationery", ft.Icons.STOREFRONT_ROUNDED, ft.Colors.PURPLE_600),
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
            ("📦 Central Store Inventory", 0),
            ("🛒 Purchase Orders & Procurement", 1),
            ("🏢 Approved Vendor Directory", 2),
            ("🔄 Stock Movement & Issuance", 3),
            ("⚠️ Low-Stock Reorder Desk", 4),
            ("📑 GRN, Valuation & Damaged", 5),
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
            self.tab_content_area.content = self._build_inventory_view(colors)
        elif self.selected_tab_idx == 1:
            self.tab_content_area.content = self._build_po_view(colors)
        elif self.selected_tab_idx == 2:
            self.tab_content_area.content = self._build_vendors_view(colors)
        elif self.selected_tab_idx == 3:
            self.tab_content_area.content = self._build_transactions_view(colors)
        elif self.selected_tab_idx == 4:
            self.tab_content_area.content = self._build_low_stock_view(colors)
        elif self.selected_tab_idx == 5:
            self.tab_content_area.content = self._build_grn_valuation_view(colors)

    def _build_inventory_view(self, colors: dict) -> ft.Control:
        columns = [
            {"title": "ITEM CODE", "weight": 12},
            {"title": "ITEM NAME & CATEGORY", "weight": 24},
            {"title": "STOCK ON HAND", "weight": 14},
            {"title": "MIN SAFETY", "weight": 12},
            {"title": "UNIT RATE", "weight": 12},
            {"title": "TOTAL VALUE", "weight": 14},
            {"title": "ACTION", "weight": 12, "alignment": ft.Alignment.CENTER},
        ]
        rows = []
        for it in self.items:
            qty = it.get("quantity_on_hand", 0)
            min_th = it.get("min_threshold", 5)
            is_low = (qty <= min_th)
            val = qty * float(it.get("unit_cost") or 0.0)

            issue_btn = ft.OutlinedButton(
                content=ft.Text("Issue", size=TEXT_XS),
                on_click=lambda _, item=it: self._open_issue_dialog(item),
            )

            rows.append([
                ft.Text(it["item_code"], size=TEXT_SM, weight=ft.FontWeight.BOLD),
                ft.Column([
                    ft.Text(it["item_name"], size=TEXT_MD, weight=ft.FontWeight.BOLD),
                    ft.Text(f"{it.get('category_name') or 'General'} · Loc: {it.get('location') or 'Store'}", size=TEXT_XS, color=colors["text_muted"]),
                ], spacing=1),
                ft.Text(f"{qty} {it.get('unit', 'units')}", size=TEXT_MD, weight=ft.FontWeight.BOLD, color=ft.Colors.RED_500 if is_low else ft.Colors.GREEN_600),
                ft.Text(f"{min_th} {it.get('unit', 'units')}", size=TEXT_SM),
                ft.Text(f"₹{it.get('unit_cost', 0):,.0f}", size=TEXT_SM),
                ft.Text(f"₹{val:,.0f}", size=TEXT_MD, weight=ft.FontWeight.BOLD, color=ft.Colors.TEAL_600),
                issue_btn,
            ])
        table = build_responsive_table(
            columns=columns,
            rows=rows,
            colors=colors,
            empty_message="No store items found.",
        )

        cat_names = ["All"] + [c.get("category_name") or c.get("name", "") for c in self.categories]
        cat_chips = []
        for cn in cat_names:
            is_sel = (self.category_filter == cn)
            chip = ft.Container(
                content=ft.Text(cn, size=TEXT_SM, color=ft.Colors.WHITE if is_sel else colors["text_muted"], weight=ft.FontWeight.BOLD if is_sel else ft.FontWeight.NORMAL),
                padding=ft.Padding.symmetric(horizontal=10, vertical=4),
                border_radius=6,
                bgcolor=ft.Colors.INDIGO_600 if is_sel else colors["surface_alt"],
                ink=True,
                on_click=lambda _, val=cn: self._set_cat_filter(val),
            )
            cat_chips.append(chip)

        return ft.Column([
            ft.Row([
                ft.Row(cat_chips, spacing=6, scroll=ft.ScrollMode.AUTO),
                ft.Container(expand=True),
                ft.FilledButton(
                    content=ft.Row([ft.Icon(ft.Icons.ADD_ROUNDED, size=14), ft.Text("Add SKU Item", size=TEXT_SM)], spacing=4),
                    style=ft.ButtonStyle(bgcolor=ft.Colors.INDIGO_600, shape=ft.RoundedRectangleBorder(radius=6)),
                    on_click=lambda _: self._open_add_item_dialog(),
                ),
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            table,
        ], spacing=10)

    def _set_cat_filter(self, val: str):
        self.category_filter = val
        self.load_data()

    def _open_issue_dialog(self, item: dict):
        qty_in = ft.TextField(label="Quantity to Issue", value="1", border_radius=8, dense=True)
        staff_in = ft.TextField(label="Issued To (Staff Member Name)", border_radius=8, dense=True)
        dept_in = ft.TextField(label="Department / Area", value="Housekeeping", border_radius=8, dense=True)
        notes_in = ft.TextField(label="Purpose / Work Order Ref", border_radius=8, dense=True)

        def save_issue(_):
            q = int(qty_in.value or 1)
            ok, msg = update_item_stock(item["id"], q, transaction_type="Issue", issued_to_name=staff_in.value, department=dept_in.value, notes=notes_in.value, actor=self.user)
            self._close_dialog(dlg)
            self.app_page.snack_bar = ft.SnackBar(ft.Text(msg), bgcolor=ft.Colors.GREEN_600 if ok else ft.Colors.RED_600)
            self.app_page.snack_bar.open = True
            self.load_data()

        dlg = ft.AlertDialog(
            title=ft.Row([ft.Icon(ft.Icons.OUTBOX_ROUNDED, color=ft.Colors.INDIGO_600), ft.Text(f"Issue Stock: {item['item_name']}", size=TEXT_LG, weight=ft.FontWeight.BOLD)]),
            content=ft.Container(
                content=ft.Column([qty_in, staff_in, dept_in, notes_in], spacing=10, tight=True),
                width=400,
            ),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dialog(dlg)),
                ft.FilledButton("Confirm Issuance", bgcolor=ft.Colors.INDIGO_600, on_click=save_issue),
            ],
        )
        self._open_dialog(dlg)

    def _open_add_item_dialog(self):
        code_in = ft.TextField(label="Unique Item Code (e.g. ELEC-005)", border_radius=8, dense=True)
        name_in = ft.TextField(label="Item Full Name (e.g. 15W LED Tube Light)", border_radius=8, dense=True)
        cat_opts = [ft.dropdown.Option(key=str(c["id"]), text=c.get("category_name") or c.get("name", "")) for c in self.categories]
        cat_in = ft.Dropdown(label="Category", options=cat_opts, value=cat_opts[0].key if cat_opts else "1", border_radius=8, dense=True)
        unit_in = ft.TextField(label="Unit of Measurement (e.g. Nos, Meters, Pack)", value="Nos", border_radius=8, dense=True)
        qty_in = ft.TextField(label="Initial Quantity on Hand", value="10", border_radius=8, dense=True)
        min_in = ft.TextField(label="Minimum Safety Threshold", value="5", border_radius=8, dense=True)
        cost_in = ft.TextField(label="Unit Purchase Cost (₹)", value="150", border_radius=8, dense=True)
        loc_in = ft.TextField(label="Storage Bin / Location", value="Store Shelf B-2", border_radius=8, dense=True)

        def save_item(_):
            cid = int(cat_in.value or 1)
            q = int(qty_in.value or 0)
            m = int(min_in.value or 0)
            c = float(cost_in.value or 0.0)
            ok, msg = add_inventory_item(code_in.value, name_in.value, cid, unit_in.value, q, m, c, loc_in.value, actor=self.user)
            self._close_dialog(dlg)
            self.app_page.snack_bar = ft.SnackBar(ft.Text(msg), bgcolor=ft.Colors.GREEN_600 if ok else ft.Colors.RED_600)
            self.app_page.snack_bar.open = True
            self.load_data()

        dlg = ft.AlertDialog(
            title=ft.Row([ft.Icon(ft.Icons.ADD_BOX_ROUNDED, color=ft.Colors.INDIGO_600), ft.Text("Add Inventory SKU Item", size=TEXT_LG, weight=ft.FontWeight.BOLD)]),
            content=ft.Container(
                content=ft.Column([code_in, name_in, ft.Row([cat_in, unit_in]), ft.Row([qty_in, min_in]), ft.Row([cost_in, loc_in])], spacing=10, tight=True),
                width=450,
            ),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dialog(dlg)),
                ft.FilledButton("Add SKU", bgcolor=ft.Colors.INDIGO_600, on_click=save_item),
            ],
        )
        self._open_dialog(dlg)

    def _build_po_view(self, colors: dict) -> ft.Control:
        columns = [
            {"title": "PO NUMBER", "weight": 14},
            {"title": "VENDOR PARTNER", "weight": 24},
            {"title": "ORDER DATE", "weight": 16},
            {"title": "DELIVERY DUE", "weight": 16},
            {"title": "PO AMOUNT", "weight": 16},
            {"title": "STATUS", "weight": 14},
        ]
        rows = []
        for po in self.purchase_orders:
            st = po.get("status", "Issued")
            badge = build_status_badge(st, "success" if st == "Received" else ("warning" if st == "Pending Approval" else "info"), colors)
            rows.append([
                ft.Text(po["po_number"], size=TEXT_SM, weight=ft.FontWeight.BOLD),
                ft.Column([
                    ft.Text(po.get("vendor_name") or "Vendor Partner", size=TEXT_MD, weight=ft.FontWeight.BOLD),
                    ft.Text(f"Call: {po.get('vendor_phone') or '—'}", size=TEXT_XS, color=colors["text_muted"]),
                ], spacing=1),
                ft.Text(po.get("order_date") or "—", size=TEXT_SM),
                ft.Text(po.get("delivery_expected_date") or "—", size=TEXT_SM),
                ft.Text(f"₹{po.get('total_amount', 0):,.0f}", size=TEXT_MD, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_600),
                badge,
            ])
        table = build_responsive_table(
            columns=columns,
            rows=rows,
            colors=colors,
            empty_message="No purchase orders logged.",
        )
        return ft.Column([
            ft.Row([
                ft.Text("Purchase Orders & Institutional Procurement", size=TEXT_LG, weight=ft.FontWeight.BOLD),
                ft.Container(expand=True),
                ft.FilledButton(
                    content=ft.Row([ft.Icon(ft.Icons.NOTE_ADD_ROUNDED, size=14), ft.Text("Create Purchase Order", size=TEXT_SM)], spacing=4),
                    style=ft.ButtonStyle(bgcolor=ft.Colors.INDIGO_600, shape=ft.RoundedRectangleBorder(radius=6)),
                    on_click=lambda _: self._open_create_po_dialog(),
                ),
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            table,
        ], spacing=10)

    def _open_create_po_dialog(self):
        ponum = ft.TextField(label="PO Reference Number", value=f"PO-{datetime.now().strftime('%y%m%d%H%M')}", border_radius=8, dense=True)
        vopts = [ft.dropdown.Option(key=str(v["id"]), text=v["vendor_name"]) for v in self.vendors]
        vin = ft.Dropdown(label="Vendor Partner", options=vopts, value=vopts[0].key if vopts else "1", border_radius=8, dense=True)
        date_in = ft.TextField(label="Expected Delivery Date", value=(datetime.now()).strftime("%Y-%m-%d"), border_radius=8, dense=True)
        attach_date_picker(date_in, self.app_page)
        amt_in = ft.TextField(label="Total Estimated Order Amount (₹)", value="12500", border_radius=8, dense=True)
        notes_in = ft.TextField(label="Procurement Items / Notes", multiline=True, min_lines=2, border_radius=8)

        def save_po(_):
            vid = int(vin.value or 1)
            amt = float(amt_in.value or 0.0)
            ok, msg = create_purchase_order(ponum.value, vid, date_in.value, amt, notes_in.value, actor=self.user)
            dlg.open = False
            self.app_page.snack_bar = ft.SnackBar(ft.Text(msg), bgcolor=ft.Colors.GREEN_600 if ok else ft.Colors.RED_600)
            self.app_page.snack_bar.open = True
            self.load_data()

        dlg = ft.AlertDialog(
            title=ft.Row([ft.Icon(ft.Icons.SHOPPING_BAG_ROUNDED, color=ft.Colors.INDIGO_600), ft.Text("Create Purchase Order", size=TEXT_LG, weight=ft.FontWeight.BOLD)]),
            content=ft.Container(
                content=ft.Column([ponum, vin, date_in, amt_in, notes_in], spacing=10, tight=True),
                width=420,
            ),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dialog(dlg)),
                ft.FilledButton("Submit PO", bgcolor=ft.Colors.INDIGO_600, on_click=save_po),
            ],
        )
        self._open_dialog(dlg)

    def _build_vendors_view(self, colors: dict) -> ft.Control:
        columns = [
            {"title": "VENDOR BUSINESS NAME", "weight": 28},
            {"title": "CATEGORY", "weight": 18},
            {"title": "CONTACT PERSON", "weight": 20},
            {"title": "PHONE & EMAIL", "weight": 22},
            {"title": "STATUS", "weight": 12},
        ]
        rows = []
        for v in self.vendors:
            badge = build_status_badge("Active Partner", "success", colors)
            rows.append([
                ft.Text(v["vendor_name"], size=TEXT_MD, weight=ft.FontWeight.BOLD),
                ft.Text(v.get("category") or "General Supplies", size=TEXT_SM),
                ft.Text(v.get("contact_person") or "Official Representative", size=TEXT_SM),
                ft.Column([
                    ft.Text(v.get("phone") or "—", size=TEXT_SM, weight=ft.FontWeight.W_500),
                    ft.Text(v.get("email") or "—", size=TEXT_XS, color=colors["text_muted"]),
                ], spacing=1),
                badge,
            ])
        table = build_responsive_table(
            columns=columns,
            rows=rows,
            colors=colors,
            empty_message="No registered vendors.",
        )
        return ft.Column([
            ft.Row([
                ft.Text("Approved Campus Supplier & Vendor Directory", size=TEXT_LG, weight=ft.FontWeight.BOLD),
            ]),
            table,
        ], spacing=10)

    def _build_transactions_view(self, colors: dict) -> ft.Control:
        columns = [
            {"title": "DATE & TIME", "weight": 20},
            {"title": "ITEM NAME", "weight": 24},
            {"title": "MOVEMENT TYPE", "weight": 16},
            {"title": "QUANTITY", "weight": 14},
            {"title": "ISSUED TO / RECIPIENT", "weight": 26},
        ]
        rows = []
        for t in self.transactions:
            badge = build_status_badge(t.get("transaction_type", "Issue"), "warning" if t.get("transaction_type") == "Issue" else "success", colors)
            rows.append([
                ft.Text(t["transaction_date"][:16], size=TEXT_SM),
                ft.Text(t["item_name"], size=TEXT_MD, weight=ft.FontWeight.BOLD),
                badge,
                ft.Text(f"{t['quantity']} {t.get('unit', '')}", size=TEXT_MD, weight=ft.FontWeight.BOLD),
                ft.Text(f"{t.get('issued_to_name') or 'Staff'} ({t.get('department') or 'General'})", size=TEXT_SM),
            ])
        table = build_responsive_table(
            columns=columns,
            rows=rows,
            colors=colors,
            empty_message="No stock movement transactions logged.",
        )
        return ft.Column([
            ft.Row([
                ft.Text("Store Material Issuance & Restock Audit Trail", size=TEXT_LG, weight=ft.FontWeight.BOLD),
            ]),
            table,
        ], spacing=10)

    def _build_low_stock_view(self, colors: dict) -> ft.Control:
        low_items = [it for it in self.items if it.get("quantity_on_hand", 0) <= it.get("min_threshold", 5)]
        columns = [
            {"title": "ITEM CODE", "weight": 14},
            {"title": "ITEM NAME", "weight": 30},
            {"title": "CURRENT STOCK", "weight": 18},
            {"title": "MIN THRESHOLD", "weight": 18},
            {"title": "DEFICIT / SHORTFALL", "weight": 20},
        ]
        rows = []
        for it in low_items:
            qty = it.get("quantity_on_hand", 0)
            min_th = it.get("min_threshold", 5)
            shortfall = max(0, min_th - qty)
            rows.append([
                ft.Text(it["item_code"], size=TEXT_SM, weight=ft.FontWeight.BOLD),
                ft.Text(it["item_name"], size=TEXT_MD, weight=ft.FontWeight.BOLD),
                ft.Text(f"{qty} {it.get('unit', '')}", size=TEXT_MD, weight=ft.FontWeight.BOLD, color=ft.Colors.RED_500),
                ft.Text(f"{min_th} {it.get('unit', '')}", size=TEXT_SM),
                build_status_badge(f"Short by {shortfall} {it.get('unit', '')}", "danger", colors),
            ])
        table = build_responsive_table(
            columns=columns,
            rows=rows,
            colors=colors,
            empty_message="All inventory items are above safety thresholds.",
            empty_icon=ft.Icons.CHECK_CIRCLE_ROUNDED,
        )
        return ft.Column([
            ft.Row([
                ft.Text("Critical Low-Stock Reorder Desk", size=TEXT_LG, weight=ft.FontWeight.BOLD),
            ]),
            table,
        ], spacing=10)

    def _build_grn_valuation_view(self, colors: dict) -> ft.Control:
        valuation = get_monthly_inventory_valuation(actor=self.user)
        reorders = get_automatic_reorder_suggestions(actor=self.user)
        grns = get_goods_received_notes(actor=self.user)
        damaged = get_damaged_goods_register(actor=self.user)

        val_chips = [
            ft.Container(
                content=ft.Column([
                    ft.Text(c.get("category", "General"), size=TEXT_XS, color=colors["text_muted"]),
                    ft.Text(f"₹{float(c.get('value', 0)):,.0f} ({c.get('item_count', 0)} items)", size=TEXT_MD, weight=ft.FontWeight.BOLD),
                ], spacing=2),
                padding=10,
                border_radius=8,
                bgcolor=colors["surface_alt"],
                border=ft.Border.all(1, colors["border"]),
            )
            for c in valuation.get("categories", [])
        ]

        reorder_rows = [
            [
                ft.Text(f"{r.get('item_name', '')} ({r.get('item_code', '')})", size=TEXT_MD, weight=ft.FontWeight.BOLD),
                ft.Text(f"{r.get('current_stock', 0)} / min {r.get('min_threshold', 0)} {r.get('unit', '')}", size=TEXT_SM),
                ft.Text(f"+{r.get('suggested_reorder_qty', 0)} {r.get('unit', '')}", size=TEXT_SM, weight=ft.FontWeight.BOLD, color=ft.Colors.INDIGO_600),
                ft.Text(f"₹{float(r.get('estimated_order_cost', 0)):,.0f} ({r.get('preferred_vendor', '')})", size=TEXT_SM),
            ]
            for r in reorders[:8]
        ]
        reorder_table = build_responsive_table(
            columns=[
                {"title": "LOW-STOCK ITEM", "weight": 28},
                {"title": "ON HAND / MIN", "weight": 22},
                {"title": "SUGGESTED REORDER", "weight": 20},
                {"title": "EST. COST & VENDOR", "weight": 30},
            ],
            rows=reorder_rows,
            colors=colors,
            empty_message="All items above reorder threshold.",
        )

        grn_rows = [
            [
                ft.Text(g.get("grn_number", ""), size=TEXT_SM, weight=ft.FontWeight.BOLD),
                ft.Text(f"PO #{g.get('po_id', '')} • {g.get('vendor_name', '')}", size=TEXT_SM),
                ft.Text(f"{g.get('total_items', 0)} Units", size=TEXT_SM),
                ft.Text(g.get("received_date", ""), size=TEXT_SM),
                build_status_badge(g.get("status", "Verified"), "success", colors),
            ]
            for g in grns[:8]
        ]
        grn_table = build_responsive_table(
            columns=[
                {"title": "GRN #", "weight": 18},
                {"title": "PO & VENDOR", "weight": 30},
                {"title": "QTY RECEIVED", "weight": 16},
                {"title": "DATE", "weight": 18},
                {"title": "STATUS", "weight": 18},
            ],
            rows=grn_rows,
            colors=colors,
            empty_message="No Goods Received Notes logged yet.",
        )

        dmg_rows = [
            [
                ft.Text(f"{d.get('item_name', '')} ({d.get('item_code', '')})", size=TEXT_MD, weight=ft.FontWeight.BOLD),
                ft.Text(str(d.get("quantity", 0)), size=TEXT_SM),
                ft.Text(f"₹{float(d.get('estimated_loss', 0)):,.0f}", size=TEXT_SM, color=ft.Colors.RED_600),
                ft.Text(d.get("reason", ""), size=TEXT_SM),
            ]
            for d in damaged[:8]
        ]
        dmg_table = build_responsive_table(
            columns=[
                {"title": "DAMAGED ITEM", "weight": 28},
                {"title": "QTY", "weight": 12},
                {"title": "LOSS VALUE", "weight": 18},
                {"title": "WRITE-OFF REASON", "weight": 42},
            ],
            rows=dmg_rows,
            colors=colors,
            empty_message="No damaged or written-off stock recorded.",
        )

        return ft.Column([
            ft.Row([
                ft.Text(f"Monthly Inventory Valuation: ₹{float(valuation.get('total_valuation', 0)):,.0f}", size=TEXT_LG, weight=ft.FontWeight.BOLD),
                ft.Row([
                    ft.FilledButton("Issue Dept Stock", bgcolor=ft.Colors.INDIGO_600, color=ft.Colors.WHITE, on_click=lambda _: self._open_dept_issue_dialog()),
                    ft.FilledButton("Record GRN", bgcolor=ft.Colors.TEAL_700, color=ft.Colors.WHITE, on_click=lambda _: self._open_grn_dialog()),
                    ft.FilledButton("Write Off Damaged", bgcolor=ft.Colors.RED_700, color=ft.Colors.WHITE, on_click=lambda _: self._open_damaged_dialog()),
                ], spacing=6),
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN, wrap=True),
            ft.Row(val_chips, spacing=8, wrap=True) if val_chips else ft.Text("No inventory valuation breakdown yet.", size=TEXT_SM),
            ft.Text("Automatic Reorder Suggestions", size=TEXT_LG, weight=ft.FontWeight.BOLD),
            reorder_table,
            ft.Text("Goods Received Notes (GRN) Registry", size=TEXT_LG, weight=ft.FontWeight.BOLD),
            grn_table,
            ft.Text("Damaged & Written-Off Stock Register", size=TEXT_LG, weight=ft.FontWeight.BOLD),
            dmg_table,
        ], spacing=10)

    def _inv_toast(self, msg: str, ok: bool = True):
        if not self.app_page:
            return
        sb = ft.SnackBar(ft.Text(msg, color=ft.Colors.WHITE), bgcolor=ft.Colors.GREEN_600 if ok else ft.Colors.RED_600)
        if hasattr(self.app_page, "show_dialog"):
            self.app_page.show_dialog(sb)
        else:
            self.app_page.snack_bar = sb
            sb.open = True

    def _open_grn_dialog(self):
        po_opts = [ft.dropdown.Option(str(p["id"]), f"{p['po_number']} - {p.get('vendor_name', 'Vendor')} (₹{p.get('total_amount', 0):,.0f})") for p in self.pos]
        if not po_opts:
            self._inv_toast("No Purchase Orders available to record GRN.", False)
            return
        po_dd = ft.Dropdown(label="Select Purchase Order", value=po_opts[0].key, options=po_opts, dense=True)
        vendor_f = ft.TextField(label="Vendor Name", value="Registered Supplier", dense=True)
        qty_f = ft.TextField(label="Total Units Received", value="10", keyboard_type=ft.KeyboardType.NUMBER, dense=True)
        rem_f = ft.TextField(label="Inspection Remarks", value="Matched specification cleanly", dense=True)

        def _submit(_):
            try:
                qty = int(qty_f.value or 1)
            except ValueError:
                qty = 1
            ok, msg = record_goods_received_note(int(po_dd.value), (vendor_f.value or "").strip(), qty, (rem_f.value or "").strip(), actor=self.user)
            self._close_dialog(dlg)
            self._inv_toast(msg, ok=ok)
            if ok:
                self.load_data()

        dlg = ft.AlertDialog(
            title=ft.Text("Record Goods Received Note (GRN)", size=TEXT_LG, weight=ft.FontWeight.BOLD),
            content=ft.Container(ft.Column([po_dd, vendor_f, qty_f, rem_f], spacing=8, tight=True), width=400),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dialog(dlg)),
                ft.FilledButton("Verify GRN", bgcolor=ft.Colors.TEAL_700, color=ft.Colors.WHITE, on_click=_submit),
            ],
        )
        self._open_dialog(dlg)

    def _open_damaged_dialog(self):
        opts = [ft.dropdown.Option(str(it["id"]), f"{it['item_name']} ({it.get('quantity_on_hand', 0)} {it.get('unit', '')})") for it in self.items]
        if not opts:
            return
        item_dd = ft.Dropdown(label="Damaged / Expired Item", value=opts[0].key, options=opts, dense=True)
        qty_f = ft.TextField(label="Damaged Quantity", value="1", keyboard_type=ft.KeyboardType.NUMBER, dense=True)
        reason_f = ft.TextField(label="Reason / Defect Details", dense=True)

        def _submit(_):
            try:
                q = float(qty_f.value or 0)
            except ValueError:
                q = 0.0
            ok, msg = record_damaged_goods(int(item_dd.value), q, (reason_f.value or "Damaged in storage").strip(), actor=self.user)
            self._close_dialog(dlg)
            self._inv_toast(msg, ok=ok)
            if ok:
                self.load_data()

        dlg = ft.AlertDialog(
            title=ft.Text("Write Off Damaged / Expired Stock", size=TEXT_LG, weight=ft.FontWeight.BOLD),
            content=ft.Container(ft.Column([item_dd, qty_f, reason_f], spacing=8, tight=True), width=380),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dialog(dlg)),
                ft.FilledButton("Record Write-Off", bgcolor=ft.Colors.RED_700, color=ft.Colors.WHITE, on_click=_submit),
            ],
        )
        self._open_dialog(dlg)

    def _open_dept_issue_dialog(self):
        opts = [ft.dropdown.Option(str(it["id"]), f"{it['item_name']} ({it.get('quantity_on_hand', 0)} {it.get('unit', '')})") for it in self.items]
        if not opts:
            return
        item_dd = ft.Dropdown(label="Select Item", value=opts[0].key, options=opts, dense=True)
        dept_dd = ft.Dropdown(label="Target Department", value="Maintenance", options=[ft.dropdown.Option("Maintenance"), ft.dropdown.Option("Mess"), ft.dropdown.Option("Housekeeping"), ft.dropdown.Option("Security"), ft.dropdown.Option("Administration")], dense=True)
        qty_f = ft.TextField(label="Quantity", value="1", keyboard_type=ft.KeyboardType.NUMBER, dense=True)
        to_f = ft.TextField(label="Recipient Name", value="Department Supervisor", dense=True)

        def _submit(_):
            try:
                q = float(qty_f.value or 0)
            except ValueError:
                q = 0.0
            ok, msg = issue_department_stock(int(item_dd.value), q, dept_dd.value or "Maintenance", (to_f.value or "").strip(), actor=self.user)
            self._close_dialog(dlg)
            self._inv_toast(msg, ok=ok)
            if ok:
                self.load_data()

        dlg = ft.AlertDialog(
            title=ft.Text("Issue Stock to Department", size=TEXT_LG, weight=ft.FontWeight.BOLD),
            content=ft.Container(ft.Column([item_dd, dept_dd, qty_f, to_f], spacing=8, tight=True), width=380),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dialog(dlg)),
                ft.FilledButton("Issue Stock", bgcolor=ft.Colors.INDIGO_600, color=ft.Colors.WHITE, on_click=_submit),
            ],
        )
        self._open_dialog(dlg)
