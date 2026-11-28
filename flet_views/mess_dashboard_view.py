"""Modern SaaS Mess & Dining Command Dashboard built with Flet.
Authorized for Mess Incharge (Chef / Manager), Hostel Owner, and Admin.
"""

from datetime import datetime
import flet as ft
from flet_views.theme import get_colors, build_responsive_table
from services.mess_service import (
    DAYS_ORDER,
    DEFAULT_MENU,
    get_weekly_mess_menu,
    get_mess_menu_by_day,
    update_mess_menu_day,
    reset_mess_menu_to_default,
    broadcast_mess_menu_notice,
    get_mess_dashboard_stats,
    get_mess_inventory,
    add_mess_inventory_item,
    update_mess_inventory_stock,
    delete_mess_inventory_item,
    get_mess_feedback_list,
    get_special_diets_list,
    add_special_diet,
    get_mess_staff_shifts,
    record_food_wastage,
    get_food_wastage_report,
    record_kitchen_stock_consumption,
    get_monthly_mess_expense_report,
)


class MessDashboardSubView(ft.Column):
    """Full-featured Mess & Dining Management Dashboard."""

    def __init__(self, page: ft.Page, user: dict, on_navigate=None, toggle_theme_fn=None, initial_tab: int = 0, show_tab_bar: bool = True):
        super().__init__()
        self.app_page = page
        self.user = user
        self.on_navigate = on_navigate
        self.toggle_theme_fn = toggle_theme_fn
        self.show_tab_bar = show_tab_bar
        self.expand = True
        self.spacing = 14

        self.active_tab = initial_tab  # 0: Today's Kitchen, 1: Weekly Menu, 2: Inventory, 3: Headcount & Diets, 4: Feedback, 5: Staff

        self.kpi_row = ft.Row(wrap=True, spacing=10)
        self.tab_bar = ft.Row(spacing=6, scroll=ft.ScrollMode.AUTO)
        self.tab_content_container = ft.Column(spacing=12, expand=True)

        self.controls = [
            self._build_header(),
            ft.Container(
                content=ft.Column(
                    controls=[
                        self.kpi_row,
                        self.tab_bar,
                        self.tab_content_container,
                    ],
                    scroll=ft.ScrollMode.AUTO,
                    expand=True,
                    spacing=12,
                ),
                expand=True,
                padding=12,
            ),
        ]
        self.load_data()

    def _build_header(self) -> ft.Control:
        colors = get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)
        is_owner = self.user.get("role") == "owner"
        is_admin = self.user.get("role") in ("admin", "owner")

        if not self.show_tab_bar:
            section_meta = {
                2: ("Grocery & Pantry Stock Tracker", "Mandi ingredients, stock counts, cost rates, supplier details, and low-stock alerts", ft.Icons.INVENTORY_ROUNDED, [
                    ft.FilledButton(
                        content=ft.Row([ft.Icon(ft.Icons.ADD_SHOPPING_CART_ROUNDED, size=13, color=ft.Colors.WHITE), ft.Text("Add Grocery Stock", size=11, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE)], spacing=4),
                        style=ft.ButtonStyle(bgcolor=ft.Colors.INDIGO_600, shape=ft.RoundedRectangleBorder(radius=8), padding=ft.Padding.symmetric(horizontal=10, vertical=6)),
                        on_click=lambda _: self._open_add_inventory_dialog(),
                    )
                ]),
                3: ("Meal Headcount & Special Diets", "Live hosteller dining attendance telemetry and student fasting/diet requests", ft.Icons.HOW_TO_REG_ROUNDED, [
                    ft.FilledButton(
                        content=ft.Row([ft.Icon(ft.Icons.ADD_ROUNDED, size=13, color=ft.Colors.WHITE), ft.Text("Add Special Diet", size=11, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE)], spacing=4),
                        style=ft.ButtonStyle(bgcolor=ft.Colors.INDIGO_600, shape=ft.RoundedRectangleBorder(radius=8), padding=ft.Padding.symmetric(horizontal=10, vertical=6)),
                        on_click=lambda _: self._open_add_special_diet_dialog(),
                    )
                ]),
                4: ("Student Dining Reviews & Quality Ratings", "Verified resident dining satisfaction, ratings, and dish feedback", ft.Icons.REVIEWS_ROUNDED, []),
                5: ("Kitchen Staff & Duty Shifts", "Supervise head chefs, cooks, helpers, and active shift rosters", ft.Icons.BADGE_ROUNDED, []),
            }
            title, subtitle, icon, extra_actions = section_meta.get(self.active_tab, ("Mess Operations", "", ft.Icons.RESTAURANT_ROUNDED, []))
            return ft.Row(
                controls=[
                    ft.Column(
                        controls=[
                            ft.Row(
                                controls=[
                                    ft.Icon(icon, size=20, color=ft.Colors.AMBER_600),
                                    ft.Text(title, size=16, weight=ft.FontWeight.BOLD),
                                ],
                                spacing=6,
                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                            ),
                            ft.Text(subtitle, size=10.5, color=colors["text_muted"]),
                        ],
                        spacing=2,
                        expand=True,
                    ),
                    ft.Row(
                        controls=[
                            *extra_actions,
                            ft.IconButton(
                                icon=ft.Icons.DARK_MODE_ROUNDED if self.app_page.theme_mode != ft.ThemeMode.DARK else ft.Icons.LIGHT_MODE_ROUNDED,
                                tooltip="Toggle Theme",
                                icon_size=16,
                                on_click=lambda _: self.toggle_theme_fn() if self.toggle_theme_fn else None,
                            ),
                            ft.IconButton(
                                icon=ft.Icons.REFRESH_ROUNDED,
                                tooltip="Refresh Data",
                                icon_size=16,
                                on_click=lambda _: self.load_data(),
                            ),
                        ],
                        spacing=6,
                    ),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            )

        role_badge = "Hostel Owner (Full Oversight)" if is_owner else ("Hostel Warden" if self.user.get("role") == "admin" else "Mess Manager & Head Chef")

        return ft.Row(
            controls=[
                ft.Column(
                    controls=[
                        ft.Row(
                            controls=[
                                ft.Icon(ft.Icons.RESTAURANT_ROUNDED, size=20, color=ft.Colors.AMBER_600),
                                ft.Text("Mess & Dining Command Desk", size=16, weight=ft.FontWeight.BOLD),
                                ft.Container(
                                    content=ft.Text(role_badge, size=8.5, weight=ft.FontWeight.BOLD, color=ft.Colors.AMBER_700),
                                    padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                                    border_radius=4,
                                    bgcolor=ft.Colors.with_opacity(0.12, ft.Colors.AMBER_600),
                                ),
                            ],
                            spacing=6,
                            vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        ),
                        ft.Text(
                            "Real-time kitchen operations, student headcount, 7-day meal schedules, grocery inventory & dining reviews",
                            size=10.5,
                            color=colors["text_muted"],
                        ),
                    ],
                    spacing=2,
                    expand=True,
                ),
                ft.Row(
                    controls=[
                        ft.FilledButton(
                            content=ft.Row(
                                controls=[
                                    ft.Icon(ft.Icons.CAMPAIGN_ROUNDED, size=13, color=ft.Colors.WHITE),
                                    ft.Text("Broadcast Menu Notice", size=11, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                                ],
                                spacing=4,
                            ),
                            style=ft.ButtonStyle(
                                bgcolor=ft.Colors.INDIGO_600,
                                shape=ft.RoundedRectangleBorder(radius=8),
                                padding=ft.Padding.symmetric(horizontal=10, vertical=6),
                            ),
                            on_click=lambda _: self._open_broadcast_dialog(),
                        ),
                        ft.OutlinedButton(
                            content=ft.Row(
                                controls=[
                                    ft.Icon(ft.Icons.ADD_SHOPPING_CART_ROUNDED, size=13),
                                    ft.Text("Add Grocery Stock", size=11, weight=ft.FontWeight.BOLD),
                                ],
                                spacing=4,
                            ),
                            style=ft.ButtonStyle(
                                shape=ft.RoundedRectangleBorder(radius=8),
                                padding=ft.Padding.symmetric(horizontal=10, vertical=6),
                            ),
                            on_click=lambda _: self._open_add_inventory_dialog(),
                        ),
                        ft.IconButton(
                            icon=ft.Icons.DARK_MODE_ROUNDED if self.app_page.theme_mode != ft.ThemeMode.DARK else ft.Icons.LIGHT_MODE_ROUNDED,
                            tooltip="Toggle Theme",
                            icon_size=16,
                            on_click=lambda _: self.toggle_theme_fn() if self.toggle_theme_fn else None,
                        ),
                        ft.IconButton(
                            icon=ft.Icons.REFRESH_ROUNDED,
                            tooltip="Refresh Mess Telemetry",
                            icon_size=16,
                            on_click=lambda _: self.load_data(),
                        ),
                    ],
                    spacing=6,
                ),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

    def load_data(self):
        colors = get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)
        try:
            self.stats = get_mess_dashboard_stats(actor=self.user)
            self.inventory = get_mess_inventory(actor=self.user)
            self.feedback = get_mess_feedback_list(actor=self.user)
            self.special_diets = get_special_diets_list(actor=self.user)
            self.weekly_menu = get_weekly_mess_menu(actor=self.user)
            self.staff_shifts = get_mess_staff_shifts(actor=self.user)
        except Exception as e:
            self.tab_content_container.controls = [ft.Text(f"Error loading mess dashboard: {e}", color=ft.Colors.RED_400)]
            self.app_page.update()
            return

        # Render KPI Row
        self.kpi_row.visible = self.show_tab_bar
        self.tab_bar.visible = self.show_tab_bar
        if self.show_tab_bar:
            self.kpi_row.controls = [
                self._build_kpi_card("Expected Diners", f"{self.stats['expected_diners']} Students", f"{self.stats['on_leave_count']} on approved leave", ft.Icons.PEOPLE_ALT_ROUNDED, ft.Colors.BLUE_600, colors),
                self._build_kpi_card("Current Meal", self.stats["active_meal"].split("(")[0].strip(), f"Today is {self.stats['today_day']}", ft.Icons.SOUP_KITCHEN_ROUNDED, ft.Colors.AMBER_600, colors),
                self._build_kpi_card("Pantry Stock", f"{self.stats['total_items_count']} Items Tracked", f"{self.stats['low_stock_count']} low stock alert(s)", ft.Icons.INVENTORY_2_ROUNDED, ft.Colors.GREEN_600 if self.stats['low_stock_count'] == 0 else ft.Colors.RED_500, colors),
                self._build_kpi_card("Mess Rating", f"{self.stats['avg_rating']} / 5.0 ⭐", f"{self.stats['total_reviews']} verified reviews", ft.Icons.STAR_ROUNDED, ft.Colors.ORANGE_500, colors),
                self._build_kpi_card("Special Diets", f"{self.stats['special_diets_count']} Active Request(s)", "Fasting / Vrat & Medical", ft.Icons.HEALING_ROUNDED, ft.Colors.TEAL_600, colors),
            ]
        else:
            self.kpi_row.controls = []

        self._render_tab_bar()
        self._render_active_tab()
        self.app_page.update()

    def _build_kpi_card(self, title: str, value: str, subtext: str, icon: str, color_val: str, colors: dict) -> ft.Control:
        return ft.Container(
            content=ft.Row(
                controls=[
                    ft.Container(
                        content=ft.Icon(icon, size=18, color=color_val),
                        padding=10,
                        border_radius=10,
                        bgcolor=ft.Colors.with_opacity(0.12, color_val),
                    ),
                    ft.Column(
                        controls=[
                            ft.Text(title, size=11.5, color=colors["text_muted"], weight=ft.FontWeight.W_500),
                            ft.Text(value, size=18, weight=ft.FontWeight.BOLD),
                            ft.Text(subtext, size=11, color=colors["text_muted"], no_wrap=True),
                        ],
                        spacing=1,
                        expand=True,
                    ),
                ],
                spacing=10,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            width=210,
            padding=ft.Padding.symmetric(horizontal=12, vertical=10),
            border_radius=10,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, colors["border"]),
        )

    def _render_tab_bar(self):
        if not self.show_tab_bar:
            self.tab_bar.visible = False
            self.tab_bar.controls = []
            return

        self.tab_bar.visible = True
        colors = get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)
        tab_names = [
            ("Today's Kitchen Desk", ft.Icons.LUNCH_DINING_ROUNDED),
            ("7-Day Menu Planner", ft.Icons.CALENDAR_MONTH_ROUNDED),
            ("Grocery & Pantry Stock", ft.Icons.INVENTORY_ROUNDED),
            ("Meal Headcount & Diets", ft.Icons.HOW_TO_REG_ROUNDED),
            ("Dining Reviews & Quality", ft.Icons.REVIEWS_ROUNDED),
            ("Kitchen Staff Shifts", ft.Icons.BADGE_ROUNDED),
            ("Wastage & Mess Expenses", ft.Icons.DELETE_SWEEP_ROUNDED),
        ]

        tabs = []
        for idx, (label, icon) in enumerate(tab_names):
            is_active = (self.active_tab == idx)
            tabs.append(
                ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Icon(icon, size=12, color=ft.Colors.WHITE if is_active else colors["text_muted"]),
                            ft.Text(
                                label,
                                size=10,
                                weight=ft.FontWeight.BOLD if is_active else ft.FontWeight.NORMAL,
                                color=ft.Colors.WHITE if is_active else colors["text"],
                            ),
                        ],
                        spacing=4,
                        tight=True,
                    ),
                    bgcolor=ft.Colors.INDIGO_600 if is_active else colors["surface"],
                    padding=ft.Padding.symmetric(horizontal=10, vertical=6),
                    border_radius=6,
                    border=ft.Border.all(1, ft.Colors.INDIGO_600 if is_active else colors["border"]),
                    ink=True,
                    on_click=lambda e, t_idx=idx: self._switch_tab(t_idx),
                )
            )

        self.tab_bar.controls = tabs

    def _switch_tab(self, tab_idx: int):
        self.active_tab = tab_idx
        self.load_data()

    def _render_active_tab(self):
        colors = get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)

        if self.active_tab == 0:
            self._render_today_kitchen_desk(colors)
        elif self.active_tab == 1:
            self._render_weekly_menu_planner(colors)
        elif self.active_tab == 2:
            self._render_inventory_manager(colors)
        elif self.active_tab == 3:
            self._render_headcount_and_diets(colors)
        elif self.active_tab == 4:
            self._render_feedback_and_reviews(colors)
        elif self.active_tab == 5:
            self._render_staff_shifts(colors)
        elif self.active_tab == 6:
            self._render_wastage_and_expenses(colors)

    # ── TAB 1: Today's Live Kitchen Desk ─────────────────────────────────────
    def _render_today_kitchen_desk(self, colors: dict):
        menu = self.stats.get("menu_today", {})
        today_name = self.stats.get("today_day", "Today")

        meals = [
            ("Breakfast", "07:30 AM - 09:30 AM", menu.get("breakfast", "—"), ft.Icons.FREE_BREAKFAST_ROUNDED, ft.Colors.ORANGE_500),
            ("Lunch", "12:30 PM - 02:30 PM", menu.get("lunch", "—"), ft.Icons.SOUP_KITCHEN_ROUNDED, ft.Colors.AMBER_600),
            ("Evening Snacks", "05:00 PM - 06:30 PM", menu.get("snacks", "—"), ft.Icons.LOCAL_CAFE_ROUNDED, ft.Colors.TEAL_600),
            ("Dinner", "08:00 PM - 09:45 PM", menu.get("dinner", "—"), ft.Icons.DINNER_DINING_ROUNDED, ft.Colors.INDIGO_600),
        ]

        meal_cards = []
        for m_name, m_time, m_dishes, m_icon, m_color in meals:
            is_current = m_name.lower() in self.stats.get("active_meal", "").lower()
            card = ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Row(
                            controls=[
                                ft.Row(
                                    controls=[
                                        ft.Container(
                                            content=ft.Icon(m_icon, size=15, color=m_color),
                                            padding=6,
                                            border_radius=6,
                                            bgcolor=ft.Colors.with_opacity(0.12, m_color),
                                        ),
                                        ft.Column(
                                            controls=[
                                                ft.Text(m_name, size=12, weight=ft.FontWeight.BOLD),
                                                ft.Text(m_time, size=8.5, color=colors["text_muted"]),
                                            ],
                                            spacing=0,
                                        ),
                                    ],
                                    spacing=6,
                                ),
                                ft.Container(
                                    content=ft.Text("Serving Now" if is_current else "Scheduled", size=7.5, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE if is_current else colors["text_muted"]),
                                    padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                                    border_radius=4,
                                    bgcolor=ft.Colors.GREEN_600 if is_current else colors["surface_alt"],
                                ),
                            ],
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        ),
                        ft.Divider(height=1, color=colors["border"]),
                        ft.Text(m_dishes, size=10, weight=ft.FontWeight.W_500),
                        ft.Container(expand=True),
                        ft.Row(
                            controls=[
                                ft.Text(f"Target: {self.stats['expected_diners']} Diners", size=8.5, color=colors["text_muted"]),
                                ft.TextButton(
                                    content=ft.Text("Edit Meal", size=8.5, color=ft.Colors.INDIGO_500, weight=ft.FontWeight.BOLD),
                                    style=ft.ButtonStyle(padding=0),
                                    on_click=lambda e, d=today_name: self._open_edit_day_dialog(d),
                                ),
                            ],
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        ),
                    ],
                    spacing=4,
                    expand=True,
                ),
                col={"xs": 12, "sm": 6, "md": 3},
                height=150,
                padding=10,
                border_radius=8,
                bgcolor=colors["surface"],
                border=ft.Border.all(1.5 if is_current else 1, ft.Colors.GREEN_600 if is_current else colors["border"]),
            )
            meal_cards.append(card)

        desk_banner = ft.Container(
            content=ft.Row(
                controls=[
                    ft.Icon(ft.Icons.VERIFIED_ROUNDED, size=18, color=ft.Colors.GREEN_600),
                    ft.Column(
                        controls=[
                            ft.Text(f"Kitchen Service Status for {today_name} — All Shift Chefs On Duty", size=11, weight=ft.FontWeight.BOLD),
                            ft.Text("Food safety certification verified. Clean filtered drinking water and fresh vegetable supply active.", size=9, color=colors["text_muted"]),
                        ],
                        spacing=1,
                    ),
                ],
                spacing=8,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            padding=ft.Padding.symmetric(horizontal=12, vertical=8),
            border_radius=8,
            bgcolor=colors["surface_alt"],
            border=ft.Border.all(1, colors["border"]),
        )

        self.tab_content_container.controls = [
            desk_banner,
            ft.ResponsiveRow(controls=meal_cards, spacing=10, run_spacing=10),
        ]

    # ── TAB 2: Weekly 7-Day Menu Planner ─────────────────────────────────────
    def _render_weekly_menu_planner(self, colors: dict):
        day_cards = []
        for day_dict in self.weekly_menu:
            d_name = day_dict["day_of_week"]
            is_today = d_name.lower() == self.stats.get("today_day", "").lower()

            card = ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Row(
                            controls=[
                                ft.Row(
                                    controls=[
                                        ft.Text(d_name, size=11.5, weight=ft.FontWeight.BOLD),
                                        ft.Container(
                                            content=ft.Text("TODAY", size=7, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                                            padding=ft.Padding.symmetric(horizontal=4, vertical=1),
                                            border_radius=3,
                                            bgcolor=ft.Colors.GREEN_600,
                                        ) if is_today else ft.Container(),
                                    ],
                                    spacing=4,
                                ),
                                ft.IconButton(
                                    icon=ft.Icons.EDIT_ROUNDED,
                                    icon_size=12,
                                    icon_color=ft.Colors.INDIGO_500,
                                    tooltip=f"Edit {d_name} Menu",
                                    padding=2,
                                    on_click=lambda e, d=d_name: self._open_edit_day_dialog(d),
                                ),
                            ],
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        ),
                        ft.Divider(height=1, color=colors["border"]),
                        ft.Text(f"🍳 Breakfast: {day_dict['breakfast']}", size=8.5, no_wrap=True, overflow=ft.TextOverflow.ELLIPSIS),
                        ft.Text(f"🍛 Lunch: {day_dict['lunch']}", size=8.5, no_wrap=True, overflow=ft.TextOverflow.ELLIPSIS),
                        ft.Text(f"☕ Snacks: {day_dict['snacks']}", size=8.5, no_wrap=True, overflow=ft.TextOverflow.ELLIPSIS),
                        ft.Text(f"🍲 Dinner: {day_dict['dinner']}", size=8.5, no_wrap=True, overflow=ft.TextOverflow.ELLIPSIS),
                    ],
                    spacing=2,
                ),
                col={"xs": 12, "sm": 6, "md": 4},
                padding=8,
                border_radius=8,
                bgcolor=colors["surface"],
                border=ft.Border.all(1.2 if is_today else 1, ft.Colors.GREEN_600 if is_today else colors["border"]),
            )
            day_cards.append(card)

        action_bar = ft.Row(
            controls=[
                ft.Text("7-Day Full Weekly Cycle", size=11, weight=ft.FontWeight.BOLD),
                ft.OutlinedButton(
                    content=ft.Row(
                        controls=[
                            ft.Icon(ft.Icons.RESTART_ALT_ROUNDED, size=12),
                            ft.Text("Reset to System Default Menu", size=9.5),
                        ],
                        spacing=4,
                    ),
                    style=ft.ButtonStyle(padding=ft.Padding.symmetric(horizontal=8, vertical=4)),
                    on_click=lambda _: self._confirm_reset_menu(),
                ),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        )

        self.tab_content_container.controls = [
            action_bar,
            ft.ResponsiveRow(controls=day_cards, spacing=8, run_spacing=8),
        ]

    # ── TAB 3: Grocery & Pantry Stock Manager ────────────────────────────────
    def _render_inventory_manager(self, colors: dict):
        table_rows = []
        for item in self.inventory:
            is_low = item["status"] in ("Low Stock", "Critical Low")
            status_color = ft.Colors.RED_500 if item["status"] == "Critical Low" else (ft.Colors.AMBER_600 if is_low else ft.Colors.GREEN_600)

            status_chip = ft.Container(
                content=ft.Text(item["status"], size=8, weight=ft.FontWeight.BOLD, color=status_color),
                padding=ft.Padding.symmetric(horizontal=5, vertical=1.5),
                border_radius=4,
                bgcolor=ft.Colors.with_opacity(0.12, status_color),
            )

            actions = ft.Row(
                controls=[
                    ft.TextButton(
                        content=ft.Text("Consume", size=8.5, color=ft.Colors.TEAL_600, weight=ft.FontWeight.BOLD),
                        style=ft.ButtonStyle(padding=0),
                        on_click=lambda e, i_id=item["id"], i_name=item["item_name"], unit=item["unit"]: self._open_consume_dialog(i_id, i_name, unit),
                    ),
                    ft.TextButton(
                        content=ft.Text("Update", size=8.5, color=ft.Colors.INDIGO_500, weight=ft.FontWeight.BOLD),
                        style=ft.ButtonStyle(padding=0),
                        on_click=lambda e, i_id=item["id"], i_name=item["item_name"], s=item["current_stock"]: self._open_update_stock_dialog(i_id, i_name, s),
                    ),
                    ft.IconButton(
                        icon=ft.Icons.DELETE_OUTLINE_ROUNDED,
                        icon_size=12,
                        icon_color=ft.Colors.RED_400,
                        padding=0,
                        on_click=lambda e, i_id=item["id"], i_name=item["item_name"]: self._confirm_delete_inventory(i_id, i_name),
                    ),
                ],
                spacing=2,
            )

            row_cells = [
                ft.Text(item["item_name"], size=9.5, weight=ft.FontWeight.BOLD, no_wrap=True, overflow=ft.TextOverflow.ELLIPSIS),
                ft.Text(item["category"], size=9, no_wrap=True),
                ft.Text(f"{item['current_stock']} {item['unit']}", size=9.5, weight=ft.FontWeight.BOLD, no_wrap=True),
                ft.Text(f"{item['min_threshold']} {item['unit']}", size=9, color=colors["text_muted"], no_wrap=True),
                status_chip,
                ft.Text(f"₹{item['cost_per_unit']:.1f}/{item['unit']}", size=9, no_wrap=True),
                ft.Text(item["supplier_name"], size=9, color=colors["text_muted"], no_wrap=True, overflow=ft.TextOverflow.ELLIPSIS),
                actions,
            ]
            table_rows.append(row_cells)

        columns = [
            {"title": "ITEM NAME", "weight": 22},
            {"title": "CATEGORY", "weight": 14},
            {"title": "CURRENT STOCK", "weight": 14},
            {"title": "MIN THRESHOLD", "weight": 12},
            {"title": "STATUS", "weight": 12},
            {"title": "UNIT RATE", "weight": 10},
            {"title": "SUPPLIER", "weight": 14},
            {"title": "ACTIONS", "weight": 12},
        ]

        table = build_responsive_table(
            columns=columns,
            rows=table_rows,
            colors=colors,
            empty_message="No grocery inventory items recorded yet.",
        )

        inventory_container = ft.Container(
            content=table,
            padding=10,
            border_radius=8,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, colors["border"]),
        )

        self.tab_content_container.controls = [
            ft.Row(
                controls=[
                    ft.Text(f"Pantry & Kitchen Ration Inventory ({len(self.inventory)} Items)", size=11, weight=ft.FontWeight.BOLD),
                    ft.FilledButton(
                        content=ft.Row([ft.Icon(ft.Icons.ADD_ROUNDED, size=11), ft.Text("Add New Item", size=9.5)], spacing=3),
                        style=ft.ButtonStyle(padding=ft.Padding.symmetric(horizontal=8, vertical=4)),
                        on_click=lambda _: self._open_add_inventory_dialog(),
                    ),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            ),
            inventory_container,
        ]

    # ── TAB 4: Meal Headcount & Special Diets ────────────────────────────────
    def _render_headcount_and_diets(self, colors: dict):
        diet_rows = []
        for diet in self.special_diets:
            row_cells = [
                ft.Text(diet["student_id"], size=9.5, weight=ft.FontWeight.BOLD, no_wrap=True),
                ft.Text(diet["student_name"], size=9.5, weight=ft.FontWeight.W_500, no_wrap=True),
                ft.Text(f"Room {diet['room_number']}", size=9, no_wrap=True),
                ft.Container(
                    content=ft.Text(diet["diet_type"], size=8, weight=ft.FontWeight.BOLD, color=ft.Colors.TEAL_700),
                    padding=ft.Padding.symmetric(horizontal=5, vertical=1.5),
                    border_radius=4,
                    bgcolor=ft.Colors.with_opacity(0.12, ft.Colors.TEAL_600),
                ),
                ft.Text(diet["reason"], size=8.5, color=colors["text_muted"], no_wrap=True, overflow=ft.TextOverflow.ELLIPSIS),
                ft.Text(f"{diet['start_date']} to {diet['end_date']}", size=8.5, no_wrap=True),
            ]
            diet_rows.append(row_cells)

        columns = [
            {"title": "STUDENT ID", "weight": 14},
            {"title": "STUDENT NAME", "weight": 22},
            {"title": "ROOM", "weight": 12},
            {"title": "SPECIAL DIET TYPE", "weight": 18},
            {"title": "REASON / INSTRUCTIONS", "weight": 22},
            {"title": "VALID DATES", "weight": 16},
        ]

        table = build_responsive_table(
            columns=columns,
            rows=diet_rows,
            colors=colors,
            empty_message="No active special diet or fasting meal requests currently.",
        )

        diets_container = ft.Container(
            content=table,
            padding=10,
            border_radius=8,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, colors["border"]),
        )

        headcount_summary = ft.Container(
            content=ft.Row(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Icon(ft.Icons.RESTAURANT_ROUNDED, size=15, color=ft.Colors.INDIGO_600),
                            ft.Text(f"Total Enrolled Hostellers: {self.stats['total_students']}", size=11, weight=ft.FontWeight.BOLD),
                        ],
                        spacing=6,
                    ),
                    ft.Text(f"Absent on Approved Leave: {self.stats['on_leave_count']} Students", size=10, color=ft.Colors.AMBER_700, weight=ft.FontWeight.BOLD),
                    ft.Text(f"Net Diners Today: {self.stats['expected_diners']} Plates Planned", size=11, color=ft.Colors.GREEN_700, weight=ft.FontWeight.BOLD),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            ),
            padding=ft.Padding.symmetric(horizontal=12, vertical=8),
            border_radius=8,
            bgcolor=colors["surface_alt"],
            border=ft.Border.all(1, colors["border"]),
        )

        self.tab_content_container.controls = [
            headcount_summary,
            ft.Row(
                controls=[
                    ft.Text(f"Special Diet & Fasting Requests ({len(self.special_diets)})", size=11, weight=ft.FontWeight.BOLD),
                    ft.FilledButton(
                        content=ft.Row([ft.Icon(ft.Icons.ADD_ROUNDED, size=11), ft.Text("Add Special Diet", size=9.5)], spacing=3),
                        style=ft.ButtonStyle(padding=ft.Padding.symmetric(horizontal=8, vertical=4)),
                        on_click=lambda _: self._open_add_special_diet_dialog(),
                    ),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            ),
            diets_container,
        ]

    # ── TAB 5: Dining Reviews & Student Feedback ─────────────────────────────
    def _render_feedback_and_reviews(self, colors: dict):
        cards = []
        for fb in self.feedback:
            stars = "⭐" * int(fb["rating"])
            card = ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Row(
                            controls=[
                                ft.Row(
                                    controls=[
                                        ft.Text(stars, size=11),
                                        ft.Text(f"{fb['rating']:.1f}", size=10, weight=ft.FontWeight.BOLD),
                                        ft.Container(
                                            content=ft.Text(fb["meal_type"], size=8, weight=ft.FontWeight.BOLD, color=ft.Colors.INDIGO_600),
                                            padding=ft.Padding.symmetric(horizontal=4, vertical=1),
                                            border_radius=3,
                                            bgcolor=ft.Colors.with_opacity(0.10, ft.Colors.INDIGO_600),
                                        ),
                                    ],
                                    spacing=4,
                                ),
                                ft.Text(str(fb["meal_date"] or "Recent"), size=8.5, color=colors["text_muted"]),
                            ],
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        ),
                        ft.Divider(height=1, color=colors["border"]),
                        ft.Text(f"\"{fb['comment']}\"", size=9.5, italic=True),
                        ft.Container(expand=True),
                        ft.Row(
                            controls=[
                                ft.Text(f"Student: {fb['student_name']} ({fb['student_id']})", size=8.5, color=colors["text_muted"], weight=ft.FontWeight.W_500),
                                ft.Text(f"Action: {fb['action_taken']}", size=8, color=ft.Colors.GREEN_700),
                            ],
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        ),
                    ],
                    spacing=3,
                    expand=True,
                ),
                col={"xs": 12, "sm": 6},
                height=110,
                padding=8,
                border_radius=8,
                bgcolor=colors["surface"],
                border=ft.Border.all(1, colors["border"]),
            )
            cards.append(card)

        self.tab_content_container.controls = [
            ft.Row(
                controls=[
                    ft.Text(f"Student Dining Reviews ({len(self.feedback)} Reviews • Overall {self.stats['avg_rating']}/5.0 ⭐)", size=11, weight=ft.FontWeight.BOLD),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            ),
            ft.ResponsiveRow(controls=cards, spacing=8, run_spacing=8),
        ]

    # ── TAB 6: Kitchen Staff & Duty Shifts ───────────────────────────────────
    def _render_staff_shifts(self, colors: dict):
        cards = []
        for staff in self.staff_shifts:
            card = ft.Container(
                content=ft.Row(
                    controls=[
                        ft.Container(
                            content=ft.Icon(ft.Icons.PERSON_ROUNDED, size=16, color=ft.Colors.INDIGO_600),
                            padding=8,
                            border_radius=8,
                            bgcolor=ft.Colors.with_opacity(0.12, ft.Colors.INDIGO_600),
                        ),
                        ft.Column(
                            controls=[
                                ft.Text(staff["staff_name"], size=12, weight=ft.FontWeight.BOLD),
                                ft.Text(staff["role_title"], size=9.5, color=ft.Colors.INDIGO_600, weight=ft.FontWeight.W_500),
                                ft.Row(
                                    controls=[
                                        ft.Icon(ft.Icons.ACCESS_TIME_ROUNDED, size=11, color=colors["text_muted"]),
                                        ft.Text(staff["duty_shift"], size=8.5, color=colors["text_muted"]),
                                        ft.Container(width=4),
                                        ft.Icon(ft.Icons.PHONE_ROUNDED, size=11, color=colors["text_muted"]),
                                        ft.Text(staff["phone"], size=8.5, color=colors["text_muted"]),
                                    ],
                                    spacing=3,
                                ),
                            ],
                            spacing=1,
                            expand=True,
                        ),
                        ft.Container(
                            content=ft.Text(staff["status"], size=8, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_700),
                            padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                            border_radius=4,
                            bgcolor=ft.Colors.with_opacity(0.12, ft.Colors.GREEN_600),
                        ),
                    ],
                    spacing=8,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                col={"xs": 12, "sm": 6},
                padding=10,
                border_radius=8,
                bgcolor=colors["surface"],
                border=ft.Border.all(1, colors["border"]),
            )
            cards.append(card)

        self.tab_content_container.controls = [
            ft.Text(f"Hostel Kitchen Staff & Assigned Shifts ({len(self.staff_shifts)} Personnel)", size=11, weight=ft.FontWeight.BOLD),
            ft.ResponsiveRow(controls=cards, spacing=8, run_spacing=8),
        ]

    # ── Dialogs & Operational Handlers ───────────────────────────────────────
    def _open_edit_day_dialog(self, day_name: str):
        colors = get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)
        day_menu = get_mess_menu_by_day(day_name, actor=self.user)

        breakfast_in = ft.TextField(label="Breakfast", value=day_menu.get("breakfast", ""), border_radius=6, text_size=11, dense=True)
        lunch_in = ft.TextField(label="Lunch", value=day_menu.get("lunch", ""), border_radius=6, text_size=11, dense=True)
        snacks_in = ft.TextField(label="Evening Snacks", value=day_menu.get("snacks", ""), border_radius=6, text_size=11, dense=True)
        dinner_in = ft.TextField(label="Dinner", value=day_menu.get("dinner", ""), border_radius=6, text_size=11, dense=True)

        def save_menu(_):
            ok, msg = update_mess_menu_day(
                day_of_week=day_name,
                breakfast=breakfast_in.value,
                lunch=lunch_in.value,
                snacks=snacks_in.value,
                dinner=dinner_in.value,
                actor=self.user,
            )
            if ok:
                self._close_dialog(dlg)
                self.load_data()
                self._show_toast(msg)
            else:
                self._show_toast(f"Error: {msg}", is_err=True)

        dlg = ft.AlertDialog(
            title=ft.Row([ft.Icon(ft.Icons.EDIT_CALENDAR_ROUNDED, color=ft.Colors.INDIGO_600, size=18), ft.Text(f"Edit Menu — {day_name}", size=15, weight=ft.FontWeight.BOLD)], spacing=6),
            content=ft.Container(
                content=ft.Column([breakfast_in, lunch_in, snacks_in, dinner_in], spacing=10, scroll=ft.ScrollMode.AUTO),
                width=420,
                height=230,
            ),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dialog(dlg)),
                ft.FilledButton("Save Schedule", bgcolor=ft.Colors.INDIGO_600, color=ft.Colors.WHITE, on_click=save_menu),
            ],
        )
        self._open_dialog(dlg)

    def _open_add_inventory_dialog(self):
        name_in = ft.TextField(label="Item Name (e.g. Basmati Rice)", border_radius=6, text_size=11, dense=True)
        category_dd = ft.Dropdown(
            label="Category",
            options=[
                ft.dropdown.Option("Grains & Cereals"),
                ft.dropdown.Option("Pulses & Lentils"),
                ft.dropdown.Option("Dairy & Eggs"),
                ft.dropdown.Option("Oils & Ghee"),
                ft.dropdown.Option("Vegetables"),
                ft.dropdown.Option("Spices & Condiments"),
                ft.dropdown.Option("Kitchen Fuel"),
            ],
            value="Grains & Cereals",
            border_radius=6,
            text_size=11,
            dense=True,
        )
        stock_in = ft.TextField(label="Current Stock (Number)", value="50.0", border_radius=6, text_size=11, dense=True)
        unit_in = ft.TextField(label="Unit (kg, Ltr, Pack, Cylinders)", value="kg", border_radius=6, text_size=11, dense=True)
        threshold_in = ft.TextField(label="Min Threshold (Alert Level)", value="15.0", border_radius=6, text_size=11, dense=True)
        rate_in = ft.TextField(label="Cost Per Unit (₹)", value="60.0", border_radius=6, text_size=11, dense=True)
        supplier_in = ft.TextField(label="Supplier / Vendor", value="Kisan Mandi Traders", border_radius=6, text_size=11, dense=True)

        def save_item(_):
            try:
                s_val = float(stock_in.value or 0)
                t_val = float(threshold_in.value or 0)
                r_val = float(rate_in.value or 0)
            except ValueError:
                self._show_toast("Stock, threshold and rate must be valid numbers.", is_err=True)
                return

            ok, msg = add_mess_inventory_item(
                item_name=name_in.value,
                category=category_dd.value,
                current_stock=s_val,
                unit=unit_in.value,
                min_threshold=t_val,
                cost_per_unit=r_val,
                supplier_name=supplier_in.value,
                actor=self.user,
            )
            if ok:
                self._close_dialog(dlg)
                self.load_data()
                self._show_toast(msg)
            else:
                self._show_toast(f"Error: {msg}", is_err=True)

        form_column = ft.Column(
            controls=[
                ft.Row([ft.Container(content=name_in, expand=1), ft.Container(content=category_dd, expand=1)], spacing=8),
                ft.Row([ft.Container(content=stock_in, expand=1), ft.Container(content=unit_in, expand=1)], spacing=8),
                ft.Row([ft.Container(content=threshold_in, expand=1), ft.Container(content=rate_in, expand=1)], spacing=8),
                ft.Container(content=supplier_in),
            ],
            spacing=10,
            scroll=ft.ScrollMode.AUTO,
        )

        dlg = ft.AlertDialog(
            title=ft.Row([ft.Icon(ft.Icons.ADD_SHOPPING_CART_ROUNDED, color=ft.Colors.INDIGO_600, size=18), ft.Text("Add Pantry Grocery Item", size=15, weight=ft.FontWeight.BOLD)], spacing=6),
            content=ft.Container(
                content=form_column,
                width=480,
                height=250,
            ),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dialog(dlg)),
                ft.FilledButton("Save Item", bgcolor=ft.Colors.INDIGO_600, color=ft.Colors.WHITE, on_click=save_item),
            ],
        )
        self._open_dialog(dlg)

    def _open_update_stock_dialog(self, item_id: int, item_name: str, cur_stock: float):
        stock_in = ft.TextField(label="New Stock Amount", value=str(cur_stock), border_radius=6, text_size=11, dense=True)

        def do_update(_):
            try:
                val = float(stock_in.value or 0)
            except ValueError:
                self._show_toast("Please enter a valid numeric stock count.", is_err=True)
                return

            ok, msg = update_mess_inventory_stock(item_id, val, actor=self.user)
            if ok:
                self._close_dialog(dlg)
                self.load_data()
                self._show_toast(f"Stock for '{item_name}' updated to {val}.")
            else:
                self._show_toast(f"Error: {msg}", is_err=True)

        dlg = ft.AlertDialog(
            title=ft.Text(f"Restock: {item_name}", size=15, weight=ft.FontWeight.BOLD),
            content=ft.Container(content=ft.Column([stock_in], tight=True), width=320),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dialog(dlg)),
                ft.FilledButton("Update", bgcolor=ft.Colors.INDIGO_600, color=ft.Colors.WHITE, on_click=do_update),
            ],
        )
        self._open_dialog(dlg)

    def _confirm_delete_inventory(self, item_id: int, item_name: str):
        def do_delete(_):
            self._close_dialog(dlg)
            ok, msg = delete_mess_inventory_item(item_id, actor=self.user)
            if ok:
                self.load_data()
                self._show_toast(f"Removed '{item_name}' from inventory.")
            else:
                self._show_toast(f"Error: {msg}", is_err=True)

        dlg = ft.AlertDialog(
            title=ft.Text(f"Delete {item_name}?", size=15, weight=ft.FontWeight.BOLD),
            content=ft.Text(f"Are you sure you want to remove '{item_name}' from the pantry inventory?"),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dialog(dlg)),
                ft.FilledButton("Delete", bgcolor=ft.Colors.RED_600, color=ft.Colors.WHITE, on_click=do_delete),
            ],
        )
        self._open_dialog(dlg)

    def _open_broadcast_dialog(self):
        day_dd = ft.Dropdown(
            label="Select Day of Week",
            options=[ft.dropdown.Option(d) for d in DAYS_ORDER],
            value=self.stats.get("today_day", "Monday"),
            border_radius=6,
        )

        def do_broadcast(_):
            ok, msg = broadcast_mess_menu_notice(day_dd.value, actor=self.user)
            if ok:
                self._close_dialog(dlg)
                self._show_toast(msg)
            else:
                self._show_toast(f"Error: {msg}", is_err=True)

        dlg = ft.AlertDialog(
            title=ft.Row([ft.Icon(ft.Icons.CAMPAIGN_ROUNDED, color=ft.Colors.INDIGO_600, size=18), ft.Text("Broadcast Menu Announcement", size=15, weight=ft.FontWeight.BOLD)], spacing=6),
            content=ft.Container(
                content=ft.Column([day_dd, ft.Text("This will send instant push notifications and dashboard announcements to all enrolled hostel students.", size=10, color=ft.Colors.GREY_600)], spacing=8, tight=True),
                width=340,
            ),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dialog(dlg)),
                ft.FilledButton("Send Notice", bgcolor=ft.Colors.INDIGO_600, color=ft.Colors.WHITE, on_click=do_broadcast),
            ],
        )
        self._open_dialog(dlg)

    def _open_add_special_diet_dialog(self):
        sid_in = ft.TextField(label="Student ID (e.g. STU005)", value="STU005", border_radius=6, text_size=11, dense=True)
        sname_in = ft.TextField(label="Student Name", value="HARSHIT SINGH DOBAL", border_radius=6, text_size=11, dense=True)
        room_in = ft.TextField(label="Room Number", value="106", border_radius=6, text_size=11, dense=True)
        type_dd = ft.Dropdown(
            label="Diet Type",
            options=[
                ft.dropdown.Option("Vrat / Fasting Thali"),
                ft.dropdown.Option("Jain Meal (No Onion/Garlic)"),
                ft.dropdown.Option("Mild Spice / Recovery Diet"),
                ft.dropdown.Option("Egg Preference Meal"),
            ],
            value="Vrat / Fasting Thali",
            border_radius=6,
            text_size=11,
            dense=True,
        )
        reason_in = ft.TextField(label="Reason / Special Kitchen Notes", value="Fasting ritual - Sabudana and fresh fruits", border_radius=6, text_size=11, dense=True)
        now_str = datetime.now().strftime("%Y-%m-%d")

        def save_diet(_):
            ok, msg = add_special_diet(
                student_id=sid_in.value,
                student_name=sname_in.value,
                room_number=room_in.value,
                diet_type=type_dd.value,
                reason=reason_in.value,
                start_date=now_str,
                end_date=now_str,
                actor=self.user,
            )
            if ok:
                self._close_dialog(dlg)
                self.load_data()
                self._show_toast(msg)
            else:
                self._show_toast(f"Error: {msg}", is_err=True)

        form_diet = ft.Column(
            controls=[
                ft.Row([ft.Container(content=sid_in, expand=1), ft.Container(content=sname_in, expand=2)], spacing=8),
                ft.Row([ft.Container(content=room_in, expand=1), ft.Container(content=type_dd, expand=2)], spacing=8),
                ft.Container(content=reason_in),
            ],
            spacing=10,
            scroll=ft.ScrollMode.AUTO,
        )

        dlg = ft.AlertDialog(
            title=ft.Row([ft.Icon(ft.Icons.HEALING_ROUNDED, color=ft.Colors.INDIGO_600, size=18), ft.Text("Record Special Meal Request", size=15, weight=ft.FontWeight.BOLD)], spacing=6),
            content=ft.Container(
                content=form_diet,
                width=460,
                height=220,
            ),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dialog(dlg)),
                ft.FilledButton("Save Request", bgcolor=ft.Colors.INDIGO_600, color=ft.Colors.WHITE, on_click=save_diet),
            ],
        )
        self._open_dialog(dlg)

    def _confirm_reset_menu(self):
        def do_reset(_):
            self._close_dialog(dlg)
            ok, msg = reset_mess_menu_to_default(actor=self.user)
            if ok:
                self.load_data()
                self._show_toast(msg)
            else:
                self._show_toast(f"Error: {msg}", is_err=True)

        dlg = ft.AlertDialog(
            title=ft.Text("Reset Weekly Menu?", size=15, weight=ft.FontWeight.BOLD),
            content=ft.Text("This will restore all 7 days of meals back to standard nutritious defaults. Any custom changes will be overwritten."),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dialog(dlg)),
                ft.FilledButton("Reset Menu", bgcolor=ft.Colors.RED_600, color=ft.Colors.WHITE, on_click=do_reset),
            ],
        )
        self._open_dialog(dlg)

    def _open_dialog(self, dlg: ft.AlertDialog):
        if hasattr(self.app_page, "show_dialog"):
            self.app_page.show_dialog(dlg)
        else:
            self.app_page.overlay.append(dlg)
            dlg.open = True
            self.app_page.update()

    def _close_dialog(self, dlg: ft.AlertDialog):
        dlg.open = False
        if hasattr(self.app_page, "close_dialog"):
            try:
                self.app_page.close_dialog()
            except Exception:
                pass
        if dlg in self.app_page.overlay:
            try:
                self.app_page.overlay.remove(dlg)
            except Exception:
                pass
        self.app_page.update()

    def _show_toast(self, message: str, is_err: bool = False):
        try:
            sb = ft.SnackBar(
                content=ft.Text(message, color=ft.Colors.WHITE, size=11),
                bgcolor=ft.Colors.RED_600 if is_err else ft.Colors.GREEN_600,
                behavior=ft.SnackBarBehavior.FLOATING,
                shape=ft.RoundedRectangleBorder(radius=8),
                duration=ft.Duration(seconds=4),
                show_close_icon=True,
            )
            if hasattr(self.app_page, "show_dialog"):
                self.app_page.show_dialog(sb)
            elif hasattr(self.app_page, "snack_bar"):
                self.app_page.snack_bar = sb
                sb.open = True
                self.app_page.update()
        except Exception:
            pass

    def _render_wastage_and_expenses(self, colors: dict):
        wastage = get_food_wastage_report(actor=self.user)
        expense = get_monthly_mess_expense_report(actor=self.user)

        summary_strip = ft.Row([
            self._build_kpi_card("Monthly Groceries", f"₹{expense.get('grocery_purchases_cost', 0):,.0f}", f"Month {expense.get('month', '')}", ft.Icons.SHOPPING_BAG_ROUNDED, ft.Colors.INDIGO_500, colors),
            self._build_kpi_card("Cost Per Diner", f"₹{expense.get('cost_per_student_monthly', 0):,.0f}", f"{expense.get('active_diners', 0)} Active Diners", ft.Icons.PERSON_ROUNDED, ft.Colors.TEAL_600, colors),
            self._build_kpi_card("Logged Food Waste", f"{wastage.get('total_waste_kg', 0):.1f} kg", f"Avg {wastage.get('average_waste_per_meal_kg', 0):.1f} kg/entry", ft.Icons.SCALE_ROUNDED, ft.Colors.AMBER_600, colors),
            self._build_kpi_card("Wastage Loss", f"₹{wastage.get('total_waste_cost', 0):,.0f}", "Estimated Loss", ft.Icons.TRENDING_DOWN_ROUNDED, ft.Colors.RED_500, colors),
        ], spacing=8, wrap=True)

        rows = []
        for r in wastage.get("records", []):
            rows.append([
                ft.Text(str(r.get("date", "")), size=9.5, weight=ft.FontWeight.BOLD),
                ft.Text(str(r.get("meal", "")), size=9.5),
                ft.Text(f"{float(r.get('quantity_kg', 0)):.1f} kg", size=9.5, weight=ft.FontWeight.BOLD, color=ft.Colors.AMBER_700),
                ft.Text(f"₹{float(r.get('cost', 0)):,.0f}", size=9.5, color=ft.Colors.RED_600),
                ft.Text(str(r.get("notes", "")), size=9.5, color=colors["text_muted"]),
            ])

        table = build_responsive_table(
            columns=[
                {"title": "DATE", "weight": 15},
                {"title": "MEAL", "weight": 15},
                {"title": "WASTE KG", "weight": 15},
                {"title": "LOSS COST", "weight": 15},
                {"title": "NOTES", "weight": 40},
            ],
            rows=rows,
            colors=colors,
            empty_message="No food wastage events logged yet.",
        )

        self.tab_content_container.controls = [
            summary_strip,
            ft.Row([
                ft.Text("Food Wastage & Kitchen Cost Tracker", size=11, weight=ft.FontWeight.BOLD),
                ft.FilledButton(
                    content=ft.Row([ft.Icon(ft.Icons.ADD_ROUNDED, size=12), ft.Text("Record Food Wastage", size=9.5)], spacing=3),
                    style=ft.ButtonStyle(bgcolor=ft.Colors.RED_700, color=ft.Colors.WHITE, padding=ft.Padding.symmetric(horizontal=10, vertical=5)),
                    on_click=lambda _: self._open_wastage_dialog(),
                ),
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            ft.Container(content=table, padding=10, border_radius=8, bgcolor=colors["surface"], border=ft.Border.all(1, colors["border"])),
        ]

    def _open_consume_dialog(self, item_id: int, item_name: str, unit: str):
        qty_f = ft.TextField(label=f"Quantity Consumed ({unit})", value="1", keyboard_type=ft.KeyboardType.NUMBER, dense=True)
        notes_f = ft.TextField(label="Kitchen Usage Note", value="Daily Meal Prep", dense=True)

        def _submit(_):
            try:
                q = float(qty_f.value or 0)
            except ValueError:
                q = 0.0
            ok, msg = record_kitchen_stock_consumption(item_id, q, (notes_f.value or "").strip(), actor=self.user)
            self._close_dialog(dlg)
            self._show_toast(msg, is_err=not ok)
            if ok:
                self.load_data()

        dlg = ft.AlertDialog(
            title=ft.Text(f"Consume Pantry Stock: {item_name}", weight=ft.FontWeight.BOLD, size=14),
            content=ft.Container(ft.Column([qty_f, notes_f], spacing=8, tight=True), width=360),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dialog(dlg)),
                ft.FilledButton("Deduct Stock", on_click=_submit, bgcolor=ft.Colors.TEAL_700, color=ft.Colors.WHITE),
            ],
        )
        self._open_dialog(dlg)

    def _open_wastage_dialog(self):
        today_str = datetime.now().strftime("%Y-%m-%d")
        date_f = ft.TextField(label="Date (YYYY-MM-DD)", value=today_str, dense=True)
        meal_dd = ft.Dropdown(label="Meal", value="Lunch", options=[ft.dropdown.Option("Breakfast"), ft.dropdown.Option("Lunch"), ft.dropdown.Option("Snacks"), ft.dropdown.Option("Dinner")], dense=True)
        kg_f = ft.TextField(label="Quantity Wasted (kg)", value="2.5", keyboard_type=ft.KeyboardType.NUMBER, dense=True)
        cost_f = ft.TextField(label="Estimated Monetary Loss (₹)", value="350", keyboard_type=ft.KeyboardType.NUMBER, dense=True)
        notes_f = ft.TextField(label="Cause / Notes", dense=True)

        def _submit(_):
            try:
                kg = float(kg_f.value or 0)
                cost = float(cost_f.value or 0)
            except ValueError:
                self._show_toast("Invalid numeric weight/cost.", is_err=True)
                return
            ok, msg = record_food_wastage((date_f.value or today_str).strip(), meal_dd.value or "Lunch", kg, cost, (notes_f.value or "").strip(), actor=self.user)
            self._close_dialog(dlg)
            self._show_toast(msg, is_err=not ok)
            if ok:
                self.load_data()

        dlg = ft.AlertDialog(
            title=ft.Text("Log Kitchen Food Wastage", weight=ft.FontWeight.BOLD, size=14),
            content=ft.Container(ft.Column([date_f, meal_dd, kg_f, cost_f, notes_f], spacing=8, tight=True), width=380),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dialog(dlg)),
                ft.FilledButton("Save Entry", on_click=_submit, bgcolor=ft.Colors.RED_700, color=ft.Colors.WHITE),
            ],
        )
        self._open_dialog(dlg)
