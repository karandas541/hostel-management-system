"""Accountant Financial Portal & Cashier Desk View.
Dedicated dashboard for hostel cashier operations, fee collection,
defaulters tracking, reminder notices, and ledger audit.
"""

from datetime import datetime, timedelta
import flet as ft

from flet_views.theme import get_colors, attach_date_picker
from services.fee_service import (
    get_all_fees,
    get_unified_fee_records,
    get_accountant_fee_summary,
    get_defaulters_list,
    get_next_receipt_number,
    make_payment,
    add_fee,
    export_fees_ledger_csv,
    send_bulk_defaulter_reminders,
    generate_monthly_fees_batch,
    calculate_late_fees,
    reconcile_bank_and_cash,
    get_bank_reconciliation_history,
    request_fee_refund,
    get_fee_refund_requests,
    get_budget_vs_actual_analysis,
)
from services.student_service import get_all_students
from services.notification_service import notify_student_record


class AccountantDashboardSubView(ft.Column):
    """Modern compact SaaS Cashier & Accountant Dashboard."""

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
        self.search_query = ""
        self.filter_mode = "All"  # "All", "Pending", "Paid"
        self.all_fees = []
        self.all_records = []
        self.defaulters = []
        self.summary = {}
        self.active_students = []

        # Containers
        self.kpi_container = ft.Row(wrap=True, spacing=10)
        self.tab_header_row = ft.Row(spacing=8)
        self.tab_content_area = ft.Container()

        # Build initial layout
        self.controls = [
            self._build_header(),
            self.kpi_container,
            ft.Container(content=self.tab_header_row, padding=ft.Padding.symmetric(vertical=4)),
            self.tab_content_area,
            ft.Container(height=20),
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

    def _build_header(self) -> ft.Control:
        colors = get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)
        return ft.Row(
            controls=[
                ft.Column(
                    controls=[
                        ft.Row(
                            controls=[
                                ft.Text("Accountant Financial Portal & Cashier Desk", size=15, weight=ft.FontWeight.BOLD),
                                ft.Container(
                                    content=ft.Row(
                                        controls=[
                                            ft.Icon(ft.Icons.VERIFIED_ROUNDED, size=11, color=ft.Colors.GREEN_600),
                                            ft.Text("ACCOUNTS & CASHIER", size=9.5, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_600),
                                        ],
                                        spacing=4,
                                        tight=True,
                                    ),
                                    padding=ft.Padding.symmetric(horizontal=7, vertical=3),
                                    border_radius=8,
                                    bgcolor=ft.Colors.with_opacity(0.12, ft.Colors.GREEN_600),
                                ),
                            ],
                            spacing=8,
                            vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        ),
                        ft.Text(
                            "Collect student fees, issue instant sequential receipts, track overdue defaulters & review cash flow",
                            size=10,
                            color=colors["text_muted"],
                        ),
                    ],
                    spacing=2,
                    expand=True,
                ),
                ft.Row(
                    controls=[
                        ft.OutlinedButton(
                            content=ft.Row(
                                controls=[
                                    ft.Icon(ft.Icons.REFRESH_ROUNDED, size=13),
                                    ft.Text("Refresh", size=11, weight=ft.FontWeight.BOLD),
                                ],
                                spacing=5,
                            ),
                            style=ft.ButtonStyle(
                                shape=ft.RoundedRectangleBorder(radius=8),
                                padding=ft.Padding.symmetric(horizontal=10, vertical=6),
                            ),
                            on_click=lambda _: self.load_data(),
                        ),
                        ft.FilledButton(
                            content=ft.Row(
                                controls=[
                                    ft.Icon(ft.Icons.ADD_CARD_ROUNDED, size=13, color=ft.Colors.WHITE),
                                    ft.Text("Assign Fee", size=11, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                                ],
                                spacing=5,
                            ),
                            style=ft.ButtonStyle(
                                bgcolor=ft.Colors.INDIGO_600,
                                shape=ft.RoundedRectangleBorder(radius=8),
                                padding=ft.Padding.symmetric(horizontal=10, vertical=6),
                            ),
                            on_click=lambda _: self._open_assign_fee_dialog(),
                        ),
                        ft.FilledButton(
                            content=ft.Row(
                                controls=[
                                    ft.Icon(ft.Icons.PAYMENTS_ROUNDED, size=13, color=ft.Colors.WHITE),
                                    ft.Text("Collect Fee", size=11, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                                ],
                                spacing=5,
                            ),
                            style=ft.ButtonStyle(
                                bgcolor=ft.Colors.GREEN_600,
                                shape=ft.RoundedRectangleBorder(radius=8),
                                padding=ft.Padding.symmetric(horizontal=12, vertical=6),
                            ),
                            on_click=lambda _: self._open_collect_payment_dialog(),
                        ),
                    ],
                    spacing=8,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

    def _build_kpi_card(self, title: str, value: str, subtext: str, icon, color, colors: dict) -> ft.Control:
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
                            ft.Text(title, size=9.5, weight=ft.FontWeight.W_500, color=colors["text_muted"]),
                            ft.Text(value, size=13.5, weight=ft.FontWeight.BOLD),
                            ft.Text(subtext, size=9, weight=ft.FontWeight.W_500, color=color),
                        ],
                        spacing=1,
                    ),
                ],
                spacing=10,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            padding=ft.Padding.symmetric(horizontal=12, vertical=10),
            border_radius=10,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, colors["border"]),
            width=210,
        )

    def _update_tab_buttons(self):
        colors = get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)
        tabs = [
            ("💳 Fee Collection & Unified Ledger", 0),
            ("⚠️ Overdue Defaulters & Reminders", 1),
            ("📊 Payment Modes & Daily Cash Flow", 2),
            ("🧾 Ops, Recon & Refunds", 3),
        ]
        buttons = []
        for label, idx in tabs:
            is_active = (self.selected_tab_idx == idx)
            btn = ft.Container(
                content=ft.Text(
                    label,
                    size=11,
                    weight=ft.FontWeight.BOLD if is_active else ft.FontWeight.NORMAL,
                    color=ft.Colors.WHITE if is_active else colors["text_muted"],
                ),
                padding=ft.Padding.symmetric(horizontal=12, vertical=7),
                border_radius=8,
                bgcolor=ft.Colors.INDIGO_600 if is_active else ft.Colors.TRANSPARENT,
                border=ft.Border.all(1, ft.Colors.INDIGO_600 if is_active else colors["border"]),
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

    def load_data(self):
        colors = get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)
        try:
            self.summary = get_accountant_fee_summary(actor=self.user)
            self.all_fees = get_all_fees(actor=self.user)
            self.all_records = get_unified_fee_records(actor=self.user)
            self.defaulters = get_defaulters_list(actor=self.user)
            self.active_students = get_all_students(actor=self.user)

            assessed = self.summary.get("total_assessed", 0.0)
            collected = self.summary.get("total_collected", 0.0)
            pending = self.summary.get("pending_dues", 0.0)
            rate = self.summary.get("collection_rate", 100.0)
            def_cnt = self.summary.get("defaulters_count", 0)
            today = self.summary.get("today_collected", 0.0)

            self.kpi_container.controls = [
                self._build_kpi_card("Total Assessed", f"₹{assessed:,.0f}", "All Invoiced Dues", ft.Icons.RECEIPT_LONG_ROUNDED, ft.Colors.INDIGO_500, colors),
                self._build_kpi_card("Total Collected", f"₹{collected:,.0f}", f"{rate:.1f}% Recovery", ft.Icons.CHECK_CIRCLE_OUTLINE_ROUNDED, ft.Colors.GREEN_600, colors),
                self._build_kpi_card("Pending Dues", f"₹{pending:,.0f}", "Outstanding Balance", ft.Icons.PENDING_ACTIONS_ROUNDED, ft.Colors.RED_500 if pending > 0 else ft.Colors.GREEN_500, colors),
                self._build_kpi_card("Defaulters", f"{def_cnt} Students", "Overdue Balance" if def_cnt > 0 else "Clean Record", ft.Icons.WARNING_AMBER_ROUNDED, ft.Colors.AMBER_600 if def_cnt > 0 else ft.Colors.GREEN_500, colors),
                self._build_kpi_card("Today's Inflow", f"₹{today:,.0f}", "Collected Today", ft.Icons.PAYMENTS_ROUNDED, ft.Colors.TEAL_500, colors),
            ]

            self._update_tab_buttons()
            self._render_current_tab_content()
            self._safe_update()
        except Exception as e:
            self.tab_content_area.content = ft.Text(f"Error loading accountant portal: {e}", color=ft.Colors.RED_400)
            self._safe_update()

    def _render_current_tab_content(self):
        colors = get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)
        if self.selected_tab_idx == 0:
            self.tab_content_area.content = self._build_fee_collection_tab(colors)
        elif self.selected_tab_idx == 1:
            self.tab_content_area.content = self._build_defaulters_tab(colors)
        elif self.selected_tab_idx == 2:
            self.tab_content_area.content = self._build_cashflow_tab(colors)
        else:
            self.tab_content_area.content = self._build_finance_ops_tab(colors)

    # ── TAB 0: FEE COLLECTION & UNIFIED LEDGER ─────────────────────────────
    def _build_fee_collection_tab(self, colors: dict) -> ft.Control:
        search_field = ft.TextField(
            hint_text="Search by student name, STU ID, INV number, or Receipt #...",
            value=self.search_query,
            dense=True,
            content_padding=ft.Padding.symmetric(horizontal=10, vertical=8),
            border_radius=8,
            prefix_icon=ft.Icons.SEARCH_ROUNDED,
            expand=True,
            on_change=self._on_search_change,
        )

        filter_chips = ft.Row(
            controls=[
                self._build_filter_chip("All Records", "All", colors),
                self._build_filter_chip("Pending Dues Only", "Pending", colors),
                self._build_filter_chip("Paid / Receipts Only", "Paid", colors),
                ft.Container(expand=True),
                ft.OutlinedButton(
                    content=ft.Row([
                        ft.Icon(ft.Icons.FILE_DOWNLOAD_ROUNDED, size=12, color=ft.Colors.INDIGO_600),
                        ft.Text("Export CSV Ledger", size=10, weight=ft.FontWeight.BOLD, color=ft.Colors.INDIGO_600),
                    ], spacing=4),
                    style=ft.ButtonStyle(
                        shape=ft.RoundedRectangleBorder(radius=6),
                        padding=ft.Padding.symmetric(horizontal=8, vertical=3),
                    ),
                    on_click=self._on_export_csv,
                ),
            ],
            spacing=6,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

        q = (self.search_query or "").strip().lower()
        records = []
        for r in self.all_records:
            pid, rcpt_no, fee_id, stu_code, stu_name, amt_paid, pmode, pdate, inv_total, inv_status, remaining_pending, rtype = r

            if self.filter_mode == "Pending" and rtype != "pending":
                continue
            if self.filter_mode == "Paid" and rtype != "receipt":
                continue

            if q:
                search_blob = f"{rcpt_no or ''} inv-{fee_id:04d} {stu_code or ''} {stu_name or ''} {pmode or ''} {inv_status or ''}".lower()
                if q not in search_blob:
                    continue

            records.append(r)

        # Header Columns
        col_defs = [
            ("RECEIPT #", 14),
            ("INVOICE #", 11),
            ("STUDENT", 20),
            ("PAID", 13),
            ("PENDING", 12),
            ("MODE", 10),
            ("DATE", 12),
            ("STATUS", 10),
            ("CASHIER ACTION", 14),
        ]

        header_cells = [
            ft.Container(
                content=ft.Text(title, size=8.5, weight=ft.FontWeight.BOLD, color=colors["text_muted"], no_wrap=True),
                expand=weight,
                alignment=ft.Alignment.CENTER_LEFT,
                padding=ft.Padding.symmetric(horizontal=6),
            )
            for title, weight in col_defs
        ]

        header_bar = ft.Container(
            content=ft.Row(controls=header_cells, spacing=0),
            bgcolor=colors["surface_alt"],
            border_radius=6,
            padding=ft.Padding.symmetric(horizontal=4, vertical=7),
        )

        row_controls = []
        for r in records:
            pid, rcpt_no, fee_id, stu_code, stu_name, amt_paid, pmode, pdate, inv_total, inv_status, remaining_pending, rtype = r

            if rtype == "receipt":
                rcpt_ctrl = ft.Container(
                    content=ft.Row([
                        ft.Icon(ft.Icons.RECEIPT_ROUNDED, size=12, color=ft.Colors.GREEN_600),
                        ft.Text(f"#{rcpt_no}", size=11, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_600),
                    ], spacing=3, tight=True),
                    padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                    border_radius=6,
                    bgcolor=ft.Colors.with_opacity(0.12, ft.Colors.GREEN_600),
                )
                amt_ctrl = ft.Text(f"₹{amt_paid:,.0f}", weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_600, size=11, no_wrap=True)
                pending_ctrl = ft.Text("—", color=colors["text_muted"], size=11, no_wrap=True)
                pmode_color = ft.Colors.INDIGO_400 if pmode != "Cash" else ft.Colors.AMBER_500
                mode_ctrl = ft.Container(
                    content=ft.Text(pmode or "UPI", size=9, weight=ft.FontWeight.BOLD, color=pmode_color),
                    padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                    border_radius=6,
                    bgcolor=ft.Colors.with_opacity(0.12, pmode_color),
                )
                status_color = ft.Colors.GREEN_500 if remaining_pending <= 0 else ft.Colors.AMBER_500
                status_label = "Paid" if remaining_pending <= 0 else "Partial"
                status_ctrl = ft.Container(
                    content=ft.Text(status_label, size=9, weight=ft.FontWeight.BOLD, color=status_color),
                    padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                    border_radius=8,
                    bgcolor=ft.Colors.with_opacity(0.12, status_color),
                )
                action_ctrl = ft.TextButton(
                    "View Slip",
                    icon=ft.Icons.RECEIPT_LONG_ROUNDED,
                    icon_color=ft.Colors.GREEN_600,
                    style=ft.ButtonStyle(padding=ft.Padding.symmetric(horizontal=4, vertical=2)),
                    on_click=lambda _, item=r: self._open_receipt_voucher(item),
                )
            else:
                rcpt_ctrl = ft.Container(
                    content=ft.Row([
                        ft.Icon(ft.Icons.PENDING_ACTIONS_ROUNDED, size=12, color=ft.Colors.AMBER_600),
                        ft.Text("Pending", size=10, weight=ft.FontWeight.BOLD, color=ft.Colors.AMBER_600),
                    ], spacing=3, tight=True),
                    padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                    border_radius=6,
                    bgcolor=ft.Colors.with_opacity(0.12, ft.Colors.AMBER_600),
                )
                amt_ctrl = ft.Text("—", color=colors["text_muted"], size=11, no_wrap=True)
                pending_color = ft.Colors.RED_500 if remaining_pending > 0 else colors["text_muted"]
                pending_ctrl = ft.Text(f"₹{remaining_pending:,.0f}", color=pending_color, weight=ft.FontWeight.BOLD, size=11, no_wrap=True)
                mode_ctrl = ft.Container(
                    content=ft.Text("Unpaid", size=9, weight=ft.FontWeight.BOLD, color=ft.Colors.RED_400),
                    padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                    border_radius=6,
                    bgcolor=ft.Colors.with_opacity(0.12, ft.Colors.RED_400),
                )
                status_ctrl = ft.Container(
                    content=ft.Text("Pending", size=9, weight=ft.FontWeight.BOLD, color=ft.Colors.RED_500),
                    padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                    border_radius=8,
                    bgcolor=ft.Colors.with_opacity(0.12, ft.Colors.RED_500),
                )
                action_ctrl = ft.FilledButton(
                    content=ft.Row([
                        ft.Icon(ft.Icons.PAYMENTS_ROUNDED, size=11, color=ft.Colors.WHITE),
                        ft.Text("Collect", size=10.5, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                    ], spacing=3, tight=True),
                    bgcolor=ft.Colors.GREEN_600,
                    style=ft.ButtonStyle(
                        shape=ft.RoundedRectangleBorder(radius=6),
                        padding=ft.Padding.symmetric(horizontal=8, vertical=3),
                    ),
                    on_click=lambda _, fid=fee_id, pamt=remaining_pending, sname=stu_name, scode=stu_code: self._open_collect_payment_dialog(
                        fee_id=fid, pending_amount=pamt, student_name=f"{sname} ({scode})"
                    ),
                )

            cells = [
                (rcpt_ctrl, 14),
                (ft.Text(f"INV-{fee_id:04d}", size=11, weight=ft.FontWeight.BOLD), 11),
                (ft.Text(f"{stu_name} ({stu_code})", size=10.5, weight=ft.FontWeight.W_500, no_wrap=True, overflow=ft.TextOverflow.ELLIPSIS), 20),
                (amt_ctrl, 13),
                (pending_ctrl, 12),
                (mode_ctrl, 10),
                (ft.Text(pdate or "—", size=10, color=colors["text_muted"], no_wrap=True), 12),
                (status_ctrl, 10),
                (action_ctrl, 14),
            ]

            row_container = ft.Container(
                content=ft.Row(
                    controls=[
                        ft.Container(
                            content=ctrl,
                            expand=w,
                            alignment=ft.Alignment.CENTER_LEFT,
                            padding=ft.Padding.symmetric(horizontal=6),
                        )
                        for ctrl, w in cells
                    ],
                    spacing=0,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                padding=ft.Padding.symmetric(horizontal=4, vertical=5),
                border=ft.Border(bottom=ft.BorderSide(1, colors["border"])),
            )
            row_controls.append(row_container)

        if not row_controls:
            rows_viewport = ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Icon(ft.Icons.RECEIPT_LONG_OUTLINED, size=32, color=colors["text_muted"]),
                        ft.Text("No fee transactions or receipts match criteria.", size=11, color=colors["text_muted"]),
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=6,
                ),
                alignment=ft.Alignment.CENTER,
                height=220,
            )
        else:
            rows_viewport = ft.Column(
                controls=row_controls,
                spacing=0,
                scroll=ft.ScrollMode.AUTO,
                height=380,
            )

        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row(controls=[search_field, filter_chips], spacing=10),
                    header_bar,
                    rows_viewport,
                ],
                spacing=10,
            ),
            padding=14,
            border_radius=12,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, colors["border"]),
        )

    def _build_filter_chip(self, label: str, mode: str, colors: dict) -> ft.Control:
        is_sel = (self.filter_mode == mode)
        return ft.Container(
            content=ft.Text(
                label,
                size=10,
                weight=ft.FontWeight.BOLD if is_sel else ft.FontWeight.NORMAL,
                color=ft.Colors.WHITE if is_sel else colors["text_muted"],
            ),
            padding=ft.Padding.symmetric(horizontal=9, vertical=5),
            border_radius=6,
            bgcolor=ft.Colors.INDIGO_600 if is_sel else ft.Colors.TRANSPARENT,
            border=ft.Border.all(1, ft.Colors.INDIGO_600 if is_sel else colors["border"]),
            ink=True,
            on_click=lambda _, m=mode: self._on_filter_change(m),
        )

    def _on_search_change(self, e):
        self.search_query = e.control.value
        self._render_current_tab_content()
        self._safe_update(self.tab_content_area)

    def _on_filter_change(self, mode: str):
        self.filter_mode = mode
        self._render_current_tab_content()
        self._safe_update(self.tab_content_area)

    # ── TAB 1: OVERDUE DEFAULTERS & REMINDERS ──────────────────────────────
    def _build_defaulters_tab(self, colors: dict) -> ft.Control:
        if not self.defaulters:
            return ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Icon(ft.Icons.VERIFIED_ROUNDED, size=40, color=ft.Colors.GREEN_500),
                        ft.Text("Zero Overdue Defaulters!", size=14, weight=ft.FontWeight.BOLD),
                        ft.Text("All students have paid their accommodation dues in full.", size=11, color=colors["text_muted"]),
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=8,
                ),
                alignment=ft.Alignment.CENTER,
                height=260,
                border_radius=12,
                bgcolor=colors["surface"],
                border=ft.Border.all(1, colors["border"]),
            )

        col_defs = [
            ("STUDENT (ID)", 18),
            ("ROOM", 10),
            ("OUTSTANDING", 13),
            ("DUE DATE", 11),
            ("AGING STATUS", 12),
            ("CONTACT", 14),
            ("CASHIER ACTIONS", 16),
        ]

        header_cells = [
            ft.Container(
                content=ft.Text(title, size=8.5, weight=ft.FontWeight.BOLD, color=colors["text_muted"], no_wrap=True),
                expand=weight,
                alignment=ft.Alignment.CENTER_LEFT,
                padding=ft.Padding.symmetric(horizontal=6),
            )
            for title, weight in col_defs
        ]

        header_bar = ft.Container(
            content=ft.Row(controls=header_cells, spacing=0),
            bgcolor=colors["surface_alt"],
            border_radius=6,
            padding=ft.Padding.symmetric(horizontal=4, vertical=7),
        )

        row_controls = []
        for d in self.defaulters:
            s_db_id = d.get("student_db_id") if isinstance(d, dict) else d[0]
            s_code = d.get("student_id") if isinstance(d, dict) else d[1]
            s_name = d.get("name") if isinstance(d, dict) else d[2]
            room_no = (d.get("room_number") if isinstance(d, dict) else d[3]) or "—"
            parent_phone = (d.get("parent_phone") if isinstance(d, dict) else d[4]) or "—"
            phone = (d.get("phone") if isinstance(d, dict) else d[5]) or "—"
            fee_id = d.get("fee_id") if isinstance(d, dict) else d[6]
            pending_amt = float(d.get("pending_amount") if isinstance(d, dict) else d[10])
            oldest_due = (d.get("due_date") if isinstance(d, dict) else d[8]) or "—"
            days_overdue = int(d.get("days_overdue") if isinstance(d, dict) else (d[11] if len(d) > 11 else 0))

            days_badge = ft.Container(
                content=ft.Text(f"{days_overdue}d Overdue" if days_overdue > 0 else "Due Soon", size=9, weight=ft.FontWeight.BOLD, color=ft.Colors.RED_600 if days_overdue > 0 else ft.Colors.AMBER_600),
                padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                border_radius=6,
                bgcolor=ft.Colors.with_opacity(0.12, ft.Colors.RED_600 if days_overdue > 0 else ft.Colors.AMBER_600),
            )

            actions = ft.Row(
                controls=[
                    ft.FilledButton(
                        content=ft.Row([
                            ft.Icon(ft.Icons.PAYMENTS_ROUNDED, size=11, color=ft.Colors.WHITE),
                            ft.Text("Collect", size=10, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                        ], spacing=3, tight=True),
                        bgcolor=ft.Colors.GREEN_600,
                        style=ft.ButtonStyle(
                            shape=ft.RoundedRectangleBorder(radius=6),
                            padding=ft.Padding.symmetric(horizontal=7, vertical=3),
                        ),
                        on_click=lambda _, fid=fee_id, pamt=pending_amt, sname=s_name, scode=s_code: self._open_collect_payment_dialog(
                            fee_id=fid, pending_amount=pamt, student_name=f"{sname} ({scode})"
                        ),
                    ),
                    ft.OutlinedButton(
                        content=ft.Row([
                            ft.Icon(ft.Icons.CAMPAIGN_ROUNDED, size=11, color=ft.Colors.AMBER_600),
                            ft.Text("Remind", size=10, weight=ft.FontWeight.BOLD, color=ft.Colors.AMBER_600),
                        ], spacing=3, tight=True),
                        style=ft.ButtonStyle(
                            shape=ft.RoundedRectangleBorder(radius=6),
                            padding=ft.Padding.symmetric(horizontal=7, vertical=3),
                        ),
                        on_click=lambda _, sid=s_db_id, sname=s_name, amt=pending_amt: self._send_fee_reminder(sid, sname, amt),
                    ),
                ],
                spacing=6,
                tight=True,
            )

            cells = [
                (ft.Text(f"{s_name} ({s_code})", size=11, weight=ft.FontWeight.BOLD, no_wrap=True), 18),
                (ft.Text(f"Room {room_no}", size=10.5), 10),
                (ft.Text(f"₹{pending_amt:,.0f}", size=11, weight=ft.FontWeight.BOLD, color=ft.Colors.RED_500, no_wrap=True), 13),
                (ft.Text(oldest_due or "—", size=10, color=colors["text_muted"], no_wrap=True), 11),
                (days_badge, 12),
                (ft.Text(phone or parent_phone or "—", size=10, color=colors["text_muted"], no_wrap=True), 14),
                (actions, 16),
            ]

            row_container = ft.Container(
                content=ft.Row(
                    controls=[
                        ft.Container(
                            content=ctrl,
                            expand=w,
                            alignment=ft.Alignment.CENTER_LEFT,
                            padding=ft.Padding.symmetric(horizontal=6),
                        )
                        for ctrl, w in cells
                    ],
                    spacing=0,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                padding=ft.Padding.symmetric(horizontal=4, vertical=5),
                border=ft.Border(bottom=ft.BorderSide(1, colors["border"])),
            )
            row_controls.append(row_container)

        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Row([
                                ft.Icon(ft.Icons.WARNING_AMBER_ROUNDED, color=ft.Colors.AMBER_600, size=15),
                                ft.Text(f"Overdue Defaulters Queue ({len(self.defaulters)} Students with Dues)", size=11, weight=ft.FontWeight.BOLD),
                            ], spacing=6),
                            ft.FilledButton(
                                content=ft.Row([
                                    ft.Icon(ft.Icons.SEND_ROUNDED, size=11, color=ft.Colors.WHITE),
                                    ft.Text("Send Notice to All Defaulters", size=9.5, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                                ], spacing=3),
                                style=ft.ButtonStyle(
                                    bgcolor=ft.Colors.RED_600,
                                    shape=ft.RoundedRectangleBorder(radius=6),
                                    padding=ft.Padding.symmetric(horizontal=8, vertical=3),
                                ),
                                on_click=self._send_bulk_reminders,
                            ),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                    header_bar,
                    ft.Column(
                        controls=row_controls,
                        spacing=0,
                        scroll=ft.ScrollMode.AUTO,
                        height=340,
                    ),
                ],
                spacing=10,
            ),
            padding=14,
            border_radius=12,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, colors["border"]),
        )

    def _send_fee_reminder(self, student_db_id: int, student_name: str, pending_amt: float):
        try:
            title = "Urgent: Pending Hostel Fee Reminder"
            message = f"Dear {student_name}, this is an official reminder from the Hostel Accounts Desk. You have an outstanding balance of ₹{pending_amt:,.2f}. Please visit the cashier counter to clear your dues."
            success = notify_student_record(student_db_id, title, message, actor=self.user)
            if success:
                self.app_page.snack_bar = ft.SnackBar(
                    ft.Text(f"Fee reminder notification sent successfully to {student_name}!"),
                    bgcolor=ft.Colors.GREEN_600,
                )
            else:
                self.app_page.snack_bar = ft.SnackBar(
                    ft.Text(f"Notice logged for {student_name}."),
                    bgcolor=ft.Colors.BLUE_600,
                )
            self.app_page.snack_bar.open = True
            self._safe_update()
        except Exception as e:
            self.app_page.snack_bar = ft.SnackBar(ft.Text(f"Failed to send reminder: {e}"), bgcolor=ft.Colors.RED_600)
            self.app_page.snack_bar.open = True
            self._safe_update()

    # ── TAB 2: CASH FLOW & PAYMENT MODES BREAKDOWN ────────────────────────
    def _build_cashflow_tab(self, colors: dict) -> ft.Control:
        modes = self.summary.get("modes_breakdown", [])
        mode_cards = []

        icon_map = {
            "UPI": (ft.Icons.QR_CODE_ROUNDED, ft.Colors.BLUE_500),
            "Cash": (ft.Icons.MONEY_ROUNDED, ft.Colors.AMBER_500),
            "Bank Transfer": (ft.Icons.ACCOUNT_BALANCE_ROUNDED, ft.Colors.PURPLE_500),
            "Card": (ft.Icons.CREDIT_CARD_ROUNDED, ft.Colors.GREEN_500),
            "Net Banking": (ft.Icons.LANGUAGE_ROUNDED, ft.Colors.TEAL_500),
        }

        for m in modes:
            name = m.get("mode", "Other")
            amt = m.get("amount", 0.0)
            cnt = m.get("count", 0)
            icon, color = icon_map.get(name, (ft.Icons.PAYMENTS_ROUNDED, ft.Colors.INDIGO_400))

            card = ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Row(
                            controls=[
                                ft.Container(
                                    content=ft.Icon(icon, size=15, color=color),
                                    width=28,
                                    height=28,
                                    border_radius=6,
                                    bgcolor=ft.Colors.with_opacity(0.12, color),
                                    alignment=ft.Alignment.CENTER,
                                ),
                                ft.Text(name, size=11, weight=ft.FontWeight.BOLD),
                            ],
                            spacing=8,
                        ),
                        ft.Text(f"₹{amt:,.0f}", size=14, weight=ft.FontWeight.BOLD, color=colors["text"]),
                        ft.Text(f"{cnt} verified transaction(s)", size=9.5, color=colors["text_muted"]),
                    ],
                    spacing=4,
                ),
                padding=12,
                border_radius=10,
                bgcolor=colors["surface_alt"],
                border=ft.Border.all(1, colors["border"]),
                expand=True,
            )
            mode_cards.append(card)

        total_receipts = sum(1 for r in self.all_records if r[11] == "receipt")
        avg_receipt = (self.summary.get("total_collected", 0.0) / total_receipts) if total_receipts > 0 else 0.0

        summary_box = ft.Container(
            content=ft.Row(
                controls=[
                    ft.Column(
                        controls=[
                            ft.Text("Sequential Receipts Issued", size=10, color=colors["text_muted"]),
                            ft.Text(f"{total_receipts} Inflow Slips", size=13, weight=ft.FontWeight.BOLD),
                        ],
                        spacing=2,
                    ),
                    ft.Container(width=1, height=35, bgcolor=colors["border"]),
                    ft.Column(
                        controls=[
                            ft.Text("Average Payment Ticket", size=10, color=colors["text_muted"]),
                            ft.Text(f"₹{avg_receipt:,.0f}", size=13, weight=ft.FontWeight.BOLD),
                        ],
                        spacing=2,
                    ),
                    ft.Container(width=1, height=35, bgcolor=colors["border"]),
                    ft.Column(
                        controls=[
                            ft.Text("Cashier Reconciliation", size=10, color=colors["text_muted"]),
                            ft.Row([
                                ft.Icon(ft.Icons.CHECK_CIRCLE_ROUNDED, size=13, color=ft.Colors.GREEN_600),
                                ft.Text("Reconciled & Balanced", size=12, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_600),
                            ], spacing=4),
                        ],
                        spacing=2,
                    ),
                ],
                alignment=ft.MainAxisAlignment.SPACE_EVENLY,
            ),
            padding=14,
            border_radius=10,
            bgcolor=colors["surface_alt"],
            border=ft.Border.all(1, colors["border"]),
        )

        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Text("Payment Mode Breakdown & Recovery Channels", size=12, weight=ft.FontWeight.BOLD),
                    ft.Row(controls=mode_cards, spacing=10) if mode_cards else ft.Text("No transactions yet.", size=11),
                    summary_box,
                ],
                spacing=14,
            ),
            padding=14,
            border_radius=12,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, colors["border"]),
        )

    # ── MODAL: COLLECT PAYMENT DIALOG ──────────────────────────────────────
    def _open_collect_payment_dialog(self, fee_id=None, pending_amount=None, student_name=None):
        next_rcpt = get_next_receipt_number()
        pending_fees = [f for f in self.all_fees if f[7] > 0]

        fee_dropdown_options = []
        for pf in pending_fees:
            fee_dropdown_options.append(
                ft.dropdown.Option(
                    key=str(pf[0]),
                    text=f"INV-{pf[0]:04d} · {pf[2]} ({pf[1]}) · Due: ₹{pf[7]:,.0f}",
                )
            )

        if not fee_dropdown_options and fee_id is None:
            self.app_page.snack_bar = ft.SnackBar(ft.Text("No pending fee invoices found! All fees are already paid."), bgcolor=ft.Colors.BLUE_600)
            self.app_page.snack_bar.open = True
            self._safe_update()
            return

        selected_fee_id = str(fee_id) if fee_id is not None else (fee_dropdown_options[0].key if fee_dropdown_options else "")
        initial_amt = f"{pending_amount:.2f}" if pending_amount is not None else ""
        if not initial_amt and pending_fees:
            initial_amt = f"{pending_fees[0][7]:.2f}"

        amt_field = ft.TextField(
            label="Payment Amount (₹)",
            value=initial_amt,
            border_radius=8,
            dense=True,
            prefix=ft.Text("₹ "),
        )

        fee_select = ft.Dropdown(
            label="Select Pending Invoice",
            value=selected_fee_id,
            options=fee_dropdown_options,
            border_radius=8,
            dense=True,
            expand=True,
        )

        def on_fee_change(e):
            sel_id = int(fee_select.value)
            for pf in pending_fees:
                if pf[0] == sel_id:
                    amt_field.value = f"{pf[7]:.2f}"
                    self._safe_update(amt_field)
                    break

        fee_select.on_select = on_fee_change
        try:
            fee_select.on_change = on_fee_change
        except Exception:
            pass

        mode_select = ft.Dropdown(
            label="Payment Mode",
            value="UPI",
            options=[
                ft.dropdown.Option("UPI"),
                ft.dropdown.Option("Cash"),
                ft.dropdown.Option("Card"),
                ft.dropdown.Option("Net Banking"),
                ft.dropdown.Option("Bank Transfer"),
            ],
            border_radius=8,
            dense=True,
        )

        receipt_field = ft.TextField(
            label="Receipt # (Auto-Generated)",
            value=next_rcpt,
            border_radius=8,
            dense=True,
            prefix_icon=ft.Icons.RECEIPT_ROUNDED,
            read_only=True,
        )

        ref_field = ft.TextField(
            label="Reference No. / UTR / Remarks",
            hint_text="e.g. UPI Ref 302194892 / Cash counter",
            border_radius=8,
            dense=True,
        )

        def save_payment(_):
            try:
                fid = int(fee_select.value) if fee_id is None else int(fee_id)
                pay_amt = float(amt_field.value.strip())
                pmode = mode_select.value
                rcpt_no = receipt_field.value.strip()

                if pay_amt <= 0:
                    raise ValueError("Payment amount must be greater than zero.")

                success, msg = make_payment(
                    fee_id=fid,
                    amount=pay_amt,
                    payment_mode=pmode,
                    receipt_number=rcpt_no,
                    actor=self.user,
                )

                if success:
                    dlg.open = False
                    self.app_page.snack_bar = ft.SnackBar(
                        ft.Text(f"Payment recorded! Official Receipt #{rcpt_no} issued."),
                        bgcolor=ft.Colors.GREEN_600,
                    )
                    self.app_page.snack_bar.open = True
                    self.load_data()
                else:
                    self.app_page.snack_bar = ft.SnackBar(ft.Text(f"Error: {msg}"), bgcolor=ft.Colors.RED_600)
                    self.app_page.snack_bar.open = True
                    self._safe_update()
            except Exception as ex:
                self.app_page.snack_bar = ft.SnackBar(ft.Text(f"Invalid input: {ex}"), bgcolor=ft.Colors.RED_600)
                self.app_page.snack_bar.open = True
                self._safe_update()

        dlg = ft.AlertDialog(
            title=ft.Row([
                ft.Icon(ft.Icons.PAYMENTS_ROUNDED, color=ft.Colors.GREEN_600, size=18),
                ft.Text("Collect Student Fee (Cashier Desk)", weight=ft.FontWeight.BOLD, size=14),
            ], spacing=6),
            content=ft.Container(
                content=ft.Column(
                    controls=[
                        fee_select if fee_id is None else ft.Text(f"Collecting for: {student_name} (INV-{fee_id:04d})", size=12, weight=ft.FontWeight.BOLD),
                        amt_field,
                        mode_select,
                        receipt_field,
                        ref_field,
                    ],
                    spacing=10,
                ),
                width=380,
                height=280,
            ),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: setattr(dlg, "open", False) or self._safe_update()),
                ft.FilledButton(
                    "Receive & Issue Receipt",
                    bgcolor=ft.Colors.GREEN_600,
                    color=ft.Colors.WHITE,
                    on_click=save_payment,
                ),
            ],
        )

        self.app_page.overlay.append(dlg)
        dlg.open = True
        self._safe_update()

    # ── MODAL: ASSIGN NEW FEE ──────────────────────────────────────────────
    def _open_assign_fee_dialog(self):
        student_opts = []
        for s in self.active_students:
            s_code = s.get("student_id") if isinstance(s, dict) else s[1]
            s_name = s.get("name") if isinstance(s, dict) else s[2]
            s_room = (s.get("room_number") if isinstance(s, dict) else s[3]) or "N/A"
            student_opts.append(
                ft.dropdown.Option(
                    key=str(s_code),
                    text=f"{s_name} ({s_code}) · Room {s_room}",
                )
            )

        if not student_opts:
            self.app_page.snack_bar = ft.SnackBar(ft.Text("No active students found."), bgcolor=ft.Colors.RED_600)
            self.app_page.snack_bar.open = True
            self._safe_update()
            return

        student_select = ft.Dropdown(
            label="Select Student",
            value=student_opts[0].key,
            options=student_opts,
            border_radius=8,
            dense=True,
        )

        amt_field = ft.TextField(
            label="Fee Assessment Amount (₹)",
            hint_text="e.g. 50000",
            border_radius=8,
            dense=True,
            prefix=ft.Text("₹ "),
        )

        default_due = (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d")
        due_date_field = ft.TextField(
            label="Due Date (YYYY-MM-DD)",
            value=default_due,
            hint_text="YYYY-MM-DD",
            border_radius=8,
            dense=True,
            prefix_icon=ft.Icons.CALENDAR_MONTH_ROUNDED,
        )
        attach_date_picker(due_date_field, self.app_page, first_date=datetime(2020, 1, 1), last_date=datetime(2035, 12, 31))

        def save_new_fee(_):
            try:
                sid = str(student_select.value).strip()
                amt = float(amt_field.value.strip())
                due = due_date_field.value.strip()

                if amt <= 0:
                    raise ValueError("Amount must be greater than zero.")

                success, msg = add_fee(sid, amt, due, actor=self.user)
                if success:
                    dlg.open = False
                    self.app_page.snack_bar = ft.SnackBar(
                        ft.Text(f"Fee assigned successfully to student!"),
                        bgcolor=ft.Colors.GREEN_600,
                    )
                    self.app_page.snack_bar.open = True
                    self.load_data()
                else:
                    self.app_page.snack_bar = ft.SnackBar(ft.Text(f"Error: {msg}"), bgcolor=ft.Colors.RED_600)
                    self.app_page.snack_bar.open = True
                    self._safe_update()
            except Exception as ex:
                self.app_page.snack_bar = ft.SnackBar(ft.Text(f"Invalid input: {ex}"), bgcolor=ft.Colors.RED_600)
                self.app_page.snack_bar.open = True
                self._safe_update()

        dlg = ft.AlertDialog(
            title=ft.Row([
                ft.Icon(ft.Icons.ADD_CARD_ROUNDED, color=ft.Colors.INDIGO_600, size=18),
                ft.Text("Assign Fee to Student", weight=ft.FontWeight.BOLD, size=14),
            ], spacing=6),
            content=ft.Container(
                content=ft.Column(
                    controls=[student_select, amt_field, due_date_field],
                    spacing=10,
                ),
                width=380,
                height=220,
            ),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: setattr(dlg, "open", False) or self._safe_update()),
                ft.FilledButton(
                    "Assign Fee",
                    bgcolor=ft.Colors.INDIGO_600,
                    color=ft.Colors.WHITE,
                    on_click=save_new_fee,
                ),
            ],
        )

        self.app_page.overlay.append(dlg)
        dlg.open = True
        self._safe_update()

    # ── MODAL: VIEW RECEIPT SLIP & DOWNLOAD ────────────────────────────────
    
    def _on_export_csv(self, _):
        try:
            import os
            csv_path = export_fees_ledger_csv(actor=self.user)
            filename = os.path.basename(csv_path)
            is_web = getattr(self.app_page, "web", False)
            if is_web:
                self.app_page.launch_url(f"/downloads/{filename}")
                self.app_page.snack_bar = ft.SnackBar(ft.Text(f"✓ Official Ledger CSV exported: {filename}"), bgcolor=ft.Colors.GREEN_600)
            else:
                self.app_page.snack_bar = ft.SnackBar(ft.Text(f"✓ Ledger CSV saved: {csv_path}"), bgcolor=ft.Colors.GREEN_600)
            self.app_page.snack_bar.open = True
            self.app_page.update()
        except Exception as e:
            self.app_page.snack_bar = ft.SnackBar(ft.Text(f"Export error: {e}"), bgcolor=ft.Colors.RED_600)
            self.app_page.snack_bar.open = True
            self.app_page.update()

    def _send_bulk_reminders(self, _):
        try:
            count, msg = send_bulk_defaulter_reminders(actor=self.user)
            self.app_page.snack_bar = ft.SnackBar(ft.Text(f"✓ {msg}"), bgcolor=ft.Colors.GREEN_600 if count > 0 else ft.Colors.BLUE_600)
            self.app_page.snack_bar.open = True
            self.app_page.update()
        except Exception as e:
            self.app_page.snack_bar = ft.SnackBar(ft.Text(f"Notice dispatch failed: {e}"), bgcolor=ft.Colors.RED_600)
            self.app_page.snack_bar.open = True
            self.app_page.update()

    def _open_receipt_voucher(self, record):
        from flet_views.fees_view import FeesSubView
        fees_helper = FeesSubView(self.app_page, self.user)
        fees_helper._open_receipt_voucher(record)

    def _toast(self, message: str, ok: bool = True):
        if not self.app_page:
            return
        sb = ft.SnackBar(
            ft.Text(message, color=ft.Colors.WHITE),
            bgcolor=ft.Colors.GREEN_700 if ok else ft.Colors.RED_700,
        )
        if hasattr(self.app_page, "show_dialog"):
            self.app_page.show_dialog(sb)
        else:
            self.app_page.snack_bar = sb
            sb.open = True
            self.app_page.update()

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

    def _build_finance_ops_tab(self, colors: dict) -> ft.Control:
        # 1. Action buttons bar
        ops_buttons = ft.Row([
            ft.FilledButton(
                content=ft.Row([ft.Icon(ft.Icons.CALENDAR_MONTH_ROUNDED, size=14), ft.Text("Run Monthly Fee Batch", size=11, weight=ft.FontWeight.BOLD)], spacing=4),
                style=ft.ButtonStyle(bgcolor=ft.Colors.INDIGO_600, color=ft.Colors.WHITE, shape=ft.RoundedRectangleBorder(radius=8)),
                on_click=lambda _: self._open_batch_fees_dialog(colors),
            ),
            ft.FilledButton(
                content=ft.Row([ft.Icon(ft.Icons.PERCENT_ROUNDED, size=14), ft.Text("Late Fee Penalties", size=11, weight=ft.FontWeight.BOLD)], spacing=4),
                style=ft.ButtonStyle(bgcolor=ft.Colors.AMBER_700, color=ft.Colors.WHITE, shape=ft.RoundedRectangleBorder(radius=8)),
                on_click=lambda _: self._open_late_fees_dialog(colors),
            ),
            ft.FilledButton(
                content=ft.Row([ft.Icon(ft.Icons.BALANCE_ROUNDED, size=14), ft.Text("Reconcile Cash & Bank", size=11, weight=ft.FontWeight.BOLD)], spacing=4),
                style=ft.ButtonStyle(bgcolor=ft.Colors.TEAL_700, color=ft.Colors.WHITE, shape=ft.RoundedRectangleBorder(radius=8)),
                on_click=lambda _: self._open_reconcile_dialog(colors),
            ),
            ft.FilledButton(
                content=ft.Row([ft.Icon(ft.Icons.CURRENCY_EXCHANGE_ROUNDED, size=14), ft.Text("Request Fee Refund", size=11, weight=ft.FontWeight.BOLD)], spacing=4),
                style=ft.ButtonStyle(bgcolor=ft.Colors.DEEP_ORANGE_600, color=ft.Colors.WHITE, shape=ft.RoundedRectangleBorder(radius=8)),
                on_click=lambda _: self._open_refund_dialog(colors),
            ),
        ], spacing=8, wrap=True)

        # 2. Budget vs Actual Department Analysis
        budget_data = get_budget_vs_actual_analysis(self.user)
        budget_rows = []
        for cat in budget_data.get("categories", []):
            is_over = cat.get("status") == "Over Budget"
            col = ft.Colors.RED_600 if is_over else ft.Colors.GREEN_600
            budget_rows.append(
                ft.Container(
                    content=ft.Row([
                        ft.Text(cat.get("category", ""), size=11, weight=ft.FontWeight.W_600, color=colors["text"], expand=3),
                        ft.Text(f"Budget: ₹{cat.get('budget_amount', 0):,.0f}", size=10.5, color=colors["text_muted"], expand=2),
                        ft.Text(f"Actual: ₹{cat.get('actual_amount', 0):,.0f}", size=10.5, weight=ft.FontWeight.BOLD, color=colors["text"], expand=2),
                        ft.Text(f"{cat.get('utilization_pct', 0):.1f}% ({cat.get('status', '')})", size=10, weight=ft.FontWeight.BOLD, color=col, expand=2, text_align=ft.TextAlign.RIGHT),
                    ]),
                    padding=ft.Padding.symmetric(horizontal=8, vertical=6),
                    border=ft.Border(bottom=ft.BorderSide(1, colors["border"])),
                )
            )

        # 3. Reconciliation History
        recons = get_bank_reconciliation_history(self.user)
        recon_rows = []
        for rc in recons[:6]:
            st = rc.get("status", "Balanced")
            col = ft.Colors.GREEN_600 if st == "Balanced" else ft.Colors.AMBER_600
            recon_rows.append(
                ft.Container(
                    content=ft.Row([
                        ft.Column([
                            ft.Text(f"{rc.get('date', '')} • Bank: ₹{float(rc.get('bank_balance', 0)):,.0f} | Cash Book: ₹{float(rc.get('cash_book_balance', 0)):,.0f}", size=10.5, weight=ft.FontWeight.BOLD, color=colors["text"]),
                            ft.Text(f"Diff: ₹{float(rc.get('difference', 0)):,.0f} • {rc.get('notes', '')}", size=9.5, color=colors["text_muted"]),
                        ], spacing=1, expand=True),
                        ft.Text(st.upper(), size=9, weight=ft.FontWeight.BOLD, color=col),
                    ]),
                    padding=8,
                    border_radius=6,
                    bgcolor=colors["surface_alt"],
                    border=ft.Border.all(1, colors["border"]),
                )
            )
        if not recon_rows:
            recon_rows.append(ft.Text("No bank/cash reconciliations logged yet.", size=11, color=colors["text_muted"]))

        # 4. Fee Refunds Queue
        refunds = get_fee_refund_requests(self.user)
        refund_rows = []
        for rf in refunds[:8]:
            st = rf.get("status", "Pending")
            col = ft.Colors.GREEN_600 if st == "Approved" else ft.Colors.RED_500 if st == "Rejected" else ft.Colors.AMBER_600
            refund_rows.append(
                ft.Container(
                    content=ft.Row([
                        ft.Column([
                            ft.Text(f"{rf.get('student_name', '')} ({rf.get('student_code', '')}) • ₹{float(rf.get('amount', 0)):,.0f}", size=10.5, weight=ft.FontWeight.BOLD, color=colors["text"]),
                            ft.Text(f"Reason: {rf.get('reason', '')} • Requested: {str(rf.get('created_at', ''))[:10]}", size=9.5, color=colors["text_muted"]),
                        ], spacing=1, expand=True),
                        ft.Text(st.upper(), size=9, weight=ft.FontWeight.BOLD, color=col),
                    ]),
                    padding=8,
                    border_radius=6,
                    bgcolor=colors["surface_alt"],
                    border=ft.Border.all(1, colors["border"]),
                )
            )
        if not refund_rows:
            refund_rows.append(ft.Text("No student fee refund requests pending.", size=11, color=colors["text_muted"]))

        return ft.Container(
            content=ft.Column([
                ops_buttons,
                ft.Divider(height=1, color=colors["border"]),
                ft.Text(
                    f"Budget vs Actual Expenditure (Total Budget: ₹{budget_data.get('total_budget', 0):,.0f} | Spent: ₹{budget_data.get('total_actual', 0):,.0f} | Variance: ₹{budget_data.get('total_variance', 0):,.0f})",
                    size=12, weight=ft.FontWeight.BOLD, color=colors["text"],
                ),
                ft.Column(budget_rows, spacing=2),
                ft.Divider(height=1, color=colors["border"]),
                ft.Row([
                    ft.Container(
                        content=ft.Column([
                            ft.Text("Bank & Cash Reconciliations", size=12, weight=ft.FontWeight.BOLD, color=colors["text"]),
                            ft.Column(recon_rows, spacing=6),
                        ], spacing=8),
                        expand=True,
                    ),
                    ft.Container(
                        content=ft.Column([
                            ft.Text("Fee Refund Queue (Routes to Owner Approval)", size=12, weight=ft.FontWeight.BOLD, color=colors["text"]),
                            ft.Column(refund_rows, spacing=6),
                        ], spacing=8),
                        expand=True,
                    ),
                ], spacing=14, vertical_alignment=ft.CrossAxisAlignment.START),
            ], spacing=12),
            padding=14,
            border_radius=12,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, colors["border"]),
        )

    def _open_batch_fees_dialog(self, colors: dict):
        now_month = datetime.now().strftime("%Y-%m")
        default_due = (datetime.now() + timedelta(days=10)).strftime("%Y-%m-%d")
        month_f = ft.TextField(label="Billing Cycle (YYYY-MM)", value=now_month, dense=True)
        amt_f = ft.TextField(label="Monthly Hostel Fee (₹)", value="12000", keyboard_type=ft.KeyboardType.NUMBER, dense=True)
        due_f = ft.TextField(label="Due Date (YYYY-MM-DD)", value=default_due, dense=True)

        def _submit(_):
            try:
                amt = float(amt_f.value or 12000)
            except ValueError:
                amt = 12000.0
            cnt, msg = generate_monthly_fees_batch(self.user, month_year=(month_f.value or now_month).strip(), amount=amt, due_date=(due_f.value or default_due).strip())
            self._close_dlg(dlg)
            self._toast(msg, ok=cnt >= 0)
            self.load_data()

        dlg = ft.AlertDialog(
            title=ft.Text("Automated Monthly Fee Batch Generation", weight=ft.FontWeight.BOLD),
            content=ft.Container(ft.Column([
                ft.Text("Generates monthly fee invoices for all Active students who have not yet been billed for this cycle.", size=11, color=colors["text_muted"]),
                month_f, amt_f, due_f,
            ], spacing=8, tight=True), width=380),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dlg(dlg)),
                ft.FilledButton("Generate Invoices", on_click=_submit, bgcolor=ft.Colors.INDIGO_600, color=ft.Colors.WHITE),
            ],
        )
        self._open_dlg(dlg)

    def _open_late_fees_dialog(self, colors: dict):
        penalties = calculate_late_fees(self.user, grace_days=5, daily_penalty_rate=50.0)
        rows = []
        for p in penalties[:15]:
            rows.append(
                ft.Container(
                    content=ft.Row([
                        ft.Column([
                            ft.Text(f"{p.get('student_name', '')} ({p.get('student_code', '')}) • Inv {p.get('invoice_no', '')}", size=11, weight=ft.FontWeight.BOLD),
                            ft.Text(f"Due Date: {p.get('due_date', '')} • {p.get('overdue_days', 0)} days past grace • Pending: ₹{float(p.get('pending_amount', 0)):,.0f}", size=9.5, color=colors["text_muted"]),
                        ], spacing=1, expand=True),
                        ft.Text(f"+₹{float(p.get('calculated_late_fee', 0)):,.0f}", size=11, weight=ft.FontWeight.BOLD, color=ft.Colors.RED_600),
                    ]),
                    padding=8,
                    border_radius=6,
                    bgcolor=colors["surface_alt"],
                )
            )
        if not rows:
            rows.append(ft.Text("No overdue accounts exceed the 5-day grace period.", size=11, color=colors["text_muted"]))
        dlg = ft.AlertDialog(
            title=ft.Text("Configurable Late Fee Assessment (₹50/day after 5d grace)", size=14, weight=ft.FontWeight.BOLD),
            content=ft.Container(ft.Column(rows, spacing=6, scroll=ft.ScrollMode.AUTO), width=460, height=300),
            actions=[ft.TextButton("Close", on_click=lambda _: self._close_dlg(dlg))],
        )
        self._open_dlg(dlg)

    def _open_reconcile_dialog(self, colors: dict):
        bank_f = ft.TextField(label="Closing Bank Balance (₹)", value="250000", keyboard_type=ft.KeyboardType.NUMBER, dense=True)
        cash_f = ft.TextField(label="Physical Cash Drawer Balance (₹)", value="15000", keyboard_type=ft.KeyboardType.NUMBER, dense=True)
        notes_f = ft.TextField(label="Reconciliation Audit Notes", value="Daily Cashier Reconciliation", dense=True)

        def _submit(_):
            try:
                b = float(bank_f.value or 0)
                c = float(cash_f.value or 0)
            except ValueError:
                self._toast("Invalid numeric balance entered.", False)
                return
            res = reconcile_bank_and_cash(self.user, b, c, (notes_f.value or "").strip())
            self._close_dlg(dlg)
            self._toast(f"Reconciliation logged: {res.get('status', 'Recorded')} (Diff: ₹{res.get('difference', 0):,.2f})")
            self.load_data()

        dlg = ft.AlertDialog(
            title=ft.Text("Cash & Bank Reconciliation", weight=ft.FontWeight.BOLD),
            content=ft.Container(ft.Column([bank_f, cash_f, notes_f], spacing=8, tight=True), width=380),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dlg(dlg)),
                ft.FilledButton("Commit Reconciliation", on_click=_submit, bgcolor=ft.Colors.TEAL_700, color=ft.Colors.WHITE),
            ],
        )
        self._open_dlg(dlg)

    def _open_refund_dialog(self, colors: dict):
        code_f = ft.TextField(label="Student ID (e.g. STU005)", dense=True)
        amt_f = ft.TextField(label="Refund Amount (₹)", value="1000", keyboard_type=ft.KeyboardType.NUMBER, dense=True)
        reason_f = ft.TextField(label="Refund Justification", multiline=True, min_lines=2, dense=True)

        def _submit(_):
            try:
                amt = float(amt_f.value or 0)
            except ValueError:
                amt = 0.0
            ok, msg = request_fee_refund(self.user, (code_f.value or "").strip(), amt, (reason_f.value or "").strip())
            self._close_dlg(dlg)
            self._toast(msg, ok=ok)
            if ok:
                self.load_data()

        dlg = ft.AlertDialog(
            title=ft.Text("Request Student Fee Refund (Owner Approval Required)", size=14, weight=ft.FontWeight.BOLD),
            content=ft.Container(ft.Column([code_f, amt_f, reason_f], spacing=8, tight=True), width=380),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dlg(dlg)),
                ft.FilledButton("Submit Refund Request", on_click=_submit, bgcolor=ft.Colors.DEEP_ORANGE_600, color=ft.Colors.WHITE),
            ],
        )
        self._open_dlg(dlg)
