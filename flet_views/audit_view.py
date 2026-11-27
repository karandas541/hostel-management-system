"""Enterprise Audit Trail Viewer SubView for Flet."""

import flet as ft
from services.audit_service import get_audit_logs, get_audit_summary_stats
from flet_views.theme import get_colors


class AuditSubView(ft.Column):
    def __init__(self, page: ft.Page, user: dict):
        super().__init__()
        self.app_page = page
        self.user = user
        self.expand = True
        self.spacing = 14

        self.selected_module = "All"
        self.search_query = ""

        self.kpi_row = ft.Row(spacing=12)
        self.list_container = ft.Column(scroll=ft.ScrollMode.AUTO, expand=True, spacing=6)

        self.controls = [
            self._build_header(),
            self.kpi_row,
            self._build_filter_bar(),
            ft.Container(
                content=self.list_container,
                expand=True,
                padding=12,
                border_radius=10,
                bgcolor=get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)["surface"],
                border=ft.Border.all(1, get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)["border"]),
            ),
        ]
        self.load_data()

    def _build_header(self) -> ft.Control:
        return ft.Row(
            controls=[
                ft.Column(
                    controls=[
                        ft.Text("System Audit Trail & Compliance", size=18, weight=ft.FontWeight.BOLD),
                        ft.Text("Immutable records of administrative, financial, operational, and security events", size=12, color=get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)["text_muted"]),
                    ],
                    spacing=2,
                    expand=True,
                ),
                ft.OutlinedButton(
                    content=ft.Row([ft.Icon(ft.Icons.REFRESH_ROUNDED, size=14), ft.Text("Refresh", size=12)], spacing=6),
                    on_click=lambda _: self.load_data(),
                    style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=6), padding=ft.Padding.symmetric(horizontal=12, vertical=8)),
                ),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

    def _build_filter_bar(self) -> ft.Control:
        colors = get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)

        self.search_field = ft.TextField(
            hint_text="Search audit log by actor, action, or details...",
            prefix_icon=ft.Icons.SEARCH_ROUNDED,
            text_size=12,
            dense=True,
            expand=True,
            on_change=self._on_search_changed,
        )

        self.module_dropdown = ft.Dropdown(
            label="Module Filter",
            value="All",
            options=[
                ft.dropdown.Option("All"),
                ft.dropdown.Option("General"),
                ft.dropdown.Option("Expenses"),
                ft.dropdown.Option("Fees"),
                ft.dropdown.Option("Students"),
                ft.dropdown.Option("Maintenance"),
                ft.dropdown.Option("Inventory"),
                ft.dropdown.Option("Security"),
                ft.dropdown.Option("Backup"),
            ],
            width=180,
            text_size=12,
            dense=True,
            on_select=self._on_module_changed,
        )

        return ft.Container(
            content=ft.Row(
                controls=[
                    self.search_field,
                    self.module_dropdown,
                ],
                spacing=12,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            padding=ft.Padding.symmetric(horizontal=12, vertical=8),
            bgcolor=colors["surface_alt"],
            border_radius=8,
            border=ft.Border.all(1, colors["border"]),
        )

    def _on_search_changed(self, e):
        self.search_query = e.control.value or ""
        self.load_logs()

    def _on_module_changed(self, e):
        self.selected_module = e.control.value or "All"
        self.load_logs()

    def load_data(self):
        self._load_kpis()
        self.load_logs()

    def _load_kpis(self):
        colors = get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)
        try:
            stats = get_audit_summary_stats(self.user)
            total = stats.get("total_events", 0)
            recent_24h = stats.get("recent_24h", 0)
            modules_count = len(stats.get("module_breakdown", {}))

            self.kpi_row.controls = [
                self._build_kpi_card("Total Audit Events", f"{total:,}", ft.Icons.HISTORY_ROUNDED, ft.Colors.BLUE_600),
                self._build_kpi_card("Recent Events (24h)", f"{recent_24h:,}", ft.Icons.TODAY_ROUNDED, ft.Colors.GREEN_600),
                self._build_kpi_card("Monitored Modules", f"{modules_count}", ft.Icons.VIEW_MODULE_ROUNDED, ft.Colors.PURPLE_600),
            ]
        except Exception:
            pass

    def _build_kpi_card(self, title: str, val: str, icon: str, color: str) -> ft.Control:
        colors = get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)
        return ft.Container(
            content=ft.Row(
                controls=[
                    ft.Container(
                        content=ft.Icon(icon, size=20, color=color),
                        padding=10,
                        border_radius=8,
                        bgcolor=colors["surface_alt"],
                    ),
                    ft.Column(
                        controls=[
                            ft.Text(title, size=11, color=colors["text_muted"], weight=ft.FontWeight.W_500),
                            ft.Text(val, size=18, weight=ft.FontWeight.BOLD),
                        ],
                        spacing=2,
                    ),
                ],
                spacing=10,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            padding=12,
            border_radius=8,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, colors["border"]),
            expand=True,
        )

    def load_logs(self):
        colors = get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)
        try:
            logs = get_audit_logs(
                self.user,
                module_filter=self.selected_module,
                search_query=self.search_query,
                limit=150,
            )
            if not logs:
                self.list_container.controls = [
                    ft.Container(
                        content=ft.Text("No audit events match your search criteria.", size=12, color=colors["text_muted"]),
                        padding=20,
                    )
                ]
                self.app_page.update()
                return

            rows = []
            for item in logs:
                action = item.get("action", "")
                module = item.get("module", "General")
                username = item.get("username", "System")
                role = item.get("user_role", "system")
                details = item.get("details", "")
                ts = item.get("timestamp", "")
                ip = item.get("ip_address", "127.0.0.1")

                row = ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Column(
                                controls=[
                                    ft.Row(
                                        controls=[
                                            ft.Text(action, size=13, weight=ft.FontWeight.BOLD),
                                            ft.Container(
                                                content=ft.Text(role.upper(), size=9, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                                                padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                                                border_radius=4,
                                                bgcolor=ft.Colors.INDIGO_600 if role in ("admin", "owner") else ft.Colors.BLUE_GREY_600,
                                            ),
                                            ft.Container(
                                                content=ft.Text(module, size=9, weight=ft.FontWeight.W_600, color=colors["text_muted"]),
                                                padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                                                border_radius=4,
                                                bgcolor=colors["surface"],
                                                border=ft.Border.all(0.8, colors["border"]),
                                            ),
                                        ],
                                        spacing=8,
                                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                    ),
                                    ft.Text(details or "No details recorded", size=11, color=colors["text_muted"]),
                                    ft.Text(f"Actor: {username} • IP: {ip} • Time: {ts}", size=10, color=colors["text_muted"]),
                                ],
                                spacing=4,
                                expand=True,
                            ),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    padding=10,
                    border_radius=6,
                    bgcolor=colors["surface_alt"],
                    border=ft.Border.all(0.8, colors["border"]),
                )
                rows.append(row)

            self.list_container.controls = rows
            self.app_page.update()
        except Exception as e:
            self.list_container.controls = [ft.Text(f"Error loading audit trail: {e}", color=ft.Colors.RED_400, size=12)]
            self.app_page.update()
