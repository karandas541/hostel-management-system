"""
Mess & Dining Management SubView.
Provides interactive inspection, day filtering, meal schedule editing,
and student announcement broadcasts for Hostel Wardens (Admin) and Owners.
"""

from datetime import datetime
import flet as ft
from flet_views.theme import get_colors
from services.mess_service import (
    DAYS_ORDER,
    get_weekly_mess_menu,
    get_mess_menu_by_day,
    update_mess_menu_day,
    reset_mess_menu_to_default,
    broadcast_mess_menu_notice,
)


class MessMenuSubView(ft.Column):
    def __init__(self, page: ft.Page, user: dict, on_navigate=None, toggle_theme_fn=None):
        super().__init__()
        self.app_page = page
        self.user = user
        self.on_navigate = on_navigate
        self.toggle_theme_fn = toggle_theme_fn
        self.expand = True
        self.spacing = 16
        self.scroll = ft.ScrollMode.AUTO

        self.selected_day = "All"
        self.active_day = datetime.now().strftime("%A")
        self.menu_data = []

        self.content_container = ft.Column(spacing=14, expand=True)
        self.controls = [
            ft.Container(
                content=self.content_container,
                padding=ft.Padding.symmetric(horizontal=16, vertical=16),
                expand=True,
            )
        ]

        self.load_data()

    def load_data(self):
        try:
            self.menu_data = get_weekly_mess_menu(actor=self.user)
        except Exception:
            self.menu_data = []
        self._render()

    def _apply_card_hover(self, container: ft.Container, is_dark: bool, hover_scale=1.02, accent_glow=None):
        def _hover_handler(e):
            is_hovered = (e.data == "true")
            container.scale = ft.Scale(hover_scale if is_hovered else 1.0)
            if is_hovered:
                glow_color = accent_glow if accent_glow else (ft.Colors.INDIGO_400 if is_dark else ft.Colors.INDIGO_300)
                container.shadow = ft.BoxShadow(
                    blur_radius=14,
                    spread_radius=1,
                    color=ft.Colors.with_opacity(0.24 if is_dark else 0.16, glow_color),
                    offset=ft.Offset(0, 4),
                )
            else:
                container.shadow = None
            container.update()

        container.on_hover = _hover_handler
        container.animate_scale = ft.Animation(160, ft.AnimationCurve.EASE_OUT)

    def _render(self):
        is_dark = self.app_page.theme_mode == ft.ThemeMode.DARK
        colors = get_colors(is_dark)

        header = self._build_header(colors, is_dark)
        spotlight = self._build_today_spotlight(colors, is_dark)
        filter_bar = self._build_filter_bar(colors)
        cards_grid = self._build_cards_grid(colors, is_dark)

        self.content_container.controls = [
            header,
            spotlight,
            filter_bar,
            cards_grid,
        ]
        self.app_page.update()

    # ── Header Banner ──────────────────────────────────────────────────────────
    def _build_header(self, colors: dict, is_dark: bool) -> ft.Control:
        can_edit = self.user.get("role") in ("admin", "owner", "mess")

        actions = []
        if can_edit:
            actions.append(
                ft.FilledButton(
                    content=ft.Row(
                        controls=[
                            ft.Icon(ft.Icons.EDIT_CALENDAR_ROUNDED, size=15, color=ft.Colors.WHITE),
                            ft.Text("Edit Meal Schedule", size=12, weight=ft.FontWeight.BOLD),
                        ],
                        spacing=6,
                        tight=True,
                    ),
                    bgcolor=ft.Colors.INDIGO_600,
                    style=ft.ButtonStyle(
                        shape=ft.RoundedRectangleBorder(radius=10),
                        padding=ft.Padding.symmetric(horizontal=14, vertical=10),
                    ),
                    on_click=lambda _: self._open_edit_dialog(),
                )
            )
            actions.append(
                ft.OutlinedButton(
                    content=ft.Row(
                        controls=[
                            ft.Icon(ft.Icons.RESTART_ALT_ROUNDED, size=15, color=colors["text_muted"]),
                            ft.Text("Reset Defaults", size=12, weight=ft.FontWeight.BOLD, color=colors["text"]),
                        ],
                        spacing=6,
                        tight=True,
                    ),
                    style=ft.ButtonStyle(
                        shape=ft.RoundedRectangleBorder(radius=10),
                        side=ft.BorderSide(1, colors["border"]),
                        padding=ft.Padding.symmetric(horizontal=12, vertical=10),
                    ),
                    on_click=lambda _: self._confirm_reset_dialog(colors),
                )
            )

        if self.toggle_theme_fn:
            actions.append(
                ft.IconButton(
                    icon=ft.Icons.DARK_MODE_ROUNDED if not is_dark else ft.Icons.LIGHT_MODE_ROUNDED,
                    tooltip="Toggle Dark/Light Mode",
                    icon_color=colors["text_muted"],
                    on_click=lambda _: self.toggle_theme_fn(),
                )
            )

        actions.append(
            ft.IconButton(
                icon=ft.Icons.REFRESH_ROUNDED,
                tooltip="Refresh Mess Menu",
                icon_color=colors["text_muted"],
                on_click=lambda _: self.load_data(),
            )
        )

        role_badge = "OWNER CONTROL" if self.user.get("role") == "owner" else ("MESS MANAGER" if self.user.get("role") == "mess" else ("WARDEN ACCESS" if self.user.get("role") == "admin" else "STUDENT VIEW"))
        badge_bg = ft.Colors.AMBER_600 if self.user.get("role") == "owner" else (ft.Colors.TEAL_600 if self.user.get("role") == "mess" else (ft.Colors.INDIGO_600 if self.user.get("role") == "admin" else ft.Colors.BLUE_600))

        header_container = ft.Container(
            content=ft.ResponsiveRow(
                controls=[
                    ft.Container(
                        content=ft.Column(
                            controls=[
                                ft.Row(
                                    controls=[
                                        ft.Container(
                                            content=ft.Icon(ft.Icons.RESTAURANT_MENU_ROUNDED, size=18, color=ft.Colors.WHITE),
                                            width=34,
                                            height=34,
                                            border_radius=8,
                                            bgcolor=ft.Colors.AMBER_700 if self.user.get("role") == "owner" else ft.Colors.INDIGO_600,
                                            alignment=ft.Alignment.CENTER,
                                        ),
                                        ft.Column(
                                            controls=[
                                                ft.Row(
                                                    controls=[
                                                        ft.Text("Hostel Dining & Mess Menu", size=15, weight=ft.FontWeight.BOLD, color=colors["text"]),
                                                        ft.Container(
                                                            content=ft.Text(role_badge, size=8.5, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                                                            padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                                                            border_radius=5,
                                                            bgcolor=badge_bg,
                                                        ),
                                                    ],
                                                    spacing=6,
                                                ),
                                                ft.Text(
                                                    "Supervise daily breakfast, lunch, evening snacks, and dinner schedules. Updates reflect immediately for all residents.",
                                                    size=11,
                                                    color=colors["text_muted"],
                                                ),
                                            ],
                                            spacing=2,
                                            expand=True,
                                        ),
                                    ],
                                    spacing=12,
                                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                ),
                            ],
                            spacing=4,
                        ),
                        col={"xs": 12, "md": 7},
                    ),
                    ft.Container(
                        content=ft.Row(
                            controls=actions,
                            spacing=8,
                            alignment=ft.MainAxisAlignment.END,
                            wrap=True,
                        ),
                        col={"xs": 12, "md": 5},
                        alignment=ft.Alignment.CENTER_RIGHT,
                    ),
                ],
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            padding=ft.Padding.all(18),
            border_radius=14,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, colors["border"]),
        )
        self._apply_card_hover(header_container, is_dark, hover_scale=1.005)
        return header_container

    # ── Today's Spotlight Hero Card ───────────────────────────────────────────
    def _build_today_spotlight(self, colors: dict, is_dark: bool) -> ft.Control:
        today_name = datetime.now().strftime("%A")
        today_date = datetime.now().strftime("%d %B %Y")

        today_item = None
        for item in self.menu_data:
            if item["day_of_week"].lower() == today_name.lower():
                today_item = item
                break

        if not today_item:
            today_item = {
                "day_of_week": today_name,
                "breakfast": "Aloo Paratha, Curd, Tea / Coffee",
                "lunch": "Dal Makhani, Rice, Roti, Seasonal Veg, Salad",
                "snacks": "Samosa, Masala Chai",
                "dinner": "Paneer Butter Masala, Roti, Jeera Rice, Gulab Jamun",
            }

        can_edit = self.user.get("role") in ("admin", "owner", "mess")

        def _make_meal_tile(meal_title: str, timing: str, items: str, icon, accent_col):
            tile = ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Row(
                            controls=[
                                ft.Container(
                                    content=ft.Icon(icon, size=15, color=accent_col),
                                    width=28,
                                    height=28,
                                    border_radius=7,
                                    bgcolor=ft.Colors.with_opacity(0.12, accent_col),
                                    alignment=ft.Alignment.CENTER,
                                ),
                                ft.Column(
                                    controls=[
                                        ft.Text(meal_title.upper(), size=10, weight=ft.FontWeight.BOLD, color=accent_col),
                                        ft.Text(timing, size=9.5, color=colors["text_muted"]),
                                    ],
                                    spacing=1,
                                    expand=True,
                                ),
                            ],
                            spacing=8,
                            vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        ),
                        ft.Divider(height=1, color=colors["border"]),
                        ft.Text(
                            items,
                            size=10.5,
                            weight=ft.FontWeight.W_500,
                            color=colors["text"],
                            no_wrap=False,
                        ),
                    ],
                    spacing=6,
                ),
                padding=10,
                border_radius=10,
                bgcolor=colors["surface_alt"],
                border=ft.Border.all(1, colors["border"]),
                col={"xs": 12, "sm": 6, "md": 3},
            )
            self._apply_card_hover(tile, is_dark, hover_scale=1.02, accent_glow=accent_col)
            return tile

        box_b = _make_meal_tile("Breakfast", "7:30 AM - 9:30 AM", today_item["breakfast"], ft.Icons.FREE_BREAKFAST_ROUNDED, ft.Colors.AMBER_600)
        box_l = _make_meal_tile("Lunch", "12:30 PM - 2:30 PM", today_item["lunch"], ft.Icons.LUNCH_DINING_ROUNDED, ft.Colors.GREEN_600)
        box_s = _make_meal_tile("Evening Snacks", "5:00 PM - 6:30 PM", today_item["snacks"], ft.Icons.BAKERY_DINING_ROUNDED, ft.Colors.ORANGE_600)
        box_d = _make_meal_tile("Dinner", "8:00 PM - 10:00 PM", today_item["dinner"], ft.Icons.DINNER_DINING_ROUNDED, ft.Colors.INDIGO_600)

        hero_actions = []
        if can_edit:
            hero_actions.append(
                ft.FilledButton(
                    content=ft.Row(
                        controls=[
                            ft.Icon(ft.Icons.EDIT_ROUNDED, size=14, color=ft.Colors.WHITE),
                            ft.Text(f"Edit {today_name}'s Menu", size=11, weight=ft.FontWeight.BOLD),
                        ],
                        spacing=6,
                        tight=True,
                    ),
                    bgcolor=ft.Colors.INDIGO_600,
                    style=ft.ButtonStyle(
                        shape=ft.RoundedRectangleBorder(radius=8),
                        padding=ft.Padding.symmetric(horizontal=12, vertical=8),
                    ),
                    on_click=lambda _, itm=today_item: self._open_edit_dialog(itm),
                )
            )
            hero_actions.append(
                ft.OutlinedButton(
                    content=ft.Row(
                        controls=[
                            ft.Icon(ft.Icons.CAMPAIGN_ROUNDED, size=14, color=ft.Colors.AMBER_600),
                            ft.Text("Broadcast Today's Menu", size=11, weight=ft.FontWeight.BOLD, color=colors["text"]),
                        ],
                        spacing=6,
                        tight=True,
                    ),
                    style=ft.ButtonStyle(
                        shape=ft.RoundedRectangleBorder(radius=8),
                        side=ft.BorderSide(1, colors["border"]),
                        padding=ft.Padding.symmetric(horizontal=12, vertical=8),
                    ),
                    on_click=lambda _, d=today_name: self._handle_broadcast_notice(d),
                )
            )

        card = ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Row(
                                controls=[
                                    ft.Icon(ft.Icons.TODAY_ROUNDED, size=16, color=ft.Colors.INDIGO_600),
                                    ft.Text(f"TODAY'S SPECIAL SERVING: {today_name.upper()}", size=12, weight=ft.FontWeight.BOLD, color=colors["text"]),
                                    ft.Container(
                                        content=ft.Text(today_date, size=9.5, weight=ft.FontWeight.BOLD, color=ft.Colors.INDIGO_600),
                                        padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                                        border_radius=6,
                                        bgcolor=ft.Colors.with_opacity(0.12, ft.Colors.INDIGO_600),
                                    ),
                                ],
                                spacing=6,
                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                            ),
                            ft.Container(expand=True),
                            ft.Row(controls=hero_actions, spacing=6),
                        ],
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    ft.Divider(height=1, color=colors["border"]),
                    ft.ResponsiveRow(controls=[box_b, box_l, box_s, box_d], spacing=10, run_spacing=10),
                ],
                spacing=10,
            ),
            padding=12,
            border_radius=12,
            bgcolor=colors["surface"],
            border=ft.Border.all(1.5, ft.Colors.INDIGO_500 if is_dark else ft.Colors.INDIGO_200),
        )
        self._apply_card_hover(card, is_dark, hover_scale=1.005)
        return card

    # ── Day Filter Bar ────────────────────────────────────────────────────────
    def _build_filter_bar(self, colors: dict) -> ft.Control:
        days = ["All"] + DAYS_ORDER

        chips = []
        for d in days:
            is_sel = (self.selected_day == d)
            label = "All Days (7)" if d == "All" else d
            chip = ft.Container(
                content=ft.Text(
                    label,
                    size=11,
                    weight=ft.FontWeight.BOLD if is_sel else ft.FontWeight.NORMAL,
                    color=ft.Colors.WHITE if is_sel else colors["text_muted"],
                ),
                padding=ft.Padding.symmetric(horizontal=12, vertical=7),
                border_radius=8,
                bgcolor=ft.Colors.INDIGO_600 if is_sel else colors["surface_alt"],
                border=ft.Border.all(1, ft.Colors.INDIGO_500 if is_sel else colors["border"]),
                on_click=lambda _, day_name=d: self._set_day_filter(day_name),
                ink=True,
            )
            chips.append(chip)

        return ft.Container(
            content=ft.Row(
                controls=[
                    ft.Row(controls=chips, spacing=8, wrap=True, expand=True),
                    ft.Text(f"Showing {7 if self.selected_day == 'All' else 1} Days", size=11, color=colors["text_muted"], weight=ft.FontWeight.W_500),
                ],
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            padding=ft.Padding.symmetric(horizontal=4, vertical=2),
        )

    def _set_day_filter(self, day_name: str):
        self.selected_day = day_name
        if day_name != "All":
            self.active_day = day_name
        self._render()

    def _select_day_card(self, day_name: str):
        self.active_day = day_name
        self._render()

    # ── Weekly 7-Day Schedule Cards Grid ──────────────────────────────────────
    def _build_cards_grid(self, colors: dict, is_dark: bool) -> ft.Control:
        today_name = datetime.now().strftime("%A").lower()
        active_name = (self.active_day or today_name).lower()
        can_edit = self.user.get("role") in ("admin", "owner", "mess")

        filtered = []
        for item in self.menu_data:
            if self.selected_day == "All" or item["day_of_week"].lower() == self.selected_day.lower():
                filtered.append(item)

        day_cards = []
        for item in filtered:
            d_name = item["day_of_week"]
            is_today = (d_name.lower() == today_name)
            is_selected = (d_name.lower() == active_name)

            badges = []
            if is_selected:
                badges.append(
                    ft.Container(
                        content=ft.Row(
                            controls=[
                                ft.Icon(ft.Icons.CHECK_CIRCLE_ROUNDED, size=11, color=ft.Colors.WHITE),
                                ft.Text("SELECTED", size=9, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                            ],
                            spacing=3,
                            tight=True,
                        ),
                        padding=ft.Padding.symmetric(horizontal=7, vertical=2),
                        border_radius=6,
                        bgcolor=ft.Colors.INDIGO_600,
                    )
                )
            if is_today:
                badges.append(
                    ft.Container(
                        content=ft.Text("TODAY", size=9, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_700 if not is_dark else ft.Colors.GREEN_300),
                        padding=ft.Padding.symmetric(horizontal=7, vertical=2),
                        border_radius=6,
                        bgcolor=ft.Colors.GREEN_100 if not is_dark else ft.Colors.with_opacity(0.2, ft.Colors.GREEN_500),
                        border=ft.Border.all(1, ft.Colors.GREEN_400 if not is_dark else ft.Colors.GREEN_700),
                    )
                )

            updated_by_text = f"Updated by: {item.get('updated_by_name', 'Hostel Management')}"
            if item.get("updated_at"):
                updated_by_text += f" ({item['updated_at'][:10]})"

            def _meal_row(title, text_val, icon, icon_col):
                return ft.Row(
                    controls=[
                        ft.Container(
                            content=ft.Icon(icon, size=12, color=icon_col),
                            width=20,
                            height=20,
                            border_radius=5,
                            bgcolor=ft.Colors.with_opacity(0.12, icon_col),
                            alignment=ft.Alignment.CENTER,
                        ),
                        ft.Column(
                            controls=[
                                ft.Text(title, size=9.5, weight=ft.FontWeight.BOLD, color=colors["text_muted"]),
                                ft.Text(text_val, size=10.5, weight=ft.FontWeight.W_500, color=colors["text"]),
                            ],
                            spacing=1,
                            expand=True,
                        ),
                    ],
                    spacing=6,
                    vertical_alignment=ft.CrossAxisAlignment.START,
                )

            actions = []
            if can_edit:
                actions.append(
                    ft.FilledButton(
                        content=ft.Row(
                            controls=[
                                ft.Icon(ft.Icons.EDIT_ROUNDED, size=13, color=ft.Colors.WHITE),
                                ft.Text("Edit", size=11, weight=ft.FontWeight.BOLD),
                            ],
                            spacing=4,
                            tight=True,
                        ),
                        bgcolor=ft.Colors.INDIGO_600,
                        style=ft.ButtonStyle(
                            shape=ft.RoundedRectangleBorder(radius=6),
                            padding=ft.Padding.symmetric(horizontal=10, vertical=6),
                        ),
                        on_click=lambda _, itm=item: self._open_edit_dialog(itm),
                    )
                )
                actions.append(
                    ft.IconButton(
                        icon=ft.Icons.CAMPAIGN_ROUNDED,
                        icon_size=16,
                        icon_color=ft.Colors.AMBER_600,
                        tooltip=f"Broadcast {d_name}'s menu notice to all students",
                        on_click=lambda _, d=d_name: self._handle_broadcast_notice(d),
                    )
                )

            if is_selected:
                card_border = ft.Border.all(2, ft.Colors.INDIGO_500 if is_dark else ft.Colors.INDIGO_600)
                card_bg = ft.Colors.with_opacity(0.12, ft.Colors.INDIGO_400) if is_dark else ft.Colors.INDIGO_50
            elif is_today:
                card_border = ft.Border.all(1.5, ft.Colors.GREEN_500 if is_dark else ft.Colors.GREEN_600)
                card_bg = ft.Colors.with_opacity(0.04, ft.Colors.GREEN_400) if is_dark else ft.Colors.with_opacity(0.2, ft.Colors.GREEN_50)
            else:
                card_border = ft.Border.all(1, colors["border"])
                card_bg = colors["surface"]

            col_width = {"xs": 12, "md": 6, "lg": 4} if self.selected_day == "All" else {"xs": 12}

            card = ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Row(
                            controls=[
                                ft.Row(
                                    controls=[
                                        ft.Icon(
                                            ft.Icons.CALENDAR_MONTH_ROUNDED,
                                            size=14,
                                            color=ft.Colors.INDIGO_600 if is_selected else (ft.Colors.GREEN_600 if is_today else colors["text_muted"])
                                        ),
                                        ft.Text(
                                            d_name,
                                            size=12,
                                            weight=ft.FontWeight.BOLD,
                                            color=ft.Colors.INDIGO_400 if (is_selected or is_today) else colors["text"]
                                        ),
                                    ] + badges,
                                    spacing=5,
                                ),
                                ft.Row(controls=actions, spacing=3),
                            ],
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                            vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        ),
                        ft.Divider(height=1, color=colors["border"]),
                        _meal_row("Breakfast (7:30 - 9:30 AM)", item["breakfast"], ft.Icons.FREE_BREAKFAST_ROUNDED, ft.Colors.AMBER_600),
                        _meal_row("Lunch (12:30 - 2:30 PM)", item["lunch"], ft.Icons.LUNCH_DINING_ROUNDED, ft.Colors.GREEN_600),
                        _meal_row("Evening Snacks (5:00 - 6:30 PM)", item["snacks"], ft.Icons.BAKERY_DINING_ROUNDED, ft.Colors.ORANGE_600),
                        _meal_row("Dinner (8:00 - 10:00 PM)", item["dinner"], ft.Icons.DINNER_DINING_ROUNDED, ft.Colors.INDIGO_600),
                        ft.Divider(height=1, color=colors["border"]),
                        ft.Text(updated_by_text, size=9, color=colors["text_muted"]),
                    ],
                    spacing=6,
                ),
                padding=10,
                border_radius=10,
                bgcolor=card_bg,
                border=card_border,
                col=col_width,
                ink=True,
                tooltip=f"Click to select {d_name}'s meal schedule",
                on_click=lambda _, d=d_name: self._select_day_card(d),
            )
            self._apply_card_hover(card, is_dark, hover_scale=1.015)
            day_cards.append(card)

        return ft.ResponsiveRow(controls=day_cards, spacing=14, run_spacing=14)

    # ── Edit Meal Schedule Dialog ─────────────────────────────────────────────
    def _open_edit_dialog(self, day_item: dict = None):
        is_dark = self.app_page.theme_mode == ft.ThemeMode.DARK
        colors = get_colors(is_dark)

        default_day = day_item["day_of_week"] if day_item else (
            self.active_day if self.active_day and self.active_day != "All" else (
                self.selected_day if self.selected_day != "All" else "Monday"
            )
        )

        day_dropdown = ft.Dropdown(
            label="Day of the Week",
            value=default_day,
            options=[ft.dropdown.Option(d) for d in DAYS_ORDER],
            border_radius=8,
            expand=True,
        )

        breakfast_field = ft.TextField(
            label="Breakfast (7:30 AM - 9:30 AM)",
            value=day_item["breakfast"] if day_item else "",
            hint_text="e.g. Aloo Paratha, Curd, Pickle, Tea / Coffee",
            multiline=True,
            min_lines=2,
            max_lines=2,
            border_radius=8,
        )

        lunch_field = ft.TextField(
            label="Lunch (12:30 PM - 2:30 PM)",
            value=day_item["lunch"] if day_item else "",
            hint_text="e.g. Dal Makhani, Rice, Roti, Seasonal Veg, Salad",
            multiline=True,
            min_lines=2,
            max_lines=2,
            border_radius=8,
        )

        snacks_field = ft.TextField(
            label="Evening Snacks (5:00 PM - 6:30 PM)",
            value=day_item["snacks"] if day_item else "",
            hint_text="e.g. Samosa, Green Chutney, Masala Chai",
            multiline=True,
            min_lines=2,
            max_lines=2,
            border_radius=8,
        )

        dinner_field = ft.TextField(
            label="Dinner (8:00 PM - 10:00 PM)",
            value=day_item["dinner"] if day_item else "",
            hint_text="e.g. Paneer Butter Masala, Roti, Jeera Rice, Gulab Jamun",
            multiline=True,
            min_lines=2,
            max_lines=2,
            border_radius=8,
        )

        broadcast_checkbox = ft.Checkbox(
            label="Broadcast announcement & notification to all students",
            value=True,
        )

        def _on_day_change(_):
            selected = day_dropdown.value
            for item in self.menu_data:
                if item["day_of_week"].lower() == selected.lower():
                    breakfast_field.value = item["breakfast"]
                    lunch_field.value = item["lunch"]
                    snacks_field.value = item["snacks"]
                    dinner_field.value = item["dinner"]
                    self.app_page.update()
                    break

        day_dropdown.on_select = _on_day_change
        try:
            day_dropdown.on_change = _on_day_change
        except Exception:
            pass

        # If day_item was not passed, load values for default_day
        if not day_item:
            for item in self.menu_data:
                if item["day_of_week"].lower() == default_day.lower():
                    breakfast_field.value = item["breakfast"]
                    lunch_field.value = item["lunch"]
                    snacks_field.value = item["snacks"]
                    dinner_field.value = item["dinner"]
                    break

        error_text = ft.Text("", size=12, color=ft.Colors.RED_500, visible=False)

        def _save(_):
            day_val = day_dropdown.value
            b_val = breakfast_field.value.strip()
            l_val = lunch_field.value.strip()
            s_val = snacks_field.value.strip()
            d_val = dinner_field.value.strip()

            if not b_val or not l_val or not s_val or not d_val:
                error_text.value = "All 4 meals (Breakfast, Lunch, Snacks, Dinner) are required."
                error_text.visible = True
                self.app_page.update()
                return

            ok, msg = update_mess_menu_day(
                day_of_week=day_val,
                breakfast=b_val,
                lunch=l_val,
                snacks=s_val,
                dinner=d_val,
                actor=self.user,
            )

            if not ok:
                error_text.value = msg
                error_text.visible = True
                self.app_page.update()
                return

            if broadcast_checkbox.value:
                broadcast_mess_menu_notice(day_val, actor=self.user)

            self._close_dialog(dlg)
            self._show_toast(f"Mess menu for {day_val} updated successfully!")
            self.load_data()

        dlg = ft.AlertDialog(
            modal=False,
            title=ft.Row(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Icon(ft.Icons.RESTAURANT_MENU_ROUNDED, color=ft.Colors.INDIGO_600),
                            ft.Text("Update Day Meal Schedule", weight=ft.FontWeight.BOLD, size=16),
                        ],
                        spacing=8,
                    ),
                    ft.IconButton(
                        icon=ft.Icons.CLOSE_ROUNDED,
                        icon_size=20,
                        tooltip="Close dialog",
                        on_click=lambda _: self._close_dialog(dlg),
                    ),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            ),
            content=ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Text("Edit dietary offerings for the chosen weekday. Changes publish immediately.", size=11, color=colors["text_muted"]),
                        day_dropdown,
                        ft.ResponsiveRow(
                            controls=[
                                ft.Container(content=breakfast_field, col={"xs": 12, "sm": 6}),
                                ft.Container(content=lunch_field, col={"xs": 12, "sm": 6}),
                                ft.Container(content=snacks_field, col={"xs": 12, "sm": 6}),
                                ft.Container(content=dinner_field, col={"xs": 12, "sm": 6}),
                            ],
                            spacing=10,
                            run_spacing=10,
                        ),
                        broadcast_checkbox,
                        error_text,
                    ],
                    spacing=8,
                    tight=True,
                    scroll=ft.ScrollMode.AUTO,
                ),
                width=580,
                height=340,
            ),
            actions=[
                ft.TextButton(
                    "Cancel",
                    on_click=lambda _: self._close_dialog(dlg),
                    style=ft.ButtonStyle(padding=ft.Padding.symmetric(horizontal=16, vertical=10)),
                ),
                ft.FilledButton(
                    "Save Meal Schedule",
                    bgcolor=ft.Colors.INDIGO_600,
                    style=ft.ButtonStyle(
                        shape=ft.RoundedRectangleBorder(radius=8),
                        padding=ft.Padding.symmetric(horizontal=18, vertical=10),
                    ),
                    on_click=_save,
                ),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
            shape=ft.RoundedRectangleBorder(radius=14),
        )

        try:
            self.app_page.show_dialog(dlg)
        except Exception:
            dlg.open = True
            if dlg not in self.app_page.overlay:
                self.app_page.overlay.append(dlg)
            self.app_page.update()

    # ── Confirm Reset Dialog ──────────────────────────────────────────────────
    def _confirm_reset_dialog(self, colors: dict):
        def _do_reset(_):
            ok, msg = reset_mess_menu_to_default(actor=self.user)
            self._close_dialog(dlg)
            if ok:
                self._show_toast("Weekly mess menu restored to system defaults.")
                self.load_data()
            else:
                self._show_toast(msg, is_error=True)

        dlg = ft.AlertDialog(
            modal=False,
            title=ft.Row(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Icon(ft.Icons.WARNING_ROUNDED, color=ft.Colors.AMBER_600),
                            ft.Text("Reset Weekly Mess Menu?", weight=ft.FontWeight.BOLD, size=16),
                        ],
                        spacing=8,
                    ),
                    ft.IconButton(
                        icon=ft.Icons.CLOSE_ROUNDED,
                        icon_size=20,
                        tooltip="Close dialog",
                        on_click=lambda _: self._close_dialog(dlg),
                    ),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            ),
            content=ft.Text(
                "Are you sure you want to reset all 7 days of the mess menu back to default hostel recipes? "
                "Any custom dishes will be overwritten.",
                size=12,
                color=colors["text"],
            ),
            actions=[
                ft.TextButton(
                    "Cancel",
                    on_click=lambda _: self._close_dialog(dlg),
                    style=ft.ButtonStyle(padding=ft.Padding.symmetric(horizontal=16, vertical=10)),
                ),
                ft.FilledButton(
                    "Reset to Defaults",
                    bgcolor=ft.Colors.RED_600,
                    style=ft.ButtonStyle(
                        shape=ft.RoundedRectangleBorder(radius=8),
                        padding=ft.Padding.symmetric(horizontal=18, vertical=10),
                    ),
                    on_click=_do_reset,
                ),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
            shape=ft.RoundedRectangleBorder(radius=14),
        )
        try:
            self.app_page.show_dialog(dlg)
        except Exception:
            dlg.open = True
            if dlg not in self.app_page.overlay:
                self.app_page.overlay.append(dlg)
            self.app_page.update()

    def _handle_broadcast_notice(self, day_name: str):
        ok, msg = broadcast_mess_menu_notice(day_name, actor=self.user)
        self._show_toast(msg, is_error=not ok)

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
        try:
            self.app_page.update()
        except Exception:
            pass

    def _show_toast(self, message: str, is_error: bool = False):
        sb = ft.SnackBar(
            content=ft.Text(message, color=ft.Colors.WHITE, size=12, weight=ft.FontWeight.W_500),
            bgcolor=ft.Colors.RED_600 if is_error else ft.Colors.GREEN_600,
            duration=ft.Duration(seconds=3),
        )
        try:
            self.app_page.snack_bar = sb
        except Exception:
            try:
                self.app_page.show_dialog(sb)
            except Exception:
                pass
        try:
            self.app_page.update()
        except Exception:
            pass
