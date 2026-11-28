"""Modern SaaS Notifications View built with Flet."""

import flet as ft
from services.notification_service import (
    get_user_notifications,
    mark_all_as_read,
    mark_notification_as_read,
    create_announcement,
    broadcast_role_notification,
)
from flet_views.theme import get_colors


class NotificationsSubView(ft.Column):
    def __init__(self, page: ft.Page, user: dict):
        super().__init__()
        self.app_page = page
        self.user = user
        self.expand = True
        self.spacing = 14

        self.selected_category = "All"
        self.selected_priority = "All"
        self.unread_only = False

        self.list_container = ft.Column(scroll=ft.ScrollMode.AUTO, expand=True, spacing=8)
        self.filter_bar = self._build_filter_bar()

        self.controls = [
            self._build_header(),
            self.filter_bar,
            ft.Container(
                content=self.list_container,
                expand=True,
                padding=14,
                border_radius=12,
                bgcolor=get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)["surface"],
                border=ft.Border.all(1, get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)["border"]),
            ),
        ]
        self.load_data()

    def _build_header(self) -> ft.Control:
        is_admin = self.user.get("role") in ("admin", "owner", "accountant", "hr_manager", "receptionist", "maintenance_supervisor", "housekeeping_manager", "inventory_manager")
        return ft.Row(
            controls=[
                ft.Column(
                    controls=[
                        ft.Text("Notifications & Announcements", size=16, weight=ft.FontWeight.BOLD),
                        ft.Text("Stay updated with hostel dues, maintenance notices, staff alerts, and broadcast announcements", size=12, color=get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)["text_muted"]),
                    ],
                    spacing=2,
                    expand=True,
                ),
                ft.Row(
                    controls=[
                        ft.OutlinedButton(
                            content=ft.Row([ft.Icon(ft.Icons.DONE_ALL_ROUNDED, size=14), ft.Text("Mark all read", size=12)], spacing=4, tight=True),
                            on_click=self._mark_all_read,
                            style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=6), padding=ft.Padding.symmetric(horizontal=10, vertical=6)),
                        ),
                        ft.FilledButton(
                            content=ft.Row([ft.Icon(ft.Icons.CAMPAIGN_ROUNDED, size=14), ft.Text("Broadcast Alert", size=12)], spacing=4, tight=True),
                            style=ft.ButtonStyle(bgcolor=ft.Colors.INDIGO_600, color=ft.Colors.WHITE, shape=ft.RoundedRectangleBorder(radius=6), padding=ft.Padding.symmetric(horizontal=10, vertical=6)),
                            visible=is_admin,
                            on_click=self._open_announcement_dialog,
                        ),
                    ],
                    spacing=6,
                ),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

    def _build_filter_bar(self) -> ft.Control:
        colors = get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)

        self.cat_dropdown = ft.Dropdown(
            label="Category",
            value="All",
            options=[
                ft.dropdown.Option("All"),
                ft.dropdown.Option("General"),
                ft.dropdown.Option("Fees"),
                ft.dropdown.Option("Admissions"),
                ft.dropdown.Option("Complaints"),
                ft.dropdown.Option("Maintenance"),
                ft.dropdown.Option("Inventory"),
                ft.dropdown.Option("Staff Leave"),
            ],
            width=160,
            text_size=12,
            dense=True,
            on_select=self._on_filter_changed,
        )

        self.prio_dropdown = ft.Dropdown(
            label="Priority",
            value="All",
            options=[
                ft.dropdown.Option("All"),
                ft.dropdown.Option("High"),
                ft.dropdown.Option("Normal"),
                ft.dropdown.Option("Low"),
            ],
            width=130,
            text_size=12,
            dense=True,
            on_select=self._on_filter_changed,
        )

        self.unread_switch = ft.Switch(
            label="Unread only",
            value=False,
            label_text_style=ft.TextStyle(size=12),
            on_change=self._on_filter_changed,
        )

        return ft.Container(
            content=ft.Row(
                controls=[
                    ft.Row([ft.Icon(ft.Icons.FILTER_LIST_ROUNDED, size=16, color=colors["text_muted"]), ft.Text("Filters:", size=12, weight=ft.FontWeight.BOLD)], spacing=6),
                    self.cat_dropdown,
                    self.prio_dropdown,
                    self.unread_switch,
                ],
                alignment=ft.MainAxisAlignment.START,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=12,
            ),
            padding=ft.Padding.symmetric(horizontal=12, vertical=8),
            bgcolor=colors["surface_alt"],
            border_radius=8,
            border=ft.Border.all(1, colors["border"]),
        )

    def _on_filter_changed(self, _):
        self.selected_category = self.cat_dropdown.value or "All"
        self.selected_priority = self.prio_dropdown.value or "All"
        self.unread_only = bool(self.unread_switch.value)
        self.load_data()

    def load_data(self):
        colors = get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)
        try:
            notifs = get_user_notifications(
                self.user["id"],
                actor=self.user,
                category=self.selected_category,
                priority=self.selected_priority,
                unread_only=self.unread_only,
            )
            if not notifs:
                self.list_container.controls = [
                    ft.Container(
                        content=ft.Column(
                            controls=[
                                ft.Icon(ft.Icons.NOTIFICATIONS_NONE_ROUNDED, size=36, color=colors["text_muted"]),
                                ft.Text("No notifications match the active filter.", size=13, color=colors["text_muted"]),
                            ],
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                            spacing=6,
                        ),
                        alignment=ft.Alignment.CENTER,
                        padding=30,
                    )
                ]
                self.app_page.update()
                return

            cards = []
            for n in notifs:
                nid = n[0]
                title = n[1]
                msg = n[2]
                is_read = bool(n[3]) if len(n) > 3 else False
                created = n[4] if len(n) > 4 else 'Recently'
                category = str(n[5]) if len(n) > 5 and n[5] else 'General'
                priority = str(n[6]) if len(n) > 6 and n[6] else 'Normal'

                icon_color = ft.Colors.INDIGO_500 if not is_read else colors["text_muted"]

                # Priority styling
                prio_lower = priority.lower()
                if prio_lower == "high":
                    prio_badge_color = ft.Colors.RED_600
                    prio_bg = ft.Colors.RED_50 if self.app_page.theme_mode != ft.ThemeMode.DARK else ft.Colors.RED_900
                elif prio_lower == "low":
                    prio_badge_color = ft.Colors.GREY_600
                    prio_bg = ft.Colors.GREY_100 if self.app_page.theme_mode != ft.ThemeMode.DARK else ft.Colors.GREY_800
                else:
                    prio_badge_color = ft.Colors.BLUE_600
                    prio_bg = ft.Colors.BLUE_50 if self.app_page.theme_mode != ft.ThemeMode.DARK else ft.Colors.BLUE_900

                card = ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Icon(ft.Icons.NOTIFICATIONS_ACTIVE_ROUNDED if not is_read else ft.Icons.NOTIFICATIONS_NONE_ROUNDED, size=18, color=icon_color),
                            ft.Column(
                                controls=[
                                    ft.Row(
                                        controls=[
                                            ft.Text(title, size=13, weight=ft.FontWeight.BOLD if not is_read else ft.FontWeight.W_500),
                                            ft.Container(
                                                content=ft.Text("NEW", size=9, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                                                padding=ft.Padding.symmetric(horizontal=5, vertical=1),
                                                border_radius=4,
                                                bgcolor=ft.Colors.INDIGO_500,
                                                visible=not is_read,
                                            ),
                                            ft.Container(
                                                content=ft.Text(priority.upper(), size=9, weight=ft.FontWeight.BOLD, color=prio_badge_color),
                                                padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                                                border_radius=4,
                                                bgcolor=prio_bg,
                                                border=ft.Border.all(0.8, prio_badge_color),
                                            ),
                                            ft.Container(
                                                content=ft.Text(category, size=9, weight=ft.FontWeight.W_600, color=colors["text_muted"]),
                                                padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                                                border_radius=4,
                                                bgcolor=colors["surface"],
                                                border=ft.Border.all(0.8, colors["border"]),
                                            ),
                                        ],
                                        spacing=6,
                                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                    ),
                                    ft.Text(msg, size=12),
                                    ft.Text(str(created or "Just now"), size=10, color=colors["text_muted"]),
                                ],
                                spacing=4,
                                expand=True,
                            ),
                            ft.IconButton(
                                icon=ft.Icons.CHECK_ROUNDED,
                                icon_size=16,
                                tooltip="Mark as read",
                                visible=not is_read,
                                on_click=lambda e, notif_id=nid: self._mark_read(notif_id),
                            ),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=12,
                    ),
                    padding=12,
                    border_radius=8,
                    bgcolor=colors["surface_alt"] if is_read else colors["accent_soft"],
                    border=ft.Border.all(1, colors["border"]),
                )
                cards.append(card)

            self.list_container.controls = cards
            self.app_page.update()
        except Exception as err:
            self.list_container.controls = [ft.Text(f"Error loading notifications: {err}", color=ft.Colors.RED_400, size=12)]
            self.app_page.update()

    def _mark_read(self, nid: int):
        mark_notification_as_read(nid, actor=self.user)
        self.load_data()
        for c in self.app_page.controls:
            if hasattr(c, "update_sidebar_badges"):
                c.update_sidebar_badges()

    def _mark_all_read(self, _):
        mark_all_as_read(self.user["id"], actor=self.user)
        self.load_data()
        for c in self.app_page.controls:
            if hasattr(c, "update_sidebar_badges"):
                c.update_sidebar_badges()
        self.app_page.snack_bar = ft.SnackBar(ft.Text("All notifications marked as read.", size=12), bgcolor=ft.Colors.GREEN_600)
        self.app_page.snack_bar.open = True
        self.app_page.update()

    def _open_announcement_dialog(self, _):
        target_dropdown = ft.Dropdown(
            label="Target Audience",
            value="all",
            options=[
                ft.dropdown.Option("all", "All Hostel Residents & Staff"),
                ft.dropdown.Option("student", "Students Only"),
                ft.dropdown.Option("parent", "Parents Only"),
                ft.dropdown.Option("guard", "Security Guards"),
                ft.dropdown.Option("mess", "Mess Staff"),
                ft.dropdown.Option("receptionist", "Receptionists"),
                ft.dropdown.Option("maintenance_supervisor", "Maintenance Team"),
                ft.dropdown.Option("housekeeping_manager", "Housekeeping Team"),
                ft.dropdown.Option("hr_manager", "HR & Staff Management"),
                ft.dropdown.Option("inventory_manager", "Inventory Staff"),
            ],
            dense=True,
            text_size=12,
        )

        category_dropdown = ft.Dropdown(
            label="Category",
            value="General",
            options=[
                ft.dropdown.Option("General"),
                ft.dropdown.Option("Fees"),
                ft.dropdown.Option("Admissions"),
                ft.dropdown.Option("Complaints"),
                ft.dropdown.Option("Maintenance"),
                ft.dropdown.Option("Inventory"),
                ft.dropdown.Option("Staff Leave"),
            ],
            dense=True,
            text_size=12,
        )

        priority_dropdown = ft.Dropdown(
            label="Priority Level",
            value="Normal",
            options=[
                ft.dropdown.Option("Normal"),
                ft.dropdown.Option("High"),
                ft.dropdown.Option("Low"),
            ],
            dense=True,
            text_size=12,
        )

        title_field = ft.TextField(label="Announcement Title", border_radius=8, text_size=12, dense=True)
        msg_field = ft.TextField(label="Detailed Message", multiline=True, min_lines=3, border_radius=8, text_size=12, dense=True)

        dlg = ft.AlertDialog(
            title=ft.Row([ft.Icon(ft.Icons.CAMPAIGN_ROUNDED, color=ft.Colors.INDIGO_600, size=22), ft.Text("Broadcast ERP Notification", weight=ft.FontWeight.BOLD, size=16)], spacing=8),
            content=ft.Container(
                content=ft.Column(
                    [
                        ft.Row([target_dropdown, priority_dropdown], spacing=10),
                        category_dropdown,
                        title_field,
                        msg_field,
                    ],
                    spacing=10,
                ),
                width=420,
                height=280,
            ),
            actions=[
                ft.TextButton(content="Cancel", on_click=lambda _: self._close_dialog(dlg)),
                ft.FilledButton(
                    "Broadcast Now",
                    bgcolor=ft.Colors.INDIGO_600,
                    color=ft.Colors.WHITE,
                    on_click=lambda _: self._send_broadcast(
                        dlg,
                        target_dropdown.value,
                        title_field.value,
                        msg_field.value,
                        category_dropdown.value,
                        priority_dropdown.value,
                    ),
                ),
            ],
        )
        self.app_page.overlay.append(dlg)
        dlg.open = True
        self.app_page.update()

    def _close_dialog(self, dlg):
        dlg.open = False
        self.app_page.update()

    def _send_broadcast(self, dlg, target_role, title, msg, category, priority):
        success, res = broadcast_role_notification(
            target_role=target_role,
            title=title,
            message=msg,
            category=category,
            priority=priority,
            actor=self.user,
        )
        if success:
            dlg.open = False
            self.load_data()
            self.app_page.snack_bar = ft.SnackBar(ft.Text(res, size=12), bgcolor=ft.Colors.GREEN_600)
            self.app_page.snack_bar.open = True
        else:
            self.app_page.snack_bar = ft.SnackBar(ft.Text(f"Failed: {res}", size=12), bgcolor=ft.Colors.RED_600)
            self.app_page.snack_bar.open = True
        self.app_page.update()
