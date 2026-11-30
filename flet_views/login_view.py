"""Modern SaaS Login View built with Flet for unified portal access."""

import flet as ft
from services.auth_service import login_user
from flet_views.theme import build_theme, get_colors
from utils.demo_accounts import load_dev_quick_login_groups


class LoginView(ft.Container):
    def __init__(self, page: ft.Page, on_login_success):
        super().__init__()
        self.app_page = page
        self.on_login_success = on_login_success
        self.expand = True
        self.alignment = ft.Alignment.CENTER

        self.remember_me = True
        self.quick_login_cards = []
        self.quick_login_panel = None

        # Unified Username Input
        self.username_input = ft.TextField(
            label="Username",
            hint_text="Username",
            prefix_icon=ft.Icons.PERSON_OUTLINE_ROUNDED,
            border_radius=12,
            filled=True,
            autofocus=True,
            text_size=14,
            on_submit=self._handle_submit,
        )

        # Password Input
        self.password_input = ft.TextField(
            label="Password",
            hint_text="••••••••",
            password=True,
            can_reveal_password=True,
            prefix_icon=ft.Icons.LOCK_ROUNDED,
            border_radius=12,
            filled=True,
            text_size=14,
            on_submit=self._handle_submit,
        )

        # Error banner text & container
        self.error_text = ft.Text(
            value="",
            color=ft.Colors.RED_600,
            size=12,
            weight=ft.FontWeight.W_500,
            expand=True,
        )

        self.error_banner = ft.Container(
            content=ft.Row(
                controls=[
                    ft.Icon(ft.Icons.ERROR_OUTLINE_ROUNDED, color=ft.Colors.RED_500, size=18),
                    self.error_text,
                    ft.IconButton(
                        icon=ft.Icons.CLOSE_ROUNDED,
                        icon_size=16,
                        icon_color=ft.Colors.RED_500,
                        tooltip="Dismiss",
                        on_click=lambda _: self._clear_error(),
                    ),
                ],
                spacing=8,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            padding=ft.Padding.symmetric(horizontal=12, vertical=8),
            border_radius=10,
            visible=False,
        )

        # Loading indicator
        self.loading_indicator = ft.ProgressRing(
            width=18,
            height=18,
            stroke_width=2.5,
            color=ft.Colors.WHITE,
            visible=False,
        )

        # Login button contents
        self.login_btn_icon = ft.Icon(
            ft.Icons.LOGIN_ROUNDED,
            size=18,
            color=ft.Colors.WHITE,
        )
        self.login_btn_text = ft.Text(
            "Sign In to Dashboard",
            weight=ft.FontWeight.BOLD,
            color=ft.Colors.WHITE,
            size=13,
        )

        self.login_btn = ft.FilledButton(
            content=ft.Row(
                controls=[
                    self.login_btn_icon,
                    self.loading_indicator,
                    self.login_btn_text,
                ],
                alignment=ft.MainAxisAlignment.CENTER,
                spacing=8,
            ),
            style=ft.ButtonStyle(
                shape=ft.RoundedRectangleBorder(radius=12),
                bgcolor=ft.Colors.INDIGO_600,
                padding=ft.Padding.symmetric(vertical=14),
            ),
            height=46,
            on_click=self._do_login,
        )

        # Initial UI render
        self._build_ui()

    def _build_ui(self):
        is_dark = self.app_page.theme_mode == ft.ThemeMode.DARK
        colors = get_colors(is_dark)

        # Update input theme colors
        self.username_input.bgcolor = colors["surface_alt"]
        self.password_input.bgcolor = colors["surface_alt"]

        self.error_banner.bgcolor = colors["danger_soft"]
        self.error_banner.border = ft.Border.all(1, colors["danger"])
        self.error_text.color = colors["danger"]

        left_hero = self._build_left_hero(colors)
        right_form = self._build_right_form(colors, is_dark)
        demo_groups = load_dev_quick_login_groups()
        self.quick_login_cards = []

        if demo_groups:
            left_hero.width = 300
            left_hero.padding = 20
            right_form.width = 380
            right_form.padding = ft.Padding.symmetric(horizontal=24, vertical=20)
            self.quick_login_panel = self._build_quick_login_panel(demo_groups, colors, is_dark)
            card_controls = [
                self.quick_login_panel,
                ft.VerticalDivider(width=1, thickness=1, color=ft.Colors.with_opacity(0.25, colors["border"])),
                left_hero,
                right_form,
            ]
            card_width = 1112
            card_height = 545
        else:
            self.quick_login_panel = None
            card_controls = [left_hero, right_form]
            card_width = 880
            card_height = 530

        # Bounded Split Card centered in LoginView
        card = ft.Container(
            content=ft.Row(
                controls=card_controls,
                spacing=0,
                vertical_alignment=ft.CrossAxisAlignment.STRETCH,
            ),
            width=card_width,
            height=card_height,
            border_radius=20,
            clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, ft.Colors.with_opacity(0.25, colors["border"])),
            shadow=ft.BoxShadow(
                blur_radius=32,
                spread_radius=2,
                color=ft.Colors.with_opacity(0.40, ft.Colors.BLACK),
                offset=ft.Offset(0, 16),
            ),
        )

        import os
        is_web = getattr(self.app_page, "web", False)
        bg_src = "/login_bg.jpg" if is_web else os.path.abspath("assets/login_bg.jpg").replace("\\", "/")
        if is_web or os.path.exists("assets/login_bg.jpg"):
            self.image = ft.DecorationImage(
                src=bg_src,
                fit=ft.BoxFit.COVER,
            )

        self.content = ft.Container(
            content=ft.Column(
                controls=[card],
                alignment=ft.MainAxisAlignment.CENTER,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                scroll=ft.ScrollMode.ADAPTIVE,
            ),
            alignment=ft.Alignment.CENTER,
            expand=True,
            bgcolor=ft.Colors.with_opacity(0.20, ft.Colors.BLACK),
            padding=12,
        )

    def _build_left_hero(self, colors: dict) -> ft.Container:
        def _make_feature_row(icon, title: str, subtitle: str, icon_color: str):
            return ft.Container(
                content=ft.Row(
                    controls=[
                        ft.Container(
                            content=ft.Icon(icon, size=18, color=icon_color),
                            width=36,
                            height=36,
                            border_radius=10,
                            bgcolor=ft.Colors.with_opacity(0.15, icon_color),
                            alignment=ft.Alignment.CENTER,
                        ),
                        ft.Column(
                            controls=[
                                ft.Text(title, size=12, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                                ft.Text(subtitle, size=11, color="#94A3B8"),
                            ],
                            spacing=1,
                            expand=True,
                        ),
                    ],
                    spacing=12,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                padding=ft.Padding.symmetric(horizontal=12, vertical=8),
                border_radius=12,
                bgcolor=ft.Colors.with_opacity(0.06, ft.Colors.WHITE),
                border=ft.Border.all(1, ft.Colors.with_opacity(0.08, ft.Colors.WHITE)),
            )

        # Top Brand Row
        brand_row = ft.Row(
            controls=[
                ft.Container(
                    content=ft.Icon(ft.Icons.HOLIDAY_VILLAGE_ROUNDED, size=20, color=ft.Colors.WHITE),
                    width=38,
                    height=38,
                    border_radius=10,
                    bgcolor=ft.Colors.INDIGO_600,
                    alignment=ft.Alignment.CENTER,
                ),
                ft.Column(
                    controls=[
                        ft.Text("HOSTEL HUB", size=14, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                        ft.Text("Enterprise Suite", size=10, color="#94A3B8"),
                    ],
                    spacing=0,
                ),
                ft.Container(expand=True),
                # Live status indicator
                ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Container(width=7, height=7, border_radius=4, bgcolor="#10B981"),
                            ft.Text("Active v2.4", size=10, weight=ft.FontWeight.BOLD, color="#34D399"),
                        ],
                        spacing=5,
                        alignment=ft.MainAxisAlignment.CENTER,
                    ),
                    padding=ft.Padding.symmetric(horizontal=8, vertical=4),
                    border_radius=12,
                    bgcolor=ft.Colors.with_opacity(0.15, "#064E3B"),
                    border=ft.Border.all(1, ft.Colors.with_opacity(0.35, "#10B981")),
                ),
            ],
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

        hero_text = ft.Column(
            controls=[
                ft.Text(
                    "Smart Campus Living,\nSimplified.",
                    size=22,
                    weight=ft.FontWeight.BOLD,
                    color=ft.Colors.WHITE,
                ),
                ft.Text(
                    "A centralized digital platform for student room allocations, automated fee clearances, and real-time grievance tracking.",
                    size=12,
                    color="#94A3B8",
                ),
            ],
            spacing=8,
        )

        features = ft.Column(
            controls=[
                _make_feature_row(
                    ft.Icons.MEETING_ROOM_ROUNDED,
                    "Smart Room Allocations",
                    "Live occupancy tracking & room inventory",
                    "#818CF8",
                ),
                _make_feature_row(
                    ft.Icons.PAYMENTS_ROUNDED,
                    "Automated Dues & Receipts",
                    "Track balances, dues alerts & digital receipts",
                    "#10B981",
                ),
                _make_feature_row(
                    ft.Icons.SUPPORT_AGENT_ROUNDED,
                    "24/7 Grievance Desk",
                    "Direct complaint ticketing with live updates",
                    "#F59E0B",
                ),
            ],
            spacing=10,
        )

        footer = ft.Row(
            controls=[
                ft.Icon(ft.Icons.LOCK_OUTLINE_ROUNDED, size=13, color="#64748B"),
                ft.Text("256-Bit Encrypted • Role-Based Access Control", size=10, color="#64748B"),
            ],
            spacing=6,
            alignment=ft.MainAxisAlignment.CENTER,
        )

        return ft.Container(
            content=ft.Column(
                controls=[
                    brand_row,
                    ft.Container(height=4),
                    hero_text,
                    features,
                    ft.Container(height=4),
                    footer,
                ],
                spacing=16,
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            ),
            width=380,
            padding=28,
            gradient=ft.LinearGradient(
                begin=ft.Alignment.TOP_LEFT,
                end=ft.Alignment.BOTTOM_RIGHT,
                colors=["#0A0F1D", "#1E1B4B", "#0F172A"],
            ),
        )

    def _build_right_form(self, colors: dict, is_dark: bool) -> ft.Container:
        # Theme toggle button
        theme_btn = ft.IconButton(
            icon=ft.Icons.DARK_MODE_OUTLINED if not is_dark else ft.Icons.LIGHT_MODE_ROUNDED,
            icon_size=18,
            icon_color=colors["text_muted"],
            tooltip="Switch Dark / Light theme",
            on_click=self._toggle_theme,
        )

        # Top Bar
        top_bar = ft.Row(
            controls=[
                ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Icon(ft.Icons.SECURITY_ROUNDED, size=13, color=colors["accent"]),
                            ft.Text("SECURE GATEWAY", size=10, weight=ft.FontWeight.BOLD, color=colors["accent"]),
                        ],
                        spacing=4,
                    ),
                    padding=ft.Padding.symmetric(horizontal=8, vertical=3),
                    border_radius=8,
                    bgcolor=colors["accent_soft"],
                ),
                ft.Container(expand=True),
                theme_btn,
            ],
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

        # Welcome heading
        heading = ft.Column(
            controls=[
                ft.Text("Welcome Back", size=24, weight=ft.FontWeight.BOLD, color=colors["text"]),
                ft.Text(
                    "Sign in to your account to access your workspace",
                    size=12,
                    color=colors["text_muted"],
                ),
            ],
            spacing=3,
        )

        # Options Row (Need Help)
        options_row = ft.Row(
            controls=[
                ft.Container(expand=True),
                ft.TextButton(
                    "Need Help?",
                    on_click=self._show_help_dialog,
                    style=ft.ButtonStyle(color=colors["accent"]),
                ),
            ],
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

        # Security footer caption
        security_note = ft.Text(
            "Authorized personnel only. All access attempts are monitored.",
            size=10,
            color=colors["text_muted"],
            text_align=ft.TextAlign.CENTER,
        )

        return ft.Container(
            content=ft.Column(
                controls=[
                    top_bar,
                    ft.Container(height=4),
                    heading,
                    ft.Container(height=6),
                    self.username_input,
                    self.password_input,
                    self.error_banner,
                    options_row,
                    ft.Container(height=6),
                    self.login_btn,
                    ft.Container(height=6),
                    security_note,
                ],
                spacing=10,
                horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                alignment=ft.MainAxisAlignment.CENTER,
            ),
            width=500,
            padding=ft.Padding.symmetric(horizontal=38, vertical=28),
            bgcolor=colors["surface"],
        )

    def _toggle_theme(self, _):
        is_dark = self.app_page.theme_mode == ft.ThemeMode.DARK
        new_dark = not is_dark
        self.app_page.theme_mode = ft.ThemeMode.DARK if new_dark else ft.ThemeMode.LIGHT
        self.app_page.theme = build_theme(is_dark=new_dark)
        self.app_page.bgcolor = "#0B1120"
        self._build_ui()
        self.app_page.update()

    def _show_help_dialog(self, _):
        is_dark = self.app_page.theme_mode == ft.ThemeMode.DARK
        colors = get_colors(is_dark)

        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Row(
                controls=[
                    ft.Icon(ft.Icons.HELP_OUTLINE_ROUNDED, color=colors["accent"], size=22),
                    ft.Text("Portal Access Guidelines", weight=ft.FontWeight.BOLD, size=16),
                ],
                spacing=10,
            ),
            content=ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Text(
                            "Sign-in Information & Support",
                            weight=ft.FontWeight.BOLD,
                            size=13,
                            color=colors["text"],
                        ),
                        ft.Text(
                            "Please enter the unique username and password assigned to your portal account.",
                            size=12,
                            color=colors["text_muted"],
                        ),
                        ft.Container(
                            content=ft.Column(
                                controls=[
                                    ft.Text("12 Supported ERP Roles:", size=11, weight=ft.FontWeight.BOLD, color=colors["accent"]),
                                    ft.Text("• Management: Owner / Director, Admin / Warden", size=10.5, color=colors["text"]),
                                    ft.Text("• Residents & Guardians: Student, Parent / Guardian", size=10.5, color=colors["text"]),
                                    ft.Text("• Finance & Desk: Accountant, Receptionist", size=10.5, color=colors["text"]),
                                    ft.Text("• Operations: Security Guard, Mess Manager", size=10.5, color=colors["text"]),
                                    ft.Text("• Departments: Maintenance, Housekeeping, HR, Inventory", size=10.5, color=colors["text"]),
                                    ft.Text(
                                        "Tip: In local development mode, use the Quick Login panel beside the sign-in form."
                                        if self.quick_login_panel is not None
                                        else "Contact the Hostel Administration Office for credential setup.",
                                        size=10,
                                        color=colors["text_muted"],
                                        italic=True,
                                    ),
                                ],
                                spacing=3,
                            ),
                            padding=8,
                            border_radius=8,
                            bgcolor=colors["surface_alt"],
                        ),
                        ft.Divider(height=16, color=colors["border"]),
                        ft.Text(
                            "Forgot Password or Locked Out?",
                            weight=ft.FontWeight.BOLD,
                            size=13,
                            color=colors["text"],
                        ),
                        ft.Text(
                            "For security, password resets must be requested directly through the hostel administration office or warden.",
                            size=12,
                            color=colors["text_muted"],
                        ),
                    ],
                    spacing=10,
                    tight=True,
                ),
                width=420,
            ),
            actions=[
                ft.FilledButton(
                    "Understood",
                    style=ft.ButtonStyle(bgcolor=ft.Colors.INDIGO_600),
                    on_click=lambda _: self._close_dialog(dlg),
                ),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        self.app_page.show_dialog(dlg)

    def _close_dialog(self, dlg):
        dlg.open = False
        self.app_page.update()

    def _handle_submit(self, _):
        self._do_login(None)

    def _clear_error(self):
        self.error_text.value = ""
        self.error_banner.visible = False
        self.app_page.update()

    def _set_error(self, message: str):
        self.error_text.value = message
        self.error_banner.visible = True
        self.app_page.update()

    def _do_login(self, _):
        username = (self.username_input.value or "").strip()
        password = self.password_input.value or ""

        if not username:
            self._set_error("Please enter your username.")
            return
        if not password:
            self._set_error("Please enter your password.")
            return

        self.error_banner.visible = False
        self.login_btn.disabled = True
        self.loading_indicator.visible = True
        self.login_btn_icon.visible = False
        self.app_page.update()

        success, result = login_user(username, password)

        if not success:
            self._set_error(str(result) if result else "Invalid credentials.")
            self.login_btn.disabled = False
            self.loading_indicator.visible = False
            self.login_btn_icon.visible = True
            self.app_page.update()
            return

        # Login succeeded
        self.login_btn.disabled = False
        self.loading_indicator.visible = False
        self.login_btn_icon.visible = True
        self.on_login_success(result)

    def _build_quick_login_panel(self, demo_groups: list[dict], colors: dict, is_dark: bool) -> ft.Container:
        icon_map = {
            "workspace_premium": ft.Icons.WORKSPACE_PREMIUM_ROUNDED,
            "admin_panel_settings": ft.Icons.ADMIN_PANEL_SETTINGS_ROUNDED,
            "school": ft.Icons.SCHOOL_ROUNDED,
            "family_restroom": ft.Icons.FAMILY_RESTROOM_ROUNDED,
            "account_balance_wallet": ft.Icons.ACCOUNT_BALANCE_WALLET_ROUNDED,
            "shield": ft.Icons.SHIELD_ROUNDED,
            "restaurant": ft.Icons.RESTAURANT_ROUNDED,
            "support_agent": ft.Icons.SUPPORT_AGENT_ROUNDED,
            "handyman": ft.Icons.HANDYMAN_ROUNDED,
            "cleaning_services": ft.Icons.CLEANING_SERVICES_ROUNDED,
            "people_alt": ft.Icons.PEOPLE_ALT_ROUNDED,
            "inventory_2": ft.Icons.INVENTORY_2_ROUNDED,
        }

        group_blocks = {}
        for grp in demo_groups:
            g_name = grp.get("group_name", "Accounts")
            accounts = grp.get("accounts", [])
            card_controls = []
            # Inside 430px panel (394px usable): 2 cols -> 192px, 3 cols -> 126px
            if g_name in ("Management", "Departments"):
                tile_w = 192
            else:
                tile_w = 126

            for acc in accounts:
                d_name = acc.get("dashboard_name", "Dashboard")
                uname = acc.get("username", "")
                pwd = acc.get("password", "")
                role = acc.get("role", "")
                accent = acc.get("accent") or ft.Colors.INDIGO_600
                ic = icon_map.get(acc.get("icon", ""), ft.Icons.PERSON_ROUNDED)

                quick_btn = ft.FilledButton(
                    content=ft.Text("Login", size=10.5, weight=ft.FontWeight.BOLD),
                    style=ft.ButtonStyle(
                        bgcolor=accent,
                        color=ft.Colors.WHITE,
                        shape=ft.RoundedRectangleBorder(radius=6),
                        padding=ft.Padding.symmetric(horizontal=8, vertical=2),
                    ),
                    height=26,
                    width=tile_w - 16,
                    on_click=lambda _, u=uname, p=pwd: self._quick_login(u, p),
                )

                card = ft.Container(
                    content=ft.Column(
                        controls=[
                            ft.Row(
                                controls=[
                                    ft.Container(
                                        content=ft.Icon(ic, size=14, color=accent),
                                        width=24,
                                        height=24,
                                        border_radius=6,
                                        bgcolor=ft.Colors.with_opacity(0.14, accent),
                                        alignment=ft.Alignment.CENTER,
                                    ),
                                    ft.Text(
                                        d_name,
                                        size=10.5,
                                        weight=ft.FontWeight.BOLD,
                                        color=colors["text"],
                                        expand=True,
                                        no_wrap=True,
                                        overflow=ft.TextOverflow.ELLIPSIS,
                                    ),
                                ],
                                spacing=6,
                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                            ),
                            quick_btn,
                        ],
                        spacing=7,
                        tight=True,
                    ),
                    width=tile_w,
                    padding=ft.Padding.symmetric(horizontal=8, vertical=8),
                    border_radius=10,
                    bgcolor=colors["surface"],
                    border=ft.Border.all(1, colors["border"]),
                    tooltip=f"{d_name} — Click Login",
                )
                card_controls.append(card)
                self.quick_login_cards.append({
                    "role": role,
                    "dashboard_name": d_name,
                    "username": uname,
                    "password": pwd,
                    "quick_login_fn": lambda u=uname, p=pwd: self._quick_login(u, p),
                    "copy_user_fn": lambda u=uname, d=d_name: self._copy_credential(f"{d} username", u),
                    "copy_pwd_fn": lambda p=pwd, d=d_name: self._copy_credential(f"{d} password", p),
                })

            group_blocks[g_name] = ft.Column(
                controls=[
                    ft.Text(g_name.upper(), size=9, weight=ft.FontWeight.BOLD, color=colors["accent"]),
                    ft.Row(controls=card_controls, spacing=8, run_spacing=8, wrap=True),
                ],
                spacing=4,
                tight=True,
            )

        group_sections = []
        if "Students and Parents" in group_blocks and "Finance" in group_blocks:
            for g_name in group_blocks:
                if g_name == "Students and Parents":
                    group_sections.append(
                        ft.Row(
                            controls=[group_blocks["Students and Parents"], group_blocks["Finance"]],
                            spacing=8,
                            vertical_alignment=ft.CrossAxisAlignment.START,
                        )
                    )
                elif g_name != "Finance":
                    group_sections.append(group_blocks[g_name])
        else:
            group_sections = list(group_blocks.values())

        panel_header = ft.Row(
            controls=[
                ft.Text("QUICK LOGIN – SELECT DASHBOARD", size=12, weight=ft.FontWeight.BOLD, color=colors["text"], expand=True),
                ft.Container(
                    content=ft.Text("DEV DEMO", size=8.5, weight=ft.FontWeight.BOLD, color=ft.Colors.AMBER_700),
                    padding=ft.Padding.symmetric(horizontal=7, vertical=2),
                    border_radius=5,
                    bgcolor=ft.Colors.with_opacity(0.15, ft.Colors.AMBER_600),
                    border=ft.Border.all(1, ft.Colors.AMBER_600),
                ),
            ],
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

        return ft.Container(
            content=ft.Column(
                controls=[
                    panel_header,
                    ft.Divider(height=1, color=colors["border"]),
                    ft.Column(
                        controls=group_sections,
                        spacing=10,
                        scroll=ft.ScrollMode.AUTO,
                        expand=True,
                    ),
                ],
                spacing=8,
                expand=True,
            ),
            width=430,
            padding=ft.Padding.symmetric(horizontal=18, vertical=16),
            bgcolor=colors["surface_alt"],
        )

    def _quick_login(self, username: str, password: str):
        self.username_input.value = username
        self.password_input.value = password
        self.error_banner.visible = False
        self.app_page.update()
        self._do_login(None)

    def _copy_credential(self, label: str, value: str):
        copied = False
        try:
            if hasattr(self.app_page, "run_task"):
                self.app_page.run_task(ft.Clipboard().set, value)
                copied = True
        except Exception:
            copied = False
        if not copied:
            try:
                import tkinter as tk
                root = tk.Tk()
                root.withdraw()
                root.clipboard_clear()
                root.clipboard_append(value)
                root.update()
                root.destroy()
                copied = True
            except Exception:
                copied = False

        msg = f"Copied {label} to clipboard." if copied else f"{label}: {value}"
        try:
            sb = ft.SnackBar(
                content=ft.Text(msg, color=ft.Colors.WHITE),
                bgcolor=ft.Colors.TEAL_700 if copied else ft.Colors.INDIGO_600,
                behavior=ft.SnackBarBehavior.FLOATING,
            )
            if hasattr(self.app_page, "show_dialog"):
                self.app_page.show_dialog(sb)
            else:
                self.app_page.snack_bar = sb
                sb.open = True
                self.app_page.update()
        except Exception:
            pass
