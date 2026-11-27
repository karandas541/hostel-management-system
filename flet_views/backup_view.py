"""Enterprise Database Backup & Recovery SubView for Flet."""

import flet as ft
from services.backup_service import (
    create_backup,
    list_backups,
    verify_database_integrity,
    restore_backup,
)
from flet_views.theme import get_colors


class BackupSubView(ft.Column):
    def __init__(self, page: ft.Page, user: dict):
        super().__init__()
        self.app_page = page
        self.user = user
        self.expand = True
        self.spacing = 14

        self.table_container = ft.Column(scroll=ft.ScrollMode.AUTO, expand=True, spacing=6)
        self.diagnostics_container = ft.Container()

        self.controls = [
            self._build_header(),
            self.diagnostics_container,
            ft.Text("Available Database Snapshots", size=15, weight=ft.FontWeight.BOLD),
            ft.Container(
                content=self.table_container,
                expand=True,
                padding=12,
                border_radius=10,
                bgcolor=get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)["surface"],
                border=ft.Border.all(1, get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)["border"]),
            ),
        ]
        self._refresh_diagnostics()
        self.load_backups()

    def _build_header(self) -> ft.Control:
        return ft.Row(
            controls=[
                ft.Column(
                    controls=[
                        ft.Text("Backup & Recovery Center", size=18, weight=ft.FontWeight.BOLD),
                        ft.Text("Atomic SQLite backups, automated safety checkpoints, and database integrity verification", size=12, color=get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)["text_muted"]),
                    ],
                    spacing=2,
                    expand=True,
                ),
                ft.Row(
                    controls=[
                        ft.OutlinedButton(
                            content=ft.Row([ft.Icon(ft.Icons.VERIFIED_ROUNDED, size=14, color=ft.Colors.GREEN_600), ft.Text("Verify Integrity", size=12)], spacing=6),
                            on_click=self._on_verify_click,
                            style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=6), padding=ft.Padding.symmetric(horizontal=12, vertical=8)),
                        ),
                        ft.FilledButton(
                            content=ft.Row([ft.Icon(ft.Icons.BACKUP_ROUNDED, size=14), ft.Text("Create Snapshot", size=12)], spacing=6),
                            style=ft.ButtonStyle(bgcolor=ft.Colors.INDIGO_600, color=ft.Colors.WHITE, shape=ft.RoundedRectangleBorder(radius=6), padding=ft.Padding.symmetric(horizontal=12, vertical=8)),
                            on_click=self._open_create_backup_dialog,
                        ),
                    ],
                    spacing=8,
                ),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

    def _refresh_diagnostics(self):
        colors = get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)
        is_healthy, diag = verify_database_integrity(actor=self.user)

        badge_color = ft.Colors.GREEN_600 if is_healthy else ft.Colors.RED_600
        badge_text = "Database Healthy" if is_healthy else "Integrity Warning"

        self.diagnostics_container.content = ft.Container(
            content=ft.Row(
                controls=[
                    ft.Icon(ft.Icons.CHECK_CIRCLE_ROUNDED if is_healthy else ft.Icons.WARNING_ROUNDED, size=28, color=badge_color),
                    ft.Column(
                        controls=[
                            ft.Row([
                                ft.Text(badge_text, size=14, weight=ft.FontWeight.BOLD, color=badge_color),
                                ft.Container(
                                    content=ft.Text(f"PRAGMA: {diag.get('integrity_check', 'ok')}", size=10, weight=ft.FontWeight.BOLD, color=colors["text"]),
                                    padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                                    border_radius=4,
                                    bgcolor=colors["surface"],
                                    border=ft.Border.all(1, colors["border"]),
                                ),
                            ], spacing=8),
                            ft.Text(f"Registered Tables: {diag.get('table_count', 0)} • Foreign Key Errors: {diag.get('foreign_key_violations', 0)} • Indexes: {diag.get('index_count', 0)}", size=11, color=colors["text_muted"]),
                        ],
                        spacing=2,
                        expand=True,
                    ),
                ],
                alignment=ft.MainAxisAlignment.START,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=12,
            ),
            padding=12,
            border_radius=8,
            bgcolor=colors["surface_alt"],
            border=ft.Border.all(1, colors["border"]),
        )

    def _on_verify_click(self, _):
        self._refresh_diagnostics()
        self.app_page.snack_bar = ft.SnackBar(ft.Text("Database integrity check completed successfully.", size=12), bgcolor=ft.Colors.GREEN_600)
        self.app_page.snack_bar.open = True
        self.app_page.update()

    def load_backups(self):
        colors = get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)
        try:
            backups = list_backups(self.user)
            if not backups:
                self.table_container.controls = [
                    ft.Container(
                        content=ft.Text("No database backup files found in backup directory.", size=12, color=colors["text_muted"]),
                        padding=20,
                    )
                ]
                self.app_page.update()
                return

            rows = []
            for b in backups:
                fn = b["filename"]
                size_str = f"{b['size_mb']} MB"
                created = b["created_at"]

                row = ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Row([
                                ft.Icon(ft.Icons.STORAGE_ROUNDED, size=18, color=ft.Colors.INDIGO_500),
                                ft.Column([
                                    ft.Text(fn, size=13, weight=ft.FontWeight.BOLD),
                                    ft.Text(f"Size: {size_str} • Created: {created}", size=11, color=colors["text_muted"]),
                                ], spacing=2),
                            ], spacing=10, expand=True),
                            ft.OutlinedButton(
                                content=ft.Row([ft.Icon(ft.Icons.RESTORE_ROUNDED, size=13, color=ft.Colors.AMBER_700), ft.Text("Restore", size=11, color=ft.Colors.AMBER_700)], spacing=4),
                                style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=6), padding=ft.Padding.symmetric(horizontal=10, vertical=6)),
                                on_click=lambda e, filename=fn: self._confirm_restore(filename),
                            ),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    padding=ft.Padding.symmetric(horizontal=12, vertical=10),
                    border_radius=6,
                    bgcolor=colors["surface_alt"],
                    border=ft.Border.all(0.8, colors["border"]),
                )
                rows.append(row)

            self.table_container.controls = rows
            self.app_page.update()
        except Exception as e:
            self.table_container.controls = [ft.Text(f"Error loading backups: {e}", color=ft.Colors.RED_400, size=12)]
            self.app_page.update()

    def _open_create_backup_dialog(self, _):
        notes_field = ft.TextField(label="Backup Notes / Reason", hint_text="e.g. Pre-maintenance manual snapshot", text_size=12, border_radius=6, dense=True)

        dlg = ft.AlertDialog(
            title=ft.Row([ft.Icon(ft.Icons.BACKUP_ROUNDED, color=ft.Colors.INDIGO_600), ft.Text("Create Database Snapshot", weight=ft.FontWeight.BOLD, size=15)], spacing=8),
            content=ft.Container(
                content=ft.Column([
                    ft.Text("This will generate a crash-safe SQLite point-in-time snapshot with automated integrity verification.", size=12),
                    notes_field,
                ], spacing=12),
                width=380,
                height=130,
            ),
            actions=[
                ft.TextButton(content="Cancel", on_click=lambda _: self._close_dialog(dlg)),
                ft.FilledButton(
                    "Create Snapshot",
                    bgcolor=ft.Colors.INDIGO_600,
                    color=ft.Colors.WHITE,
                    on_click=lambda _: self._execute_create_backup(dlg, notes_field.value),
                ),
            ],
        )
        self.app_page.overlay.append(dlg)
        dlg.open = True
        self.app_page.update()

    def _execute_create_backup(self, dlg, notes):
        ok, fn, msg = create_backup(self.user, notes=notes)
        dlg.open = False
        if ok:
            self._refresh_diagnostics()
            self.load_backups()
            self.app_page.snack_bar = ft.SnackBar(ft.Text(f"Backup created: {fn}", size=12), bgcolor=ft.Colors.GREEN_600)
            self.app_page.snack_bar.open = True
        else:
            self.app_page.snack_bar = ft.SnackBar(ft.Text(f"Backup failed: {msg}", size=12), bgcolor=ft.Colors.RED_600)
            self.app_page.snack_bar.open = True
        self.app_page.update()

    def _confirm_restore(self, filename: str):
        dlg = ft.AlertDialog(
            title=ft.Row([ft.Icon(ft.Icons.WARNING_AMBER_ROUNDED, color=ft.Colors.AMBER_800), ft.Text("Confirm Database Restore", weight=ft.FontWeight.BOLD, size=15)], spacing=8),
            content=ft.Container(
                content=ft.Column([
                    ft.Text(f"Are you sure you want to restore from snapshot '{filename}'?", size=13, weight=ft.FontWeight.BOLD),
                    ft.Text("A safety snapshot of the current database will automatically be generated first. Active sessions and operations will be reloaded.", size=12),
                ], spacing=8),
                width=420,
                height=110,
            ),
            actions=[
                ft.TextButton(content="Cancel", on_click=lambda _: self._close_dialog(dlg)),
                ft.FilledButton(
                    "Proceed with Restore",
                    bgcolor=ft.Colors.AMBER_800,
                    color=ft.Colors.WHITE,
                    on_click=lambda _: self._execute_restore(dlg, filename),
                ),
            ],
        )
        self.app_page.overlay.append(dlg)
        dlg.open = True
        self.app_page.update()

    def _execute_restore(self, dlg, filename):
        dlg.open = False
        ok, msg = restore_backup(filename, self.user)
        if ok:
            self._refresh_diagnostics()
            self.load_backups()
            self.app_page.snack_bar = ft.SnackBar(ft.Text(msg, size=12), bgcolor=ft.Colors.GREEN_600)
            self.app_page.snack_bar.open = True
        else:
            self.app_page.snack_bar = ft.SnackBar(ft.Text(f"Restore failed: {msg}", size=12), bgcolor=ft.Colors.RED_600)
            self.app_page.snack_bar.open = True
        self.app_page.update()

    def _close_dialog(self, dlg):
        dlg.open = False
        self.app_page.update()
