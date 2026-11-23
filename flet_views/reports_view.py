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
            ("Students Roster", "Full list of active and inactive students, course, branch, and bed allocations.", "students_export.csv", self._export_students, ft.Icons.PEOPLE_ALT_ROUNDED, ft.Colors.INDIGO_500),
            ("Fee Invoices & Dues", "Financial statements, collected fees, outstanding balances, and payment modes.", "fees_export.csv", self._export_fees, ft.Icons.PAYMENTS_ROUNDED, ft.Colors.GREEN_500),
            ("Complaints & Tickets", "Service records, resolution rates, open issues, and priority status.", "complaints_export.csv", self._export_complaints, ft.Icons.REPORT_ROUNDED, ft.Colors.AMBER_500),
            ("Attendance Log", "Student daily movement timestamps, entry/exit logs, and leaves.", "attendance_export.csv", self._export_attendance, ft.Icons.CHECKLIST_ROUNDED, ft.Colors.BLUE_500),
        ]

        card_widgets = []
        for title, desc, filename, export_fn, icon, accent in cards:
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
                                content=ft.Row([ft.Icon(ft.Icons.DOWNLOAD_ROUNDED, size=13), ft.Text("Export CSV", size=11)], spacing=4, tight=True),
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
