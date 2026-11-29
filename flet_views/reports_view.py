"""Modern SaaS Reports & Analytics Export View built with Flet."""

import flet as ft
import csv
import os
from pathlib import Path
from services.student_service import get_all_students
from services.fee_service import get_all_fees
from services.complaint_service import get_all_complaints
from services.attendance_service import get_all_attendance
from analytics.dashboard_analytics import get_dashboard_statistics
from database import get_connection
from flet_views.theme import get_colors


def prompt_save_file(default_filename: str, defaultextension: str = ".csv", filetypes: list = None, page: ft.Page = None) -> str | None:
    """Prompt user to choose exact file destination using native Windows Save As dialog, or downloads folder in web."""
    if page and getattr(page, "web", False):
        import os
        downloads_dir = os.path.abspath("assets/downloads")
        os.makedirs(downloads_dir, exist_ok=True)
        return os.path.join(downloads_dir, default_filename)

    if filetypes is None:
        filetypes = [("CSV Spreadsheet (*.csv)", "*.csv"), ("All Files (*.*)", "*.*")]
    try:
        import tkinter as tk
        from tkinter import filedialog
        root = tk.Tk()
        root.withdraw()
        root.attributes("-topmost", True)
        file_path = filedialog.asksaveasfilename(
            parent=root,
            title="Save Export File As",
            initialfile=default_filename,
            defaultextension=defaultextension,
            filetypes=filetypes,
        )
        root.destroy()
        return file_path if file_path else None
    except Exception as e:
        print(f"Error opening save dialog: {e}")
        # Fallback to Desktop or Downloads if Tkinter fails
        desktop = Path.home() / "Desktop"
        if desktop.exists():
            return str(desktop / default_filename)
        return str(Path.cwd() / default_filename)


class ReportsSubView(ft.Column):
    def __init__(self, page: ft.Page, user: dict):
        super().__init__()
        self.app_page = page
        self.user = user
        self.expand = True
        self.spacing = 16

        self.controls = [
            self._build_header(),
            ft.Container(
                content=self._build_content(),
                expand=True,
                padding=14,
                border_radius=12,
                bgcolor=get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)["surface"],
                border=ft.Border.all(1, get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)["border"]),
            ),
        ]

    def _build_header(self) -> ft.Control:
        return ft.Row(
            controls=[
                ft.Column(
                    controls=[
                        ft.Text("Executive Reports & Visual Analytics", size=15, weight=ft.FontWeight.BOLD),
                        ft.Text("Visual operational charts, institutional compliance data, and official CSV sheets", size=11, color=get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)["text_muted"]),
                    ],
                    spacing=2,
                    expand=True,
                ),
            ],
        )

    def _build_content(self) -> ft.Control:
        colors = get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)

        # ── 1. Interactive Visual Analytics Section ───────────────────────────
        visual_charts = self._build_visual_charts(colors)

        # ── 2. Data Compliance & CSV Exports Section ─────────────────────────
        cards = [
            ("Executive Summary Audit (PDF)", "Official multi-department audit report with occupancy, revenue, expenses, and compliance.", "hostel_executive_report.pdf", self._export_pdf_report, ft.Icons.PICTURE_AS_PDF_ROUNDED, ft.Colors.PURPLE_600, "Export PDF"),
            ("Students Roster", "Full list of active and inactive students, course, branch, and bed allocations.", "students_export.csv", self._export_students, ft.Icons.PEOPLE_ALT_ROUNDED, ft.Colors.INDIGO_500, "Export CSV"),
            ("Fee Invoices & Dues", "Financial statements, collected fees, outstanding balances, and payment modes.", "fees_export.csv", self._export_fees, ft.Icons.PAYMENTS_ROUNDED, ft.Colors.GREEN_500, "Export CSV"),
            ("Room & Bed Occupancy Matrix", "Room inventory, bed allocation status, capacity, and vacancy records.", "occupancy_export.csv", self._export_occupancy, ft.Icons.HOTEL_ROUNDED, ft.Colors.TEAL_600, "Export CSV"),
            ("Departmental Operating Expenses", "Hostel expenditures breakdown across mess, maintenance, utilities, and staff.", "expenses_export.csv", self._export_expenses, ft.Icons.ACCOUNT_BALANCE_WALLET_ROUNDED, ft.Colors.ORANGE_600, "Export CSV"),
            ("Complaints & Tickets", "Service records, resolution rates, open issues, and priority status.", "complaints_export.csv", self._export_complaints, ft.Icons.REPORT_ROUNDED, ft.Colors.AMBER_500, "Export CSV"),
            ("Attendance Log", "Student daily movement timestamps, entry/exit logs, and leaves.", "attendance_export.csv", self._export_attendance, ft.Icons.CHECKLIST_ROUNDED, ft.Colors.BLUE_500, "Export CSV"),
        ]

        self._report_start_field = ft.TextField(
            label="Filter Start Date (YYYY-MM-DD)",
            hint_text="Optional e.g. 2026-01-01",
            width=190,
            dense=True,
        )
        self._report_end_field = ft.TextField(
            label="Filter End Date (YYYY-MM-DD)",
            hint_text="Optional e.g. 2026-12-31",
            width=190,
            dense=True,
        )

        def _apply_preset(days_back):
            from datetime import datetime, timedelta
            now_dt = datetime.now()
            if days_back is None:
                self._report_start_field.value = ""
                self._report_end_field.value = ""
            elif days_back == "month":
                self._report_start_field.value = now_dt.strftime("%Y-%m-01")
                self._report_end_field.value = now_dt.strftime("%Y-%m-%d")
            elif days_back == "year":
                self._report_start_field.value = now_dt.strftime("%Y-01-01")
                self._report_end_field.value = now_dt.strftime("%Y-%m-%d")
            else:
                self._report_start_field.value = (now_dt - timedelta(days=int(days_back))).strftime("%Y-%m-%d")
                self._report_end_field.value = now_dt.strftime("%Y-%m-%d")
            if self.app_page:
                self.app_page.update()

        date_filter_bar = ft.Container(
            content=ft.Row(
                controls=[
                    self._report_start_field,
                    self._report_end_field,
                    ft.OutlinedButton("Today", on_click=lambda _: _apply_preset(0)),
                    ft.OutlinedButton("7 Days", on_click=lambda _: _apply_preset(7)),
                    ft.OutlinedButton("Monthly", on_click=lambda _: _apply_preset("month")),
                    ft.OutlinedButton("Yearly", on_click=lambda _: _apply_preset("year")),
                    ft.TextButton("All Time", on_click=lambda _: _apply_preset(None)),
                ],
                spacing=8,
                wrap=True,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            padding=10,
            border_radius=8,
            bgcolor=colors["surface_alt"],
            border=ft.Border.all(1, colors["border"]),
        )

        cards.extend([
            (
                "Multi-Sheet Enterprise Excel Workbook (.xlsx)",
                "Formatted role-authorized Excel workbook covering Executive Summary, Fees, Expenses, Rooms, Maintenance, Inventory, Security & HR.",
                "hostel_erp_report.xlsx",
                self._export_excel_workbook,
                ft.Icons.TABLE_VIEW_ROUNDED,
                ft.Colors.GREEN_700,
                "Export Excel (.xlsx)",
            ),
            (
                "Departmental Operations Audit Bundle (CSV)",
                "Cross-department operational ledger covering Maintenance, Inventory, Mess Wastage, Housekeeping & Security within date filter.",
                "departmental_operations.csv",
                self._export_departmental_csv,
                ft.Icons.ACCOUNT_TREE_ROUNDED,
                ft.Colors.TEAL_700,
                "Export Dept CSV",
            ),
        ])

        card_widgets = []
        for title, desc, filename, export_fn, icon, accent, btn_label in cards:
            card_widgets.append(
                ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Container(
                                content=ft.Icon(icon, size=18, color=accent),
                                width=34,
                                height=34,
                                border_radius=8,
                                bgcolor=ft.Colors.with_opacity(0.12, accent),
                                alignment=ft.Alignment.CENTER,
                            ),
                            ft.Column(
                                controls=[
                                    ft.Text(title, size=12, weight=ft.FontWeight.BOLD),
                                    ft.Text(desc, size=10.5, color=colors["text_muted"]),
                                    ft.Text(f"File: {filename}", size=9.5, weight=ft.FontWeight.BOLD, color=accent),
                                ],
                                spacing=1,
                                expand=True,
                            ),
                            ft.FilledButton(
                                content=ft.Row([ft.Icon(ft.Icons.DOWNLOAD_ROUNDED, size=13), ft.Text(btn_label, size=11)], spacing=4, tight=True),
                                style=ft.ButtonStyle(
                                    bgcolor=accent,
                                    color=ft.Colors.WHITE,
                                    shape=ft.RoundedRectangleBorder(radius=6),
                                    padding=ft.Padding.symmetric(horizontal=10, vertical=6),
                                ),
                                on_click=lambda e, fn=export_fn: fn(),
                            ),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=12,
                    ),
                    padding=10,
                    border_radius=8,
                    bgcolor=colors["surface_alt"],
                )
            )

        export_section = ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Icon(ft.Icons.DOWNLOAD_ROUNDED, size=18, color=colors["accent"]),
                        ft.Text("Official Compliance Sheets & Data Exports", size=15, weight=ft.FontWeight.BOLD),
                    ],
                    spacing=8,
                ),
                date_filter_bar,
                ft.Column(controls=card_widgets, spacing=12),
            ],
            spacing=10,
        )

        return ft.Column(
            controls=[
                visual_charts,
                ft.Container(height=10),
                export_section,
                ft.Container(height=20),
            ],
            spacing=14,
            scroll=ft.ScrollMode.AUTO,
        )

    def _build_visual_charts(self, colors: dict) -> ft.Control:
        # Load comprehensive metrics
        try:
            stats = get_dashboard_statistics(actor=self.user)
        except Exception:
            stats = {}

        conn = get_connection()
        try:
            # Feedback & Satisfaction stats
            fb_row = conn.execute("SELECT avg(overall_experience), count(*) FROM feedback").fetchone()
            avg_sat = float(fb_row[0]) if fb_row and fb_row[0] is not None else float(stats.get("average_satisfaction") or 4.5)
            fb_count = int(fb_row[1]) if fb_row and fb_row[1] is not None else 0
        except Exception:
            avg_sat = float(stats.get("average_satisfaction") or 4.5)
            fb_count = 0
        finally:
            conn.close()

        # 1. Fee collection metrics
        tot_fee = stats.get("total_fees_amount") or 1.0
        coll_fee = stats.get("collected_fees") or 0.0
        pend_fee = stats.get("pending_fees") or 0.0
        fee_ratio = min(1.0, max(0.0, coll_fee / tot_fee))

        card_fees = self._build_metric_gauge_card(
            title="Revenue & Fee Realization",
            icon=ft.Icons.PAYMENTS_ROUNDED,
            accent=ft.Colors.GREEN_600,
            ratio=fee_ratio,
            main_text=f"₹{coll_fee:,.0f} of ₹{tot_fee:,.0f}",
            sub_left=f"Collected: ₹{coll_fee:,.0f}",
            sub_right=f"Pending: ₹{pend_fee:,.0f}",
            colors=colors,
        )

        # 2. Bed Occupancy metrics
        tot_beds = stats.get("total_beds") or 1
        occ_beds = stats.get("occupied_beds") or 0
        avail_beds = stats.get("available_beds") or 0
        occ_ratio = min(1.0, max(0.0, occ_beds / tot_beds))

        card_occupancy = self._build_metric_gauge_card(
            title="Hostel Bed Occupancy",
            icon=ft.Icons.HOTEL_ROUNDED,
            accent=ft.Colors.INDIGO_500,
            ratio=occ_ratio,
            main_text=f"{occ_beds} occupied of {tot_beds} beds",
            sub_left=f"Occupied: {occ_beds} beds",
            sub_right=f"Available: {avail_beds} beds",
            colors=colors,
        )

        # 3. Complaints Resolution metrics
        tot_comp = stats.get("total_complaints") or 1
        res_comp = stats.get("resolved_complaints") or 0
        pend_comp = stats.get("pending_complaints") or 0
        comp_ratio = min(1.0, max(0.0, res_comp / tot_comp))

        card_complaints = self._build_metric_gauge_card(
            title="Grievance Resolution Health",
            icon=ft.Icons.REPORT_PROBLEM_ROUNDED,
            accent=ft.Colors.AMBER_500,
            ratio=comp_ratio,
            main_text=f"{res_comp} resolved of {tot_comp} tickets",
            sub_left=f"Resolved: {res_comp}",
            sub_right=f"Open: {pend_comp}",
            colors=colors,
        )

        # 4. User Satisfaction & Quality Index metrics
        sat_ratio = min(1.0, max(0.0, avg_sat / 5.0))
        card_satisfaction = self._build_metric_gauge_card(
            title="Resident Satisfaction & CSAT",
            icon=ft.Icons.STAR_ROUNDED,
            accent=ft.Colors.PURPLE_500,
            ratio=sat_ratio,
            main_text=f"{avg_sat:.1f} of 5.0 Stars ({int(sat_ratio * 100)}%)",
            sub_left=f"Average: {avg_sat:.1f} ★ ({fb_count} reviews)",
            sub_right="Quality Benchmark: 4.0+",
            colors=colors,
        )

        is_dark = (self.app_page.theme_mode == ft.ThemeMode.DARK)
        from analytics.chart_generator import generate_monthly_revenue_chart, generate_occupancy_pie_chart, generate_department_expense_chart

        rev_b64 = generate_monthly_revenue_chart(is_dark)
        pie_b64 = generate_occupancy_pie_chart(is_dark)
        dept_b64 = generate_department_expense_chart(is_dark)

        chart_card1 = ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row([
                        ft.Icon(ft.Icons.BAR_CHART_ROUNDED, size=18, color=colors["accent"]),
                        ft.Text("Financial Trends: Collections vs Operating Costs", size=14, weight=ft.FontWeight.BOLD),
                    ], spacing=6),
                    ft.Image(src=f"data:image/png;base64,{rev_b64}", fit=ft.BoxFit.CONTAIN, height=210),
                ],
                spacing=8,
            ),
            padding=14,
            border_radius=12,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, colors["border"]),
            expand=7,
        )

        chart_card2 = ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row([
                        ft.Icon(ft.Icons.PIE_CHART_ROUNDED, size=18, color=colors["accent"]),
                        ft.Text("Bed Occupancy Ratio", size=14, weight=ft.FontWeight.BOLD),
                    ], spacing=6),
                    ft.Image(src=f"data:image/png;base64,{pie_b64}", fit=ft.BoxFit.CONTAIN, height=210),
                ],
                spacing=8,
            ),
            padding=14,
            border_radius=12,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, colors["border"]),
            expand=4,
        )

        chart_card3 = ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row([
                        ft.Icon(ft.Icons.DONUT_LARGE_ROUNDED, size=18, color=colors["accent"]),
                        ft.Text("Operating Expense Heads (k₹)", size=14, weight=ft.FontWeight.BOLD),
                    ], spacing=6),
                    ft.Image(src=f"data:image/png;base64,{dept_b64}", fit=ft.BoxFit.CONTAIN, height=210),
                ],
                spacing=8,
            ),
            padding=14,
            border_radius=12,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, colors["border"]),
            expand=True,
        )

        return ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Icon(ft.Icons.INSIGHTS_ROUNDED, size=18, color=colors["accent"]),
                        ft.Text("Visual Performance Metrics & Real-time Gauges", size=15, weight=ft.FontWeight.BOLD),
                    ],
                    spacing=8,
                ),
                ft.Row(controls=[card_fees, card_occupancy], spacing=14),
                ft.Row(controls=[card_complaints, card_satisfaction], spacing=14),
                ft.Container(height=8),
                ft.Row(controls=[chart_card1, chart_card2], spacing=14),
                chart_card3,
            ],
            spacing=10,
        )

    def _build_metric_gauge_card(
        self,
        title: str,
        icon: str,
        accent: str,
        ratio: float,
        main_text: str,
        sub_left: str,
        sub_right: str,
        colors: dict,
    ) -> ft.Control:
        percentage = int(ratio * 100)

        ring = ft.ProgressRing(
            value=ratio,
            stroke_width=4,
            color=accent,
            bgcolor=colors["border"],
            width=36,
            height=36,
        )
        donut_stack = ft.Stack(
            controls=[
                ring,
                ft.Container(
                    content=ft.Text(f"{percentage}%", size=9.5, weight=ft.FontWeight.BOLD),
                    width=36,
                    height=36,
                    alignment=ft.Alignment.CENTER,
                ),
            ],
        )

        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Row(
                                controls=[
                                    ft.Icon(icon, size=15, color=accent),
                                    ft.Text(title, size=11.5, weight=ft.FontWeight.BOLD),
                                ],
                                spacing=6,
                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                            ),
                            donut_stack,
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    ft.Text(main_text, size=12, weight=ft.FontWeight.BOLD, color=colors["text"]),
                    ft.ProgressBar(value=ratio, color=accent, bgcolor=colors["border"], height=4, border_radius=2),
                    ft.Row(
                        controls=[
                            ft.Text(sub_left, size=10, color=colors["text_muted"], weight=ft.FontWeight.W_500),
                            ft.Text(sub_right, size=10, color=colors["text_muted"], weight=ft.FontWeight.W_500),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                ],
                spacing=6,
            ),
            expand=True,
            padding=11,
            border_radius=10,
            bgcolor=colors["surface_alt"],
            border=ft.Border.all(1, colors["border"]),
        )

    def _show_export_dialog(self, filename: str, path: Path, record_count: int):
        colors = get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)

        def close_dialog(e):
            self.app_page.pop_dialog()

        def open_file(e):
            try:
                if os.name == "nt":
                    os.startfile(str(path))
            except Exception as ex:
                self._show_toast(f"Could not open file: {ex}", is_err=True)

        def open_folder(e):
            try:
                if os.name == "nt":
                    os.startfile(str(path.parent))
            except Exception as ex:
                self._show_toast(f"Could not open folder: {ex}", is_err=True)

        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Row(
                controls=[
                    ft.Icon(ft.Icons.CHECK_CIRCLE_ROUNDED, color=ft.Colors.GREEN_600, size=28),
                    ft.Text("Export Completed", weight=ft.FontWeight.BOLD, size=18),
                ],
                spacing=10,
            ),
            content=ft.Column(
                controls=[
                    ft.Text(f"Successfully exported {record_count} record(s) to CSV."),
                    ft.Container(height=6),
                    ft.Container(
                        content=ft.Column(
                            controls=[
                                ft.Text("File:", size=11, weight=ft.FontWeight.BOLD, color=colors["text_muted"]),
                                ft.Text(path.name, size=13, weight=ft.FontWeight.BOLD),
                                ft.Divider(height=10),
                                ft.Text("Saved Path:", size=11, weight=ft.FontWeight.BOLD, color=colors["text_muted"]),
                                ft.Text(str(path), size=11, selectable=True, color=ft.Colors.BLUE_600),
                            ],
                            spacing=3,
                        ),
                        padding=12,
                        border_radius=8,
                        bgcolor=colors["surface_alt"],
                        border=ft.Border.all(1, colors["border"]),
                    ),
                ],
                tight=True,
                spacing=4,
            ),
            actions=[
                ft.FilledButton(
                    content=ft.Row([ft.Icon(ft.Icons.DOWNLOAD_ROUNDED, size=16), ft.Text("Download CSV", size=12)], spacing=6),
                    on_click=lambda _: self.app_page.launch_url(f"/downloads/{path.name}"),
                ) if getattr(self.app_page, "web", False) else ft.OutlinedButton(
                    content=ft.Row([ft.Icon(ft.Icons.FOLDER_OPEN_ROUNDED, size=16), ft.Text("Open Folder", size=12)], spacing=6),
                    on_click=open_folder,
                ),
                ft.FilledButton(
                    content=ft.Row([ft.Icon(ft.Icons.DESCRIPTION_ROUNDED, size=16), ft.Text("Open File", size=12)], spacing=6),
                    on_click=open_file,
                ),
                ft.TextButton("Close", on_click=close_dialog),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        self.app_page.show_dialog(dlg)
        self._show_toast(f"Exported to {path.name} successfully!")

    def _export_students(self):
        try:
            path_str = prompt_save_file("students_export.csv", page=self.app_page)
            if not path_str:
                return  # User clicked Cancel

            path = Path(path_str)
            records = get_all_students(actor=self.user)
            with open(path, mode="w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow([
                    "ID", "Student ID", "Name", "Parent Name", "Gender",
                    "Date of Birth", "Phone", "Email", "Address", "Course",
                    "Branch", "Year", "Admission Date", "Room Number", "Bed Number", "Status"
                ])
                for s in records:
                    writer.writerow([
                        s.get("id"),
                        s.get("student_id"),
                        s.get("name"),
                        s.get("parent_name"),
                        s.get("gender"),
                        s.get("date_of_birth"),
                        s.get("phone"),
                        s.get("email"),
                        s.get("address"),
                        s.get("course"),
                        s.get("branch"),
                        s.get("year"),
                        s.get("admission_date"),
                        s.get("room_number"),
                        s.get("bed_number"),
                        s.get("status"),
                    ])
            self._show_export_dialog(path.name, path, len(records))
        except Exception as e:
            self._show_toast(f"Export failed: {e}", is_err=True)

    def _export_fees(self):
        try:
            path_str = prompt_save_file("fees_export.csv", page=self.app_page)
            if not path_str:
                return  # User clicked Cancel

            path = Path(path_str)
            records = get_all_fees(actor=self.user)
            with open(path, mode="w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow([
                    "Fee ID", "Student ID", "Student Name", "Total Amount",
                    "Due Date", "Status", "Paid Amount", "Pending Amount"
                ])
                for row in records:
                    writer.writerow(list(row))
            self._show_export_dialog(path.name, path, len(records))
        except Exception as e:
            self._show_toast(f"Export failed: {e}", is_err=True)

    def _export_complaints(self):
        try:
            path_str = prompt_save_file("complaints_export.csv", page=self.app_page)
            if not path_str:
                return  # User clicked Cancel

            path = Path(path_str)
            records = get_all_complaints(actor=self.user)
            with open(path, mode="w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow([
                    "Ticket ID", "Student ID", "Student Name", "Category",
                    "Description", "Priority", "Status", "Assigned Staff",
                    "Created At", "Resolved At", "Resolution Remarks"
                ])
                for row in records:
                    writer.writerow(list(row))
            self._show_export_dialog(path.name, path, len(records))
        except Exception as e:
            self._show_toast(f"Export failed: {e}", is_err=True)

    def _export_attendance(self):
        try:
            path_str = prompt_save_file("attendance_export.csv", page=self.app_page)
            if not path_str:
                return  # User clicked Cancel

            path = Path(path_str)
            records = get_all_attendance(actor=self.user)
            with open(path, mode="w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow([
                    "Log ID", "Student ID", "Student Name",
                    "Entry Time", "Exit Time", "Attendance Date"
                ])
                for row in records:
                    writer.writerow(list(row))
            self._show_export_dialog(path.name, path, len(records))
        except Exception as e:
            self._show_toast(f"Export failed: {e}", is_err=True)

    def _export_pdf_report(self):
        try:
            path_str = prompt_save_file("hostel_executive_audit_report.pdf", defaultextension=".pdf", filetypes=[("PDF Document (*.pdf)", "*.pdf"), ("All Files (*.*)", "*.*")], page=self.app_page)
            if not path_str:
                return

            path = Path(path_str)
            from reportlab.lib.pagesizes import A4
            from reportlab.lib import colors as r_colors
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from analytics.dashboard_analytics import get_dashboard_statistics
            from datetime import datetime
            from database import get_connection

            stats = get_dashboard_statistics(actor=self.user)
            conn = get_connection()
            try:
                exp_row = conn.execute("SELECT sum(amount) FROM hostel_expenses").fetchone()
                tot_exp = float(exp_row[0] or 0.0)
                dept_rows = conn.execute("SELECT category, sum(amount), count(*) FROM hostel_expenses GROUP BY category").fetchall()
            finally:
                conn.close()

            doc = SimpleDocTemplate(str(path), pagesize=A4, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)
            styles = getSampleStyleSheet()

            title_style = ParagraphStyle('TitleStyle', parent=styles['Heading1'], fontSize=20, leading=24, textColor=r_colors.HexColor('#1E293B'), spaceAfter=6)
            subtitle_style = ParagraphStyle('SubtitleStyle', parent=styles['Normal'], fontSize=10, leading=14, textColor=r_colors.HexColor('#64748B'), spaceAfter=14)
            h2_style = ParagraphStyle('H2Style', parent=styles['Heading2'], fontSize=13, leading=16, textColor=r_colors.HexColor('#0F172A'), spaceBefore=10, spaceAfter=6)

            elements = []
            elements.append(Paragraph("HOSTEL MANAGEMENT SYSTEM", title_style))
            elements.append(Paragraph(f"Executive ERP Audit & Multi-Department Performance Report · Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}", subtitle_style))
            elements.append(Spacer(1, 10))

            elements.append(Paragraph("1. Executive Summary & KPIs", h2_style))
            kpi_data = [
                ["Metric Parameter", "Reported Value", "Operational Status"],
                ["Total Registered Students", str(stats.get("total_students", 0)), "Active Roster"],
                ["Bed Occupancy Rate", f"{stats.get('occupancy_rate', 0):.1f}% ({stats.get('occupied_beds', 0)}/{stats.get('total_beds', 0)})", "Normal"],
                ["Fee Realization", f"₹{stats.get('collected_fees', 0):,.0f} of ₹{stats.get('total_fees_amount', 0):,.0f}", f"{stats.get('collection_rate', 0):.1f}% Collected"],
                ["Pending Receivables", f"₹{stats.get('pending_fees', 0):,.0f}", "Follow-up required"],
                ["Total Operating Expenses", f"₹{tot_exp:,.0f}", "Audited YTD"],
                ["Grievance Resolution", f"{stats.get('resolved_complaints', 0)} of {stats.get('total_complaints', 0)} Tickets", "Resolved" if stats.get("pending_complaints", 0) == 0 else "In Progress"],
                ["Resident Satisfaction (CSAT)", f"{stats.get('average_satisfaction', 4.5):.1f} / 5.0 Stars", "Quality Benchmark Met"],
            ]
            t1 = Table(kpi_data, colWidths=[200, 180, 140])
            t1.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), r_colors.HexColor('#4F46E5')),
                ('TEXTCOLOR', (0, 0), (-1, 0), r_colors.white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
                ('TOPPADDING', (0, 0), (-1, -1), 5),
                ('GRID', (0, 0), (-1, -1), 0.5, r_colors.HexColor('#CBD5E1')),
            ]))
            elements.append(t1)
            elements.append(Spacer(1, 14))

            elements.append(Paragraph("2. Departmental Expenditure Breakdown", h2_style))
            dept_data = [["Department / Expense Head", "Total Amount (₹)", "Vouchers Count"]]
            for cat, amt, cnt in dept_rows:
                dept_data.append([str(cat), f"₹{float(amt or 0):,.2f}", str(cnt)])
            if len(dept_data) == 1:
                dept_data.append(["General Operating", f"₹{tot_exp:,.2f}", "1"])

            t2 = Table(dept_data, colWidths=[240, 160, 120])
            t2.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), r_colors.HexColor('#0F172A')),
                ('TEXTCOLOR', (0, 0), (-1, 0), r_colors.white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
                ('TOPPADDING', (0, 0), (-1, -1), 5),
                ('GRID', (0, 0), (-1, -1), 0.5, r_colors.HexColor('#CBD5E1')),
            ]))
            elements.append(t2)

            doc.build(elements)
            self._show_export_dialog(path.name, path, len(kpi_data) - 1)
        except Exception as e:
            self._show_toast(f"Export PDF failed: {e}", is_err=True)

    def _export_occupancy(self):
        try:
            path_str = prompt_save_file("occupancy_export.csv", page=self.app_page)
            if not path_str:
                return

            path = Path(path_str)
            from services.room_service import get_all_rooms
            records = get_all_rooms(actor=self.user)
            with open(path, mode="w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow([
                    "Room ID", "Room Number", "Floor", "Capacity",
                    "Occupied Beds", "Available Beds", "Status", "Room Type", "Block"
                ])
                for r in records:
                    writer.writerow(list(r))
            self._show_export_dialog(path.name, path, len(records))
        except Exception as e:
            self._show_toast(f"Export failed: {e}", is_err=True)

    def _export_expenses(self):
        try:
            path_str = prompt_save_file("expenses_export.csv", page=self.app_page)
            if not path_str:
                return

            path = Path(path_str)
            conn = get_connection()
            try:
                cur = conn.cursor()
                rows = cur.execute("SELECT id, category, title, amount, expense_date, paid_to, payment_mode, notes, created_at FROM hostel_expenses ORDER BY id DESC").fetchall()
            finally:
                conn.close()

            with open(path, mode="w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow([
                    "Voucher ID", "Department / Category", "Expense Title",
                    "Amount (INR)", "Date", "Paid To", "Payment Mode", "Notes", "Recorded At"
                ])
                for row in rows:
                    writer.writerow(list(row))
            self._show_export_dialog(path.name, path, len(rows))
        except Exception as e:
            self._show_toast(f"Export failed: {e}", is_err=True)

    def _show_toast(self, message: str, is_err: bool = False):
        try:
            sb = ft.SnackBar(
                content=ft.Text(message, color=ft.Colors.WHITE),
                bgcolor=ft.Colors.RED_600 if is_err else ft.Colors.GREEN_600,
                behavior=ft.SnackBarBehavior.FLOATING,
                shape=ft.RoundedRectangleBorder(radius=10),
                duration=ft.Duration(seconds=3),
                show_close_icon=True,
            )
            self.app_page.show_dialog(sb)
        except Exception:
            pass

    def _export_excel_workbook(self):
        try:
            path_str = prompt_save_file(
                "hostel_erp_report.xlsx",
                defaultextension=".xlsx",
                filetypes=[("Excel Workbook (*.xlsx)", "*.xlsx"), ("All Files (*.*)", "*.*")],
                page=self.app_page,
            )
            if not path_str:
                return
            from analytics.excel_exporter import generate_erp_excel_workbook
            sd = (self._report_start_field.value or "").strip() if hasattr(self, "_report_start_field") else None
            ed = (self._report_end_field.value or "").strip() if hasattr(self, "_report_end_field") else None
            ok, sheet_cnt, msg = generate_erp_excel_workbook(path_str, actor=self.user, start_date=sd, end_date=ed)
            if ok:
                self._show_export_dialog(Path(path_str).name, Path(path_str), sheet_cnt)
            else:
                self._show_toast(msg, is_err=True)
        except Exception as e:
            self._show_toast(f"Excel export failed: {e}", is_err=True)

    def _export_departmental_csv(self):
        try:
            path_str = prompt_save_file("departmental_operations.csv", page=self.app_page)
            if not path_str:
                return
            path = Path(path_str)
            conn = get_connection()
            rows = []
            try:
                cur = conn.cursor()
                for t in cur.execute("SELECT ticket_id, facility_name, category, priority, status, COALESCE(actual_cost, estimated_cost, 0) FROM facility_maintenance ORDER BY id DESC LIMIT 100").fetchall():
                    rows.append(["Maintenance", t[0], t[1], t[2], t[4], f"Cost ₹{float(t[5] or 0):,.2f}"])
                for it in cur.execute("SELECT item_code, item_name, quantity_on_hand, unit, location FROM inventory_items ORDER BY item_name LIMIT 100").fetchall():
                    rows.append(["Inventory", it[0], it[1], f"{it[2]} {it[3]}", it[4] or "Store", "Stock Ledger"])
                for hk in cur.execute("SELECT id, area_name, task_type, assigned_staff, status, scheduled_date FROM housekeeping_tasks ORDER BY id DESC LIMIT 100").fetchall():
                    rows.append(["Housekeeping", f"HK-{hk[0]}", hk[1], hk[2], hk[4], f"{hk[3]} ({hk[5]})"])
                for m in cur.execute("SELECT id, waste_date, meal_type, waste_quantity_kg, waste_cost FROM mess_food_wastage ORDER BY id DESC LIMIT 100").fetchall():
                    rows.append(["Mess Wastage", f"W-{m[0]}", m[2], f"{m[3]} kg", m[1], f"Loss ₹{float(m[4] or 0):,.2f}"])
                for v in cur.execute("SELECT id, visitor_name, purpose, COALESCE(student_code, 'Campus'), entry_time, COALESCE(exit_time, 'Inside') FROM visitor_logs ORDER BY id DESC LIMIT 100").fetchall():
                    rows.append(["Security/Visitor", f"V-{v[0]}", v[1], v[2], v[5], f"Visited {v[3]} @ {v[4]}"])
            finally:
                conn.close()

            with open(path, mode="w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(["Department", "Reference ID", "Subject / Item", "Metric / Category", "Status / Date", "Details"])
                for r in rows:
                    writer.writerow(r)
            self._show_export_dialog(path.name, path, len(rows))
        except Exception as e:
            self._show_toast(f"Departmental CSV export failed: {e}", is_err=True)
