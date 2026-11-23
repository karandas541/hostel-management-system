"""Modern SaaS Fee & Payment Tracker View built with Flet."""

import flet as ft
from services.fee_service import (
    get_all_fees,
    make_payment,
    add_fee,
    get_next_receipt_number,
    get_unified_fee_records,
)
from flet_views.theme import get_colors, attach_date_picker, build_responsive_table
from datetime import datetime, timedelta


class FeesSubView(ft.Column):
    def __init__(self, page: ft.Page, user: dict):
        super().__init__()
        self.app_page = page
        self.user = user
        self.expand = True
        self.spacing = 16

        self.all_fees = []
        self.all_records = []

        self.kpi_container = ft.Row(spacing=14)
        self.search_field = ft.TextField(
            hint_text="Search by student name, student ID, invoice (INV-...), receipt (#100xx), or payment mode...",
            prefix_icon=ft.Icons.SEARCH_ROUNDED,
            border_radius=8,
            expand=True,
            dense=True,
            on_change=self._on_search_change,
        )
        self.table_rows_container = ft.Column(scroll=ft.ScrollMode.AUTO, expand=True)

        self.table_container = ft.Column(
            controls=[
                self.kpi_container,
                ft.Divider(height=10, color=ft.Colors.TRANSPARENT),
                ft.Row([self.search_field], spacing=10),
                ft.Divider(height=10, color=ft.Colors.TRANSPARENT),
                self.table_rows_container,
            ],
            scroll=ft.ScrollMode.AUTO,
            expand=True,
        )

        self.controls = [
            self._build_header(),
            ft.Container(
                content=self.table_container,
                expand=True,
                padding=16,
                border_radius=14,
                bgcolor=get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)["surface"],
                border=ft.Border.all(1, get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)["border"]),
            ),
        ]
        self.load_data()

    def _build_header(self) -> ft.Control:
        is_accountant = self.user.get("role") == "accountant"
        return ft.Row(
            controls=[
                ft.Column(
                    controls=[
                        ft.Text("Fee Management & Receipts", size=15, weight=ft.FontWeight.BOLD),
                        ft.Text("Unified ledger: Every payment has its own distinct receipt with continuous auto-numbering", size=10, color=get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)["text_muted"]),
                    ],
                    spacing=2,
                    expand=True,
                ),
                ft.FilledButton(
                    content=ft.Row(
                        controls=[
                            ft.Icon(ft.Icons.ADD_CARD_ROUNDED, size=13, color=ft.Colors.WHITE),
                            ft.Text("Assign Fee", size=11, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                        ],
                        spacing=6,
                    ),
                    style=ft.ButtonStyle(
                        bgcolor=ft.Colors.INDIGO_600,
                        shape=ft.RoundedRectangleBorder(radius=10),
                        padding=ft.Padding.symmetric(horizontal=10, vertical=6),
                    ),
                    visible=is_accountant,
                    on_click=self._open_add_fee_dialog,
                ),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

    def _build_kpi_card(self, title: str, value: str, icon, icon_color, colors: dict) -> ft.Control:
        return ft.Container(
            content=ft.Row(
                controls=[
                    ft.Container(
                        content=ft.Icon(icon, size=15, color=icon_color),
                        width=28,
                        height=28,
                        border_radius=6,
                        bgcolor=ft.Colors.with_opacity(0.12, icon_color),
                        alignment=ft.Alignment.CENTER,
                    ),
                    ft.Column(
                        controls=[
                            ft.Text(title, size=9.5, weight=ft.FontWeight.W_500, color=colors["text_muted"]),
                            ft.Text(value, size=13.5, weight=ft.FontWeight.BOLD),
                        ],
                        spacing=1,
                    ),
                ],
                spacing=12,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            padding=ft.Padding.symmetric(horizontal=10, vertical=6),
            border_radius=10,
            bgcolor=colors["surface_alt"],
            border=ft.Border.all(1, colors["border"]),
            expand=True,
        )

    def _filter_and_render_table(self):
        colors = get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)
        is_admin = self.user.get("role") in ("admin", "owner")
        query = (self.search_field.value or "").strip().lower()

        filtered_records = []
        for r in self.all_records:
            # r: (payment_id, receipt_number, fee_id, student_id, student_name, amount_paid, payment_mode, payment_date, invoice_total, invoice_status, remaining_pending, record_type)
            if not query:
                filtered_records.append(r)
            else:
                search_blob = f"{r[1] or ''} INV-{r[2]:04d} {r[3]} {r[4]} {r[6]} {r[9]}".lower()
                if query in search_blob:
                    filtered_records.append(r)

        table_control = self._render_unified_table(filtered_records, is_admin, colors)
        self.table_rows_container.controls = [table_control]

    def _on_search_change(self, e):
        self._filter_and_render_table()
        self.table_rows_container.update()

    def load_data(self):
        colors = get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)
        try:
            self.all_fees = get_all_fees(actor=self.user)
            self.all_records = get_unified_fee_records(actor=self.user)

            total_invoiced = sum(f[3] for f in self.all_fees) if self.all_fees else 0.0
            total_paid = sum(f[6] for f in self.all_fees) if self.all_fees else 0.0
            total_pending = sum(f[7] for f in self.all_fees) if self.all_fees else 0.0
            total_receipts = sum(1 for r in self.all_records if r[11] == "receipt")

            self.kpi_container.controls = [
                self._build_kpi_card("Total Invoiced", f"₹{total_invoiced:,.2f}", ft.Icons.RECEIPT_LONG_ROUNDED, ft.Colors.INDIGO_400, colors),
                self._build_kpi_card("Total Collected / Paid", f"₹{total_paid:,.2f}", ft.Icons.CHECK_CIRCLE_OUTLINE_ROUNDED, ft.Colors.GREEN_500, colors),
                self._build_kpi_card("Pending Balance", f"₹{total_pending:,.2f}", ft.Icons.PENDING_ACTIONS_ROUNDED, ft.Colors.RED_500 if total_pending > 0 else ft.Colors.GREEN_500, colors),
                self._build_kpi_card("Receipts Issued", f"{total_receipts} Receipts", ft.Icons.RECEIPT_ROUNDED, ft.Colors.AMBER_500, colors),
            ]

            self._filter_and_render_table()
            self.app_page.update()
        except Exception as err:
            self.table_rows_container.controls = [ft.Text(f"Error loading fee records: {err}", color=ft.Colors.RED_400)]
            self.app_page.update()

    def _render_unified_table(self, records: list, is_admin: bool, colors: dict) -> ft.Control:
        if not records:
            return ft.Container(
                content=ft.Text("No fee or receipt records found.", color=colors["text_muted"]),
                alignment=ft.Alignment.CENTER,
                padding=40,
            )

        rows = []
        for r in records:
            # (payment_id, receipt_number, fee_id, student_id, student_name, amount_paid, payment_mode, payment_date, invoice_total, invoice_status, remaining_pending, record_type)
            pid, rcpt_no, fee_id, stu_code, stu_name, amt_paid, pmode, pdate, inv_total, inv_status, remaining_pending, rtype = r

            if rtype == "receipt":
                rcpt_badge = ft.Container(
                    content=ft.Row([
                        ft.Icon(ft.Icons.RECEIPT_ROUNDED, size=11, color=ft.Colors.GREEN_600),
                        ft.Text(f"#{rcpt_no}", size=10.5, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_600, no_wrap=True),
                    ], spacing=3, tight=True),
                    padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                    border_radius=6,
                    bgcolor=ft.Colors.with_opacity(0.12, ft.Colors.GREEN_600),
                )
                amt_paid_ctrl = ft.Text(f"₹{amt_paid:,.0f}", weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_600, size=11, no_wrap=True)
                mode_color = ft.Colors.INDIGO_400 if pmode != "Cash" else ft.Colors.AMBER_500
                mode_chip = ft.Container(
                    content=ft.Text(pmode or "UPI", size=9, weight=ft.FontWeight.BOLD, color=mode_color, no_wrap=True),
                    padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                    border_radius=6,
                    bgcolor=ft.Colors.with_opacity(0.12, mode_color),
                )
                status_color = ft.Colors.GREEN_500 if remaining_pending <= 0 else ft.Colors.AMBER_500
                status_label = "Paid" if remaining_pending <= 0 else "Partial"
                status_chip = ft.Container(
                    content=ft.Text(status_label, size=9, weight=ft.FontWeight.BOLD, color=status_color, no_wrap=True),
                    padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                    border_radius=6,
                    bgcolor=ft.Colors.with_opacity(0.12, status_color),
                )

                action_cell = ft.Container(
                    content=ft.Row([
                        ft.Icon(ft.Icons.RECEIPT_LONG_ROUNDED, size=11, color=ft.Colors.GREEN_600),
                        ft.Text("View Slip", size=10, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_600, no_wrap=True),
                    ], spacing=3, tight=True, alignment=ft.MainAxisAlignment.CENTER),
                    padding=ft.Padding.symmetric(horizontal=6, vertical=3),
                    border_radius=6,
                    border=ft.Border.all(1, ft.Colors.GREEN_600),
                    bgcolor=ft.Colors.with_opacity(0.08, ft.Colors.GREEN_600),
                    width=84,
                    alignment=ft.Alignment.CENTER,
                    ink=True,
                    on_click=lambda _, item=r: self._open_receipt_voucher(item),
                )
                pending_ctrl = ft.Text("—", color=colors["text_muted"], size=11, no_wrap=True)

            else:
                # Pending invoice with uncollected dues
                rcpt_badge = ft.Container(
                    content=ft.Row([
                        ft.Icon(ft.Icons.PENDING_ACTIONS_ROUNDED, size=11, color=ft.Colors.AMBER_600),
                        ft.Text("Pending", size=10, weight=ft.FontWeight.BOLD, color=ft.Colors.AMBER_600, no_wrap=True),
                    ], spacing=3, tight=True),
                    padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                    border_radius=6,
                    bgcolor=ft.Colors.with_opacity(0.12, ft.Colors.AMBER_600),
                )
                amt_paid_ctrl = ft.Text("—", color=colors["text_muted"], size=11, no_wrap=True)
                mode_chip = ft.Container(
                    content=ft.Text("Unpaid", size=9, weight=ft.FontWeight.BOLD, color=ft.Colors.RED_400, no_wrap=True),
                    padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                    border_radius=6,
                    bgcolor=ft.Colors.with_opacity(0.12, ft.Colors.RED_400),
                )
                status_chip = ft.Container(
                    content=ft.Text("Pending", size=9, weight=ft.FontWeight.BOLD, color=ft.Colors.RED_500, no_wrap=True),
                    padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                    border_radius=6,
                    bgcolor=ft.Colors.with_opacity(0.12, ft.Colors.RED_500),
                    alignment=ft.Alignment.CENTER,
                )

                pending_color = ft.Colors.RED_500 if remaining_pending > 0 else colors["text_muted"]
                pending_ctrl = ft.Text(f"₹{remaining_pending:,.0f}", color=pending_color, weight=ft.FontWeight.BOLD, size=11, no_wrap=True)

                is_accountant = self.user.get("role") == "accountant"
                if is_accountant:
                    action_cell = ft.Container(
                        content=ft.Row([
                            ft.Icon(ft.Icons.PAYMENTS_ROUNDED, size=11, color=ft.Colors.WHITE),
                            ft.Text("Collect", size=10, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE, no_wrap=True),
                        ], spacing=3, tight=True, alignment=ft.MainAxisAlignment.CENTER),
                        padding=ft.Padding.symmetric(horizontal=8, vertical=4),
                        border_radius=6,
                        bgcolor=ft.Colors.GREEN_600,
                        width=84,
                        alignment=ft.Alignment.CENTER,
                        ink=True,
                        on_click=lambda _, fid=fee_id, pamt=remaining_pending: self._open_payment_dialog(fid, pamt),
                    )
                elif self.user.get("role") in ("admin", "owner"):
                    action_cell = ft.Container(
                        content=ft.Row([
                            ft.Icon(ft.Icons.LOCK_CLOCK_ROUNDED, size=10, color=ft.Colors.AMBER_600),
                            ft.Text("Accounts", size=9.5, weight=ft.FontWeight.W_500, color=ft.Colors.AMBER_600, no_wrap=True),
                        ], spacing=2, tight=True, alignment=ft.MainAxisAlignment.CENTER),
                        padding=ft.Padding.symmetric(horizontal=5, vertical=2),
                        border_radius=6,
                        bgcolor=ft.Colors.with_opacity(0.08, ft.Colors.AMBER_600),
                        width=84,
                        alignment=ft.Alignment.CENTER,
                    )
                else:
                    action_cell = ft.Text("Awaiting Accounts", size=9.5, color=colors["text_muted"], no_wrap=True)

            cells = [
                rcpt_badge,
                ft.Text(f"INV-{fee_id:04d}", size=11, weight=ft.FontWeight.BOLD, no_wrap=True),
                ft.Text(f"{stu_name} ({stu_code})", size=10.5, weight=ft.FontWeight.W_500, no_wrap=True, overflow=ft.TextOverflow.ELLIPSIS),
                amt_paid_ctrl,
                pending_ctrl,
                mode_chip,
                ft.Text(pdate or "—", size=10, color=colors["text_muted"], no_wrap=True),
                status_chip,
                action_cell,
            ]
            rows.append(cells)

        columns = [
            {"title": "RECEIPT #", "weight": 11},
            {"title": "INVOICE #", "weight": 10},
            {"title": "STUDENT", "weight": 18},
            {"title": "AMOUNT PAID", "weight": 11},
            {"title": "PENDING", "weight": 10},
            {"title": "MODE", "weight": 8},
            {"title": "DATE", "weight": 10},
            {"title": "STATUS", "weight": 9, "alignment": ft.Alignment.CENTER},
            {"title": "ACTION", "weight": 13, "alignment": ft.Alignment.CENTER},
        ]

        return build_responsive_table(
            columns=columns,
            rows=rows,
            colors=colors,
            empty_message="No fee or receipt records found.",
            min_width=860,
        )

    def _open_payment_dialog(self, fee_id: int, pending_amount: float):
        if self.user.get("role") != "accountant":
            self.app_page.snack_bar = ft.SnackBar(ft.Text("Only the Hostel Accountant can collect fees."), bgcolor=ft.Colors.RED_600)
            self.app_page.snack_bar.open = True
            self.app_page.update()
            return
        next_receipt = get_next_receipt_number()
        amt_field = ft.TextField(label="Payment Amount (₹)", value=f"{pending_amount:.2f}", border_radius=8)
        mode_dropdown = ft.Dropdown(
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
        )
        receipt_field = ft.TextField(
            label="New Receipt # (Auto-Generated)",
            value=next_receipt,
            hint_text=f"Auto continuous #{next_receipt}",
            border_radius=8,
            prefix_icon=ft.Icons.RECEIPT_LONG_ROUNDED,
        )

        dlg = ft.AlertDialog(
            title=ft.Row([
                ft.Icon(ft.Icons.PAYMENTS_ROUNDED, color=ft.Colors.GREEN_600),
                ft.Text(f"Record Payment (INV-{fee_id:04d})", weight=ft.FontWeight.BOLD),
            ], spacing=8),
            content=ft.Container(
                content=ft.Column([
                    ft.Text(
                        "Every payment amount creates a brand-new distinct receipt.",
                        size=11,
                        color=get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)["text_muted"],
                    ),
                    amt_field,
                    mode_dropdown,
                    receipt_field,
                ], spacing=10),
                width=360,
                height=260,
            ),
            actions=[
                ft.TextButton(content="Cancel", on_click=lambda _: self._close_dialog(dlg)),
                ft.FilledButton(
                    "Confirm & Issue Receipt",
                    bgcolor=ft.Colors.GREEN_600,
                    color=ft.Colors.WHITE,
                    on_click=lambda _: self._submit_payment(dlg, fee_id, amt_field.value, mode_dropdown.value, receipt_field.value),
                ),
            ],
        )
        self.app_page.overlay.append(dlg)
        dlg.open = True
        self.app_page.update()

    def _submit_payment(self, dlg, fee_id, amount, mode, receipt):
        try:
            amt = float(amount)
            rcpt = receipt.strip() if receipt and receipt.strip() else None
            success, msg = make_payment(
                fee_id=fee_id,
                amount=amt,
                payment_mode=mode,
                receipt_number=rcpt,
                actor=self.user,
            )
            if success:
                dlg.open = False
                self.load_data()
                self.app_page.snack_bar = ft.SnackBar(ft.Text(f"✓ {msg}"), bgcolor=ft.Colors.GREEN_600)
                self.app_page.snack_bar.open = True
            else:
                self.app_page.snack_bar = ft.SnackBar(ft.Text(f"Failed: {msg}"), bgcolor=ft.Colors.RED_600)
                self.app_page.snack_bar.open = True
        except Exception as e:
            self.app_page.snack_bar = ft.SnackBar(ft.Text(f"Error: {e}"), bgcolor=ft.Colors.RED_600)
            self.app_page.snack_bar.open = True
        self.app_page.update()

    def _open_receipt_voucher(self, receipt_data: tuple):
        colors = get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)
        pid, rcpt_no, fee_id, stu_code, stu_name, amt, pmode, pdate, inv_total, inv_status, remaining_pending, rtype = receipt_data

        voucher_content = ft.Container(
            content=ft.Column(
                controls=[
                    # Header
                    ft.Container(
                        content=ft.Column([
                            ft.Row([
                                ft.Icon(ft.Icons.APARTMENT_ROUNDED, size=20, color=ft.Colors.INDIGO_600),
                                ft.Text("HOSTEL MANAGEMENT SYSTEM", size=13, weight=ft.FontWeight.BOLD, color=ft.Colors.INDIGO_600),
                            ], spacing=6, alignment=ft.MainAxisAlignment.CENTER),
                            ft.Text("OFFICIAL PAYMENT RECEIPT", size=10, weight=ft.FontWeight.W_500, color=colors["text_muted"]),
                        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=2),
                        alignment=ft.Alignment.CENTER,
                        padding=ft.Padding.only(bottom=6),
                    ),
                    ft.Divider(height=1, color=colors["border"]),

                    # Details Grid
                    ft.Row([
                        ft.Text("Receipt No:", size=11, color=colors["text_muted"]),
                        ft.Container(expand=True),
                        ft.Text(f"#{rcpt_no}", size=12, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_600),
                    ]),
                    ft.Row([
                        ft.Text("Invoice Ref:", size=11, color=colors["text_muted"]),
                        ft.Container(expand=True),
                        ft.Text(f"INV-{fee_id:04d}", size=11, weight=ft.FontWeight.W_600),
                    ]),
                    ft.Row([
                        ft.Text("Student Name:", size=11, color=colors["text_muted"]),
                        ft.Container(expand=True),
                        ft.Text(f"{stu_name}", size=11, weight=ft.FontWeight.W_600),
                    ]),
                    ft.Row([
                        ft.Text("Student ID:", size=11, color=colors["text_muted"]),
                        ft.Container(expand=True),
                        ft.Text(f"{stu_code}", size=11, color=colors["text_muted"]),
                    ]),
                    ft.Row([
                        ft.Text("Payment Mode:", size=11, color=colors["text_muted"]),
                        ft.Container(expand=True),
                        ft.Text(f"{pmode}", size=11, weight=ft.FontWeight.W_500),
                    ]),
                    ft.Row([
                        ft.Text("Transaction Date:", size=11, color=colors["text_muted"]),
                        ft.Container(expand=True),
                        ft.Text(f"{pdate}", size=10.5, color=colors["text_muted"]),
                    ]),

                    ft.Divider(height=1, color=colors["border"]),

                    # Amount Paid Box
                    ft.Container(
                        content=ft.Row([
                            ft.Text("Amount Paid:", size=12, weight=ft.FontWeight.BOLD),
                            ft.Container(expand=True),
                            ft.Text(f"₹{amt:,.2f}", size=16, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_600),
                        ]),
                        padding=ft.Padding.symmetric(horizontal=12, vertical=8),
                        border_radius=8,
                        bgcolor=ft.Colors.with_opacity(0.1, ft.Colors.GREEN_600),
                    ),

                    ft.Row([
                        ft.Text("Remaining Due Balance:", size=11, color=colors["text_muted"]),
                        ft.Container(expand=True),
                        ft.Text(f"₹{remaining_pending:,.2f}", size=11, weight=ft.FontWeight.BOLD, color=ft.Colors.RED_500 if remaining_pending > 0 else ft.Colors.GREEN_600),
                    ]),

                    ft.Text("Status: Payment Verified & Recorded", size=10, color=ft.Colors.GREEN_600, weight=ft.FontWeight.W_500, text_align=ft.TextAlign.CENTER),
                    ft.Divider(height=1, color=colors["border"]),

                    # Action buttons embedded inside card (zero overlapping)
                    ft.Row(
                        controls=[
                            ft.OutlinedButton(
                                content=ft.Row(
                                    controls=[
                                        ft.Icon(ft.Icons.DOWNLOAD_ROUNDED, size=13, color=ft.Colors.INDIGO_600),
                                        ft.Text("Download Receipt", size=10.5, color=ft.Colors.INDIGO_600, weight=ft.FontWeight.BOLD),
                                    ],
                                    spacing=4,
                                    tight=True,
                                ),
                                style=ft.ButtonStyle(
                                    shape=ft.RoundedRectangleBorder(radius=6),
                                    padding=ft.Padding.symmetric(horizontal=10, vertical=6),
                                ),
                                on_click=lambda _: self._download_receipt_voucher(receipt_data),
                            ),
                            ft.FilledButton(
                                content=ft.Text("Close", size=10.5, weight=ft.FontWeight.BOLD),
                                bgcolor=ft.Colors.INDIGO_600,
                                style=ft.ButtonStyle(
                                    shape=ft.RoundedRectangleBorder(radius=6),
                                    padding=ft.Padding.symmetric(horizontal=16, vertical=6),
                                ),
                                on_click=lambda _: self._close_dialog(dlg),
                            ),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                ],
                spacing=8,
                tight=True,
            ),
            width=390,
            padding=ft.Padding.symmetric(horizontal=12, vertical=8),
        )

        dlg = ft.AlertDialog(
            title=ft.Row([
                ft.Icon(ft.Icons.VERIFIED_ROUNDED, color=ft.Colors.GREEN_600, size=18),
                ft.Text(f"Payment Receipt #{rcpt_no}", weight=ft.FontWeight.BOLD, size=14),
            ], spacing=6),
            content=voucher_content,
            content_padding=ft.Padding.symmetric(horizontal=16, vertical=12),
        )
        self.app_page.overlay.append(dlg)
        dlg.open = True
        self.app_page.update()

    def _download_receipt_voucher(self, receipt_data: tuple):
        pid, rcpt_no, fee_id, stu_code, stu_name, amt, pmode, pdate, inv_total, inv_status, remaining_pending, rtype = receipt_data
        default_filename = f"Payment_Receipt_{rcpt_no}.pdf"

        is_web = getattr(self.app_page, "web", False)
        if is_web:
            import os
            downloads_dir = os.path.abspath("assets/downloads")
            os.makedirs(downloads_dir, exist_ok=True)
            dest_path = os.path.join(downloads_dir, default_filename)
        else:
            from flet_views.reports_view import prompt_save_file
            dest_path = prompt_save_file(
                default_filename=default_filename,
                defaultextension=".pdf",
                filetypes=[("PDF Document (*.pdf)", "*.pdf"), ("All Files (*.*)", "*.*")],
            )
            if not dest_path:
                return

        try:
            import os
            from reportlab.lib.pagesizes import letter
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib import colors as r_colors

            doc = SimpleDocTemplate(dest_path, pagesize=letter, rightMargin=40, leftMargin=40, topMargin=40, bottomMargin=40)
            styles = getSampleStyleSheet()

            title_style = ParagraphStyle(
                'ReceiptTitle',
                parent=styles['Heading1'],
                fontSize=20,
                leading=24,
                textColor=r_colors.HexColor('#312E81'),
                alignment=1,
            )
            sub_style = ParagraphStyle(
                'ReceiptSub',
                parent=styles['Normal'],
                fontSize=11,
                leading=15,
                textColor=r_colors.HexColor('#6B7280'),
                alignment=1,
            )

            elements = []
            elements.append(Paragraph('<b>HOSTEL MANAGEMENT SYSTEM</b>', title_style))
            elements.append(Paragraph('Official Fee Payment Receipt · Verified Record', sub_style))
            elements.append(Spacer(1, 15))

            data = [
                ['Receipt Number:', f"#{rcpt_no}", 'Status:', 'VERIFIED & PAID'],
                ['Invoice Ref:', f"INV-{fee_id:04d}", 'Payment Mode:', str(pmode or 'Online')],
                ['Student Name:', str(stu_name or '—'), 'Student ID:', str(stu_code or '—')],
                ['Transaction Date:', str(pdate or '—'), 'Remaining Dues:', f"Rs. {float(remaining_pending or 0):,.2f}"],
                ['Total Amount Paid:', f"Rs. {float(amt or 0):,.2f}", '', ''],
            ]

            t = Table(data, colWidths=[120, 150, 110, 150])
            t.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,-1), r_colors.HexColor('#F8FAFC')),
                ('GRID', (0,0), (-1,-1), 0.5, r_colors.HexColor('#CBD5E1')),
                ('FONTNAME', (0,0), (-1,-1), 'Helvetica'),
                ('FONTSIZE', (0,0), (-1,-1), 10),
                ('TEXTCOLOR', (0,0), (0,-1), r_colors.HexColor('#475569')),
                ('TEXTCOLOR', (2,0), (2,-1), r_colors.HexColor('#475569')),
                ('FONTNAME', (0,-1), (1,-1), 'Helvetica-Bold'),
                ('TEXTCOLOR', (1,-1), (1,-1), r_colors.HexColor('#16A34A')),
                ('BOTTOMPADDING', (0,0), (-1,-1), 8),
                ('TOPPADDING', (0,0), (-1,-1), 8),
            ]))
            elements.append(t)
            elements.append(Spacer(1, 15))

            footer_style = ParagraphStyle(
                'ReceiptFooter',
                parent=styles['Normal'],
                fontSize=9,
                textColor=r_colors.HexColor('#94A3B8'),
                alignment=1,
            )
            elements.append(Paragraph('This is an official system-generated digital receipt for hostel accommodation dues. Generated on ' + datetime.now().strftime('%Y-%m-%d %H:%M:%S'), footer_style))

            doc.build(elements)
            if is_web:
                self.app_page.launch_url(f"/downloads/{default_filename}")
                self.app_page.snack_bar = ft.SnackBar(ft.Text(f"Receipt downloaded: {default_filename}"), bgcolor=ft.Colors.GREEN_600)
            else:
                self.app_page.snack_bar = ft.SnackBar(ft.Text(f"Receipt saved successfully to {os.path.basename(dest_path)}!"), bgcolor=ft.Colors.GREEN_600)
            self.app_page.snack_bar.open = True
            self.app_page.update()
        except Exception as e:
            self.app_page.snack_bar = ft.SnackBar(ft.Text(f"Failed to generate receipt: {e}"), bgcolor=ft.Colors.RED_600)
            self.app_page.snack_bar.open = True
            self.app_page.update()

    def _open_add_fee_dialog(self, _):
        if self.user.get("role") != "accountant":
            self.app_page.snack_bar = ft.SnackBar(ft.Text("Only the Hostel Accountant can assign new fees."), bgcolor=ft.Colors.RED_600)
            self.app_page.snack_bar.open = True
            self.app_page.update()
            return
        stu_id_field = ft.TextField(label="Student ID (e.g. STU001)", border_radius=8)
        amt_field = ft.TextField(label="Fee Amount (₹)", border_radius=8)
        default_due = (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d")
        due_date_field = ft.TextField(
            label="Due Date (YYYY-MM-DD)",
            value=default_due,
            hint_text="YYYY-MM-DD",
            border_radius=8,
            prefix_icon=ft.Icons.CALENDAR_MONTH_ROUNDED,
        )
        attach_date_picker(due_date_field, self.app_page, first_date=datetime(2020, 1, 1), last_date=datetime(2035, 12, 31))

        dlg = ft.AlertDialog(
            title=ft.Text("Assign New Fee", weight=ft.FontWeight.BOLD),
            content=ft.Container(
                content=ft.Column([stu_id_field, amt_field, due_date_field], spacing=10),
                width=340,
                height=220,
            ),
            actions=[
                ft.TextButton(content="Cancel", on_click=lambda _: self._close_dialog(dlg)),
                ft.FilledButton(
                    "Assign Fee",
                    bgcolor=ft.Colors.INDIGO_600,
                    color=ft.Colors.WHITE,
                    on_click=lambda _: self._save_new_fee(dlg, stu_id_field.value, amt_field.value, due_date_field.value),
                ),
            ],
        )
        self.app_page.overlay.append(dlg)
        dlg.open = True
        self.app_page.update()

    def _close_dialog(self, dlg):
        dlg.open = False
        self.app_page.update()

    def _save_new_fee(self, dlg, sid, amount, due_date):
        success, msg = add_fee(
            student_id=sid,
            amount=amount,
            due_date=due_date,
            actor=self.user,
        )
        if success:
            dlg.open = False
            self.load_data()
            self.app_page.snack_bar = ft.SnackBar(ft.Text("Fee assigned successfully!"), bgcolor=ft.Colors.GREEN_600)
            self.app_page.snack_bar.open = True
        else:
            self.app_page.snack_bar = ft.SnackBar(ft.Text(f"Failed: {msg}"), bgcolor=ft.Colors.RED_600)
            self.app_page.snack_bar.open = True
        self.app_page.update()
