"""
Modern Executive Owner Dashboard View built with Flet.
Provides Hostel Owners (Main Admins) with complete oversight of finances,
operating expenses, net profit, warden staff management, and system audit logs.
Features responsive layout (no overlaps), rich hover effects, and interactive working controls.
"""

import flet as ft
from datetime import datetime
from services.owner_service import (
    get_owner_financial_metrics,
    get_recent_executive_transactions,
    get_hostel_expenses,
    add_hostel_expense,
    delete_hostel_expense,
    get_wardens_staff_list,
    create_warden_account,
    update_warden_account,
    toggle_warden_status,
    delete_warden_account,
    reset_warden_password,
    get_warden_activity_logs,
    get_guards_staff_list,
    create_guard_account,
    update_guard_account,
    toggle_guard_status,
    reset_guard_password,
    delete_guard_account,
    get_system_audit_logs,
    broadcast_owner_notice,
    get_facility_maintenance_tasks,
    add_facility_maintenance_task,
    update_facility_maintenance_status,
    delete_facility_maintenance_task,
    get_owner_pending_approvals,
    process_owner_approval,
    get_owner_department_scorecards,
    get_owner_critical_alerts,
    get_owner_recent_activity,
    get_all_system_users,
    create_staff_account,
    toggle_user_active_status,
    admin_reset_user_password,
    execute_global_erp_search,
    get_active_emergency_alerts,
    get_financial_forecasting,
    get_monthly_profit_and_loss,
    get_smart_unusual_expense_alerts,
    get_department_performance_ranking,
)
from services.fee_service import (
    get_budget_vs_actual_analysis,
    get_fee_refund_requests,
    get_bank_reconciliation_history,
    reconcile_bank_and_cash,
)
from services.erp_integration_service import (
    trigger_emergency_broadcast,
)
from services.room_service import get_all_rooms, get_room_occupants, allocate_room, deallocate_room, get_allocations
from flet_views.theme import get_colors, build_responsive_table


class OwnerDashboardSubView(ft.Column):
    def __init__(self, page: ft.Page, user: dict, on_navigate=None, toggle_theme_fn=None, mode: str = "dashboard", initial_tab: int = 0):
        super().__init__()
        self.app_page = page
        self.user = user
        self.on_navigate = on_navigate
        self.toggle_theme_fn = toggle_theme_fn
        if mode == "dashboard" and initial_tab > 0:
            tab_mode_map = {1: "financial", 2: "maintenance", 3: "audit", 4: "approvals", 5: "scorecards"}
            self.mode = tab_mode_map.get(initial_tab, "dashboard")
        else:
            self.mode = mode.lower().strip()
        self.expand = True
        self.spacing = 8 if self.mode == "financial" else 16
        self.scroll = None if self.mode == "financial" else ft.ScrollMode.AUTO

        self.metrics = {}
        self.selected_tab_idx = initial_tab
        self.tab_buttons = []
        self.tab_content_area = ft.Container()
        self.content_container = ft.Column(spacing=16)

        # Interactive state for Staff tab (0: Wardens, 1: Guards)
        self.staff_subtab = 0

        # Interactive state for Financials tab
        self.expense_search_query = ""
        self.selected_expense_category = "All"

        # Interactive state for Maintenance tab
        self.selected_maintenance_filter = "All"

        # Interactive state for Audit tab
        self.selected_audit_module = "All"

        # Interactive state for Dashboard P&L Category Explorer
        self.selected_pnl_category = None

        # Interactive state for Dashboard Facility Maintenance Console
        self.selected_maint_filter_dashboard = "All"

        # Interactive state for Dashboard Room & Bed Matrix
        self.selected_matrix_filter = "All"

        # Interactive state for Approvals Centre filter
        self.selected_approval_filter = "All"

        self.controls = [self.content_container]
        self.load_data()

    def load_data(self):
        try:
            self.metrics = get_owner_financial_metrics(actor=self.user)
            self._render_view()
        except Exception as e:
            self.content_container.controls = [
                ft.Container(
                    content=ft.Column(
                        controls=[
                            ft.Icon(ft.Icons.ERROR_OUTLINE_ROUNDED, size=48, color=ft.Colors.RED_400),
                            ft.Text("Could not load owner executive dashboard.", size=16, weight=ft.FontWeight.BOLD),
                            ft.Text(str(e), size=12, color=ft.Colors.RED_300),
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=8,
                    ),
                    padding=40,
                    alignment=ft.Alignment.CENTER,
                )
            ]
            self.app_page.update()

    def _render_view(self):
        is_dark = self.app_page.theme_mode == ft.ThemeMode.DARK
        colors = get_colors(is_dark)

        if self.mode == "staff":
            header = self._build_section_header(
                "Staff & Warden Management",
                "Supervise hostel wardens, assign duty shifts, monitor resolution response, and control access permissions.",
                colors,
                is_dark,
            )
            staff_tab = self._build_wardens_tab(colors)
            self.content_container.controls = [header, staff_tab, ft.Container(height=32)]

        elif self.mode == "financial":
            self.scroll = None
            self.content_container.spacing = 8
            self.content_container.expand = True
            header = self._build_section_header(
                "Hostel Financial & Operational Expense Management",
                "Monitor fee collections, operating expenditures, cost distribution, and ledger history.",
                colors,
                is_dark,
                compact=True,
            )
            financial_tab = self._build_financials_tab(colors)
            self.content_container.controls = [header, financial_tab]

        elif self.mode == "maintenance":
            header = self._build_section_header(
                "Hostel Facility & Maintenance",
                "Track physical asset infrastructure, quality SLAs, preventive maintenance, and work orders.",
                colors,
                is_dark,
            )
            facility_tab = self._build_facility_tab(colors)
            self.content_container.controls = [header, facility_tab, ft.Container(height=32)]

        elif self.mode == "audit":
            header = self._build_section_header(
                "Tamper-Evident System Audit & Activity Logs",
                "Immutable audit trail recording administrative logins, financial records, staff updates, and student actions.",
                colors,
                is_dark,
            )
            audit_tab = self._build_audit_tab(colors)
            self.content_container.controls = [header, audit_tab, ft.Container(height=32)]

        elif self.mode == "approvals":
            header = self._build_section_header(
                "Executive Approvals Centre",
                "Review and authorize purchase orders, staff leave requests, facility maintenance work orders, and student gate passes.",
                colors,
                is_dark,
            )
            approvals_tab = self._build_approvals_centre_tab(colors)
            self.content_container.controls = [header, approvals_tab, ft.Container(height=32)]

        elif self.mode == "scorecards":
            header = self._build_section_header(
                "Cross-Department Performance Scorecards",
                "Real-time operational KPIs, maintenance SLA, hygiene inspection scores, mess ratings, and security watch.",
                colors,
                is_dark,
            )
            scorecards_tab = self._build_department_scorecards_tab(colors)
            self.content_container.controls = [header, scorecards_tab, ft.Container(height=32)]

        elif self.mode in ("departments", "department_hub"):
            header = self._build_section_header(
                "Hostel Department Command Hub",
                "Central oversight and instantaneous access to all 12 operational departments and specialized desks.",
                colors,
                is_dark,
            )
            dept_tab = self._build_department_hub_tab(colors, is_dark)
            self.content_container.controls = [header, dept_tab, ft.Container(height=32)]

        elif self.mode in ("users", "user_management"):
            header = self._build_section_header(
                "Enterprise User & Access Management",
                "Manage all system accounts across all 12 roles. Toggle account status, reset passwords, and onboard staff.",
                colors,
                is_dark,
            )
            users_tab = self._build_user_management_tab(colors, is_dark)
            self.content_container.controls = [header, users_tab, ft.Container(height=32)]

        elif self.mode in ("emergency", "emergency_command"):
            header = self._build_section_header(
                "Hostel Emergency & Incident Command Centre",
                "Rapid crisis escalation, real-time emergency broadcasts to residents and staff, and emergency directory.",
                colors,
                is_dark,
            )
            emergency_tab = self._build_emergency_command_tab(colors, is_dark)
            self.content_container.controls = [header, emergency_tab, ft.Container(height=32)]

        elif self.mode in ("search", "global_search"):
            header = self._build_section_header(
                "Universal ERP Search & Intelligence",
                "Real-time global search across students, staff, rooms, complaints, inventory, and visitor records.",
                colors,
                is_dark,
            )
            search_tab = self._build_global_search_tab(colors, is_dark)
            self.content_container.controls = [header, search_tab, ft.Container(height=32)]

        else:
            # Executive Dashboard Overview
            header_banner = self._build_header_banner(colors, is_dark)
            kpi_cards = self._build_kpi_cards(colors, is_dark)
            split_overview = self._build_dashboard_executive_split(colors, is_dark)
            nav_hub = self._build_executive_nav_hub(colors, is_dark)

            items = [
                header_banner,
                kpi_cards,
                split_overview,
                nav_hub,
                ft.Container(height=32),
            ]
            self.content_container.controls = items

        self.app_page.update()

    # ── Section Header Helper ─────────────────────────────────────────────────
    def _build_section_header(self, title: str, subtitle: str, colors: dict, is_dark: bool, action_btn: ft.Control = None, compact: bool = False) -> ft.Control:
        title_size = 16 if compact else 22
        sub_size = 10.5 if compact else 12
        v_pad = 6 if compact else 12
        h_pad = 14 if compact else 18
        icon_size = 16 if compact else 18
        radius = 10 if compact else 12
        header_row = ft.Row(
            controls=[
                ft.Column(
                    controls=[
                        ft.Text(title, size=title_size, weight=ft.FontWeight.BOLD, color=colors["text"]),
                        ft.Text(subtitle, size=sub_size, color=colors["text_muted"]),
                    ],
                    spacing=2 if compact else 3,
                    expand=True,
                ),
                ft.Row(
                    controls=[
                        action_btn if action_btn else ft.Container(),
                        ft.IconButton(
                            icon=ft.Icons.DARK_MODE_ROUNDED if not is_dark else ft.Icons.LIGHT_MODE_ROUNDED,
                            tooltip="Toggle Dark/Light Mode",
                            icon_size=icon_size,
                            on_click=lambda _: self.toggle_theme_fn() if self.toggle_theme_fn else None,
                        ),
                        ft.IconButton(
                            icon=ft.Icons.REFRESH_ROUNDED,
                            tooltip="Refresh Telemetry",
                            icon_size=icon_size,
                            on_click=lambda _: self.load_data(),
                        ),
                    ],
                    spacing=4 if compact else 6,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )
        return ft.Container(
            content=header_row,
            padding=ft.Padding.symmetric(horizontal=h_pad, vertical=v_pad),
            border_radius=radius,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, colors["border"]),
        )

    # ── Hover Effect Helper ───────────────────────────────────────────────────
    def _apply_card_hover(self, container: ft.Container, is_dark: bool, hover_scale=1.025, accent_glow=None):
        """Attaches smooth hover scale, elevation shadow, border glow, and background transition to any container."""
        colors = get_colors(is_dark)
        base_border_color = colors["border"]
        base_bg = container.bgcolor or colors["surface"]
        glow_color = accent_glow if accent_glow else (ft.Colors.INDIGO_400 if is_dark else ft.Colors.INDIGO_500)
        hover_bg = ft.Colors.with_opacity(0.06 if not is_dark else 0.14, glow_color)

        container.animate = ft.Animation(200, ft.AnimationCurve.EASE_OUT)
        container.animate_scale = ft.Animation(200, ft.AnimationCurve.EASE_OUT)
        container.scale = 1.0

        def _hover_handler(e):
            try:
                is_hovered = (e.data == "true")
                container.scale = hover_scale if is_hovered else 1.0
                if is_hovered:
                    container.border = ft.Border.all(2.0, glow_color)
                    container.bgcolor = hover_bg
                    container.shadow = ft.BoxShadow(
                        blur_radius=18,
                        spread_radius=2,
                        color=ft.Colors.with_opacity(0.18 if not is_dark else 0.45, ft.Colors.BLACK),
                        offset=ft.Offset(0, 6),
                    )
                else:
                    container.border = ft.Border.all(1, base_border_color)
                    container.bgcolor = base_bg
                    container.shadow = None
                container.update()
            except Exception:
                pass

        container.on_hover = _hover_handler
        return container

    # ── Header Banner (Overlapping Fixed with ResponsiveRow) ────────────────────
    def _build_header_banner(self, colors: dict, is_dark: bool) -> ft.Control:
        raw_name = self.user.get("full_name") or "Rajesh Sharma"
        # Clean clean display name (e.g. "Rajesh Sharma" instead of "Rajesh Sharma (Hostel Owner)")
        clean_name = raw_name.replace("(Hostel Owner)", "").strip()
        hour = datetime.now().hour
        greeting = "Good morning" if hour < 12 else "Good afternoon" if hour < 17 else "Good evening"
        initials = "".join([part[0] for part in clean_name.split()[:2]]).upper() or "RS"

        # Avatar with Crown badge
        avatar = ft.Stack(
            controls=[
                ft.Container(
                    content=ft.Text(initials, size=18, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                    width=50,
                    height=50,
                    border_radius=25,
                    bgcolor=ft.Colors.AMBER_700,
                    alignment=ft.Alignment.CENTER,
                ),
                ft.Container(
                    content=ft.Text("👑", size=11),
                    width=20,
                    height=20,
                    border_radius=10,
                    bgcolor=ft.Colors.INDIGO_900,
                    alignment=ft.Alignment.CENTER,
                    left=30,
                    top=30,
                ),
            ],
            width=50,
            height=50,
        )

        # Title + Owner Badge + Subtitle
        badge = ft.Container(
            content=ft.Row(
                controls=[
                    ft.Icon(ft.Icons.VERIFIED_ROUNDED, size=12, color=ft.Colors.AMBER_700 if not is_dark else ft.Colors.AMBER_300),
                    ft.Text("MAIN ADMIN / OWNER", size=10, weight=ft.FontWeight.BOLD, color=ft.Colors.AMBER_900 if not is_dark else ft.Colors.AMBER_200),
                ],
                spacing=4,
                tight=True,
            ),
            padding=ft.Padding.symmetric(horizontal=8, vertical=3),
            border_radius=6,
            bgcolor=ft.Colors.AMBER_100 if not is_dark else ft.Colors.with_opacity(0.2, ft.Colors.AMBER_500),
            border=ft.Border.all(1, ft.Colors.AMBER_400),
        )

        status_pill = ft.Container(
            content=ft.Row(
                controls=[
                    ft.Container(width=7, height=7, border_radius=3.5, bgcolor=ft.Colors.GREEN_500),
                    ft.Text("Live Telemetry", size=10, weight=ft.FontWeight.W_500, color=ft.Colors.GREEN_700 if not is_dark else ft.Colors.GREEN_300),
                ],
                spacing=5,
                tight=True,
            ),
            padding=ft.Padding.symmetric(horizontal=7, vertical=2.5),
            border_radius=10,
            bgcolor=ft.Colors.GREEN_50 if not is_dark else ft.Colors.with_opacity(0.15, ft.Colors.GREEN_500),
        )

        title_col = ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Text(f"{greeting}, {clean_name}", size=20, weight=ft.FontWeight.BOLD, color=colors["text"]),
                        badge,
                        status_pill,
                    ],
                    spacing=8,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    wrap=True,
                ),
                ft.Text(
                    "Executive Command Center • Full Authority over Wardens, Finances, and Operations",
                    size=12,
                    color=colors["text_muted"],
                ),
            ],
            spacing=3,
            expand=True,
        )

        # Responsive Action Buttons
        btn_broadcast = ft.OutlinedButton(
            content=ft.Row(
                controls=[
                    ft.Icon(ft.Icons.CAMPAIGN_ROUNDED, size=15, color=ft.Colors.AMBER_700),
                    ft.Text("Broadcast Notice", size=11, weight=ft.FontWeight.BOLD),
                ],
                spacing=5,
                tight=True,
            ),
            on_click=lambda _: self._open_broadcast_dialog(colors),
            style=ft.ButtonStyle(
                shape=ft.RoundedRectangleBorder(radius=8),
                padding=ft.Padding.symmetric(horizontal=12, vertical=8),
            ),
        )

        theme_btn = ft.IconButton(
            icon=ft.Icons.DARK_MODE_ROUNDED if not is_dark else ft.Icons.LIGHT_MODE_ROUNDED,
            tooltip="Toggle Dark/Light Mode",
            icon_size=18,
            on_click=lambda _: self.toggle_theme_fn() if self.toggle_theme_fn else None,
        )

        refresh_btn = ft.IconButton(
            icon=ft.Icons.REFRESH_ROUNDED,
            tooltip="Refresh Telemetry",
            icon_size=18,
            on_click=lambda _: self.load_data(),
        )

        actions_wrap = ft.Row(
            controls=[btn_broadcast, theme_btn, refresh_btn],
            spacing=8,
            wrap=True,
            alignment=ft.MainAxisAlignment.END,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

        banner_content = ft.ResponsiveRow(
            controls=[
                ft.Container(
                    content=ft.Row(
                        controls=[avatar, title_col],
                        spacing=14,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    col={"xs": 12, "md": 7, "lg": 6.8},
                ),
                ft.Container(
                    content=actions_wrap,
                    alignment=ft.Alignment.CENTER_RIGHT,
                    col={"xs": 12, "md": 5, "lg": 5.2},
                ),
            ],
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

        return ft.Container(
            content=banner_content,
            padding=ft.Padding.symmetric(horizontal=18, vertical=14),
            border_radius=14,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, colors["border"]),
        )

    # ── Executive KPI Cards (Interactive + Hover Effects) ─────────────────────
    def _build_kpi_cards(self, colors: dict, is_dark: bool) -> ft.Control:
        m = self.metrics
        rev = m.get("total_revenue", 0.0)
        exp = m.get("total_expenses", 0.0)
        profit = m.get("net_profit", 0.0)
        margin = m.get("profit_margin_pct", 0.0)
        occ = m.get("occupancy_rate", 0.0)
        occ_beds = m.get("occupied_beds", 0)
        total_beds = m.get("total_beds", 0)
        total_rooms = m.get("total_rooms", 0)

        def _make_spark_bars(accent_col, heights):
            bars = []
            for h in heights:
                bars.append(
                    ft.Container(
                        width=3.5,
                        height=h,
                        border_radius=2,
                        bgcolor=ft.Colors.with_opacity(0.85, accent_col),
                    )
                )
            return ft.Row(
                controls=bars,
                spacing=3,
                vertical_alignment=ft.CrossAxisAlignment.END,
                alignment=ft.MainAxisAlignment.END,
            )

        def _make_interactive_card(title: str, value: str, subtext: str, badge_text: str, icon, accent_col, bg_tint, target_tab_idx: int, nav_target: str = None, spark_heights=None):
            if not spark_heights:
                spark_heights = [10, 16, 12, 20, 26]

            badge = ft.Container(
                content=ft.Text(badge_text, size=11, weight=ft.FontWeight.BOLD, color=accent_col),
                padding=ft.Padding.symmetric(horizontal=8, vertical=3),
                border_radius=6,
                bgcolor=bg_tint,
            )

            content_col = ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Text(title.upper(), size=11.5, weight=ft.FontWeight.BOLD, color=colors["text_muted"], expand=True, no_wrap=True),
                            ft.Container(
                                content=ft.Icon(icon, size=20, color=accent_col),
                                width=38,
                                height=38,
                                border_radius=10,
                                bgcolor=bg_tint,
                                alignment=ft.Alignment.CENTER,
                            ),
                        ],
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    ft.Row(
                        controls=[
                            ft.Text(value, size=22, weight=ft.FontWeight.BOLD, color=colors["text"], no_wrap=True),
                            ft.Container(expand=True),
                            _make_spark_bars(accent_col, spark_heights),
                        ],
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    ft.Row(
                        controls=[
                            badge,
                            ft.Container(expand=True),
                            ft.Text(subtext, size=12, color=colors["text_muted"], weight=ft.FontWeight.W_500, no_wrap=True),
                            ft.Icon(ft.Icons.ARROW_FORWARD_IOS_ROUNDED, size=11, color=colors["text_muted"]),
                        ],
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                ],
                spacing=6,
            )

            def _handle_card_click(_):
                if nav_target and self.on_navigate:
                    self.on_navigate(nav_target)
                else:
                    self._switch_tab(target_tab_idx, colors)

            card_container = ft.Container(
                content=content_col,
                padding=16,
                border_radius=12,
                bgcolor=colors["surface"],
                border=ft.Border.all(1, colors["border"]),
                on_click=_handle_card_click,
                ink=True,
                col={"xs": 12, "sm": 6, "md": 3},
            )

            # Add interactive hover effect
            self._apply_card_hover(card_container, is_dark, hover_scale=1.03, accent_glow=accent_col)
            return card_container

        bg_green = ft.Colors.GREEN_50 if not is_dark else ft.Colors.with_opacity(0.15, ft.Colors.GREEN_500)
        bg_amber = ft.Colors.AMBER_50 if not is_dark else ft.Colors.with_opacity(0.15, ft.Colors.AMBER_500)
        bg_indigo = ft.Colors.INDIGO_50 if not is_dark else ft.Colors.with_opacity(0.15, ft.Colors.INDIGO_500)
        bg_purple = ft.Colors.PURPLE_50 if not is_dark else ft.Colors.with_opacity(0.15, ft.Colors.PURPLE_500)

        card1 = _make_interactive_card(
            "Total Fee Revenue",
            f"₹{rev:,.0f}",
            "Fee Ledger",
            "+14.2% MoM",
            ft.Icons.ACCOUNT_BALANCE_ROUNDED,
            ft.Colors.GREEN_600,
            bg_green,
            target_tab_idx=1,
            nav_target="Fees",
            spark_heights=[10, 14, 18, 22, 26],
        )
        card2 = _make_interactive_card(
            "Operating Expenses",
            f"₹{exp:,.0f}",
            f"{len(m.get('category_breakdown', []))} Expense Heads",
            "Budget Tracked",
            ft.Icons.RECEIPT_LONG_ROUNDED,
            ft.Colors.AMBER_600,
            bg_amber,
            target_tab_idx=1,
            nav_target="Financial Management",
            spark_heights=[22, 18, 20, 16, 14],
        )
        card3 = _make_interactive_card(
            "Net Operating Profit",
            f"₹{profit:,.0f}",
            "P&L Surplus",
            f"{margin}% Margin",
            ft.Icons.TRENDING_UP_ROUNDED,
            ft.Colors.INDIGO_600,
            bg_indigo,
            target_tab_idx=1,
            nav_target="Financial Management",
            spark_heights=[12, 15, 18, 24, 28],
        )
        vacant_beds = max(0, total_beds - occ_beds)
        card4 = _make_interactive_card(
            "Bed Occupancy Rate",
            f"{occ}%",
            f"{occ_beds}/{total_beds} Beds",
            f"{vacant_beds} Vacant",
            ft.Icons.HOTEL_ROUNDED,
            ft.Colors.PURPLE_600,
            bg_purple,
            target_tab_idx=2,
            nav_target="Maintenance",
            spark_heights=[14, 16, 20, 22, 24],
        )

        return ft.ResponsiveRow(
            controls=[card1, card2, card3, card4],
            spacing=14,
            run_spacing=14,
        )

    # ── Executive Overview Split (P&L Analysis + Living Standards / TQM) ────────
    def _build_dashboard_executive_split(self, colors: dict, is_dark: bool) -> ft.Control:
        m = self.metrics
        rev = m.get("total_revenue", 0.0)
        exp = m.get("total_expenses", 0.0)
        profit = m.get("net_profit", 0.0)
        margin = m.get("profit_margin_pct", 0.0)
        cats = m.get("category_breakdown", [])
        occ = m.get("occupancy_rate", 0.0)
        occ_beds = m.get("occupied_beds", 0)
        total_beds = m.get("total_beds", 0)
        total_rooms = m.get("total_rooms", 0)

        # ── Left Card: Cash Flow & P&L Summary ──────────────────────────────
        def _metric_box(label, amount_str, sub_label, color, icon):
            return ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Row(
                            controls=[
                                ft.Icon(icon, size=13, color=color),
                                ft.Text(label, size=9, weight=ft.FontWeight.BOLD, color=colors["text_muted"], no_wrap=True),
                            ],
                            spacing=4,
                        ),
                        ft.Text(amount_str, size=15, weight=ft.FontWeight.BOLD, color=color, no_wrap=True),
                        ft.Text(sub_label, size=9.5, color=colors["text_muted"], no_wrap=True),
                    ],
                    spacing=2,
                ),
                padding=10,
                border_radius=10,
                bgcolor=colors["surface_alt"],
                border=ft.Border.all(1, colors["border"]),
                expand=True,
            )

        # ── Net Operating Margin Bar ──────────────────────────────────────────
        margin_bar_col = ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Text("Net Operating Margin", size=11, color=colors["text_muted"]),
                        ft.Container(expand=True),
                        ft.Text(f"{margin}% Return on Collections", size=11, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_600 if margin >= 0 else ft.Colors.RED_600),
                    ],
                ),
                ft.ProgressBar(
                    value=max(0.0, min(1.0, margin / 100.0)),
                    color=ft.Colors.GREEN_600 if margin >= 0 else ft.Colors.RED_600,
                    bgcolor=colors["surface_alt"],
                    height=6,
                    border_radius=3,
                ),
            ],
            spacing=3,
        )

        # ── Interactive Expenditure Category Explorer ─────────────────────────
        pnl_explorer_content = ft.Column(spacing=8)
        pnl_explorer_container = ft.Container(
            content=pnl_explorer_content,
        )

        category_theme_map = {
            "Staff Salaries": (ft.Icons.BADGE_ROUNDED, ft.Colors.INDIGO_500),
            "Mess & Dining": (ft.Icons.RESTAURANT_ROUNDED, ft.Colors.AMBER_600),
            "Electricity & Water": (ft.Icons.BOLT_ROUNDED, ft.Colors.CYAN_600),
            "Maintenance & Repairs": (ft.Icons.CONSTRUCTION_ROUNDED, ft.Colors.TEAL_500),
            "Internet & IT": (ft.Icons.WIFI_ROUNDED, ft.Colors.BLUE_500),
            "Security & Guard Services": (ft.Icons.SECURITY_ROUNDED, ft.Colors.PURPLE_500),
        }

        def _render_pnl_explorer():
            is_dark_mode = self.app_page.theme_mode == ft.ThemeMode.DARK
            cur_colors = get_colors(is_dark_mode)

            if self.selected_pnl_category is None:
                # ── ALL CATEGORIES LIST VIEW ──────────────────────────────────
                header = ft.Row(
                    controls=[
                        ft.Row(
                            controls=[
                                ft.Icon(ft.Icons.TOUCH_APP_ROUNDED, size=15, color=ft.Colors.INDIGO_600),
                                ft.Text("Primary Expenditure Distribution", size=11, weight=ft.FontWeight.BOLD, color=cur_colors["text"]),
                            ],
                            spacing=6,
                        ),
                        ft.Container(expand=True),
                        ft.Container(
                            content=ft.Text("Click category to inspect breakdown", size=9.5, color=cur_colors["text_muted"]),
                            padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                            border_radius=4,
                            bgcolor=cur_colors["surface_alt"],
                        ),
                    ],
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                )

                cat_cards = []
                for idx, cat in enumerate(cats[:5]):
                    c_name = cat["category"]
                    c_amt = cat["amount"]
                    c_pct = cat["percent"]
                    c_icon, c_color = category_theme_map.get(c_name, (ft.Icons.RECEIPT_LONG_ROUNDED, ft.Colors.BLUE_GREY_500))

                    card = ft.Container(
                        content=ft.Column(
                            controls=[
                                ft.Row(
                                    controls=[
                                        ft.Container(
                                            content=ft.Icon(c_icon, size=14, color=c_color),
                                            width=24,
                                            height=24,
                                            border_radius=6,
                                            bgcolor=ft.Colors.with_opacity(0.12, c_color),
                                            alignment=ft.Alignment.CENTER,
                                        ),
                                        ft.Text(c_name, size=11, weight=ft.FontWeight.W_500, color=cur_colors["text"]),
                                        ft.Container(expand=True),
                                        ft.Text(f"₹{c_amt:,.0f} ({c_pct}%)", size=11, weight=ft.FontWeight.BOLD, color=cur_colors["text"]),
                                        ft.Icon(ft.Icons.CHEVRON_RIGHT_ROUNDED, size=14, color=cur_colors["text_muted"]),
                                    ],
                                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                ),
                                ft.ProgressBar(
                                    value=c_pct / 100.0,
                                    color=c_color,
                                    bgcolor=cur_colors["surface_alt"],
                                    height=5,
                                    border_radius=3,
                                ),
                            ],
                            spacing=4,
                        ),
                        padding=ft.Padding.symmetric(horizontal=10, vertical=7),
                        border_radius=8,
                        bgcolor=cur_colors["surface_alt"],
                        border=ft.Border.all(1, cur_colors["border"]),
                        ink=True,
                        tooltip=f"Click to inspect all expenses under {c_name}",
                        on_click=lambda _, name=c_name: _select_category(name),
                    )
                    cat_cards.append(card)

                pnl_explorer_content.controls = [
                    header,
                    ft.Column(controls=cat_cards if cat_cards else [ft.Text("No expenditure recorded.", size=11, color=cur_colors["text_muted"])], spacing=6),
                ]

            else:
                # ── SPECIFIC CATEGORY DRILLDOWN VIEW ──────────────────────────
                target_cat = self.selected_pnl_category
                c_icon, c_color = category_theme_map.get(target_cat, (ft.Icons.RECEIPT_LONG_ROUNDED, ft.Colors.BLUE_GREY_500))

                # Find category metadata
                cat_meta = next((c for c in cats if c["category"] == target_cat), None)
                cat_amt = cat_meta["amount"] if cat_meta else 0.0
                cat_pct = cat_meta["percent"] if cat_meta else 0.0

                header = ft.Row(
                    controls=[
                        ft.Row(
                            controls=[
                                ft.Container(
                                    content=ft.Icon(c_icon, size=15, color=c_color),
                                    width=26,
                                    height=26,
                                    border_radius=6,
                                    bgcolor=ft.Colors.with_opacity(0.12, c_color),
                                    alignment=ft.Alignment.CENTER,
                                ),
                                ft.Text(f"{target_cat}", size=12, weight=ft.FontWeight.BOLD, color=cur_colors["text"]),
                                ft.Container(
                                    content=ft.Text(f"₹{cat_amt:,.0f} ({cat_pct}%)", size=10, weight=ft.FontWeight.BOLD, color=c_color),
                                    padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                                    border_radius=6,
                                    bgcolor=ft.Colors.with_opacity(0.12, c_color),
                                ),
                            ],
                            spacing=6,
                            vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        ),
                        ft.Container(expand=True),
                        ft.OutlinedButton(
                            content=ft.Row(
                                controls=[
                                    ft.Icon(ft.Icons.ARROW_BACK_ROUNDED, size=12),
                                    ft.Text("All Heads", size=10, weight=ft.FontWeight.BOLD),
                                ],
                                spacing=4,
                                tight=True,
                            ),
                            style=ft.ButtonStyle(
                                shape=ft.RoundedRectangleBorder(radius=6),
                                padding=ft.Padding.symmetric(horizontal=8, vertical=4),
                            ),
                            on_click=lambda _: _select_category(None),
                        ),
                    ],
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                )

                # Fetch real expenses for this category
                try:
                    cat_expenses = get_hostel_expenses(actor=self.user, category=target_cat)
                except Exception:
                    cat_expenses = []

                exp_items = []
                for exp_row in cat_expenses[:4]:
                    if isinstance(exp_row, dict):
                        eid = exp_row.get("id")
                        ecat = exp_row.get("category")
                        etitle = exp_row.get("title") or "Expense Disbursement"
                        eamt = float(exp_row.get("amount", 0.0))
                        edate = exp_row.get("expense_date") or ""
                        epaid_to = exp_row.get("paid_to") or "General"
                        epmode = exp_row.get("payment_mode") or "Cash"
                    else:
                        eid, ecat, etitle, eamt, edate, epaid_to, epmode = (
                            exp_row[0], exp_row[1], exp_row[2], exp_row[3], exp_row[4], exp_row[5], exp_row[6]
                        )

                    item = ft.Container(
                        content=ft.Row(
                            controls=[
                                ft.Container(
                                    content=ft.Icon(ft.Icons.RECEIPT_LONG_ROUNDED, size=14, color=c_color),
                                    width=24,
                                    height=24,
                                    border_radius=12,
                                    bgcolor=ft.Colors.with_opacity(0.12, c_color),
                                    alignment=ft.Alignment.CENTER,
                                ),
                                ft.Column(
                                    controls=[
                                        ft.Text(etitle or "Expense Disbursement", size=11, weight=ft.FontWeight.BOLD, color=cur_colors["text"], no_wrap=True, overflow=ft.TextOverflow.ELLIPSIS),
                                        ft.Text(f"Paid To: {epaid_to or 'General'} • {epmode or 'Cash'} • {str(edate)[:10]}", size=9, color=cur_colors["text_muted"], no_wrap=True),
                                    ],
                                    spacing=1,
                                    expand=True,
                                ),
                                ft.Text(f"-₹{eamt:,.0f}", size=12, weight=ft.FontWeight.BOLD, color=ft.Colors.RED_500, no_wrap=True),
                                ft.OutlinedButton(
                                    content=ft.Row(
                                        controls=[
                                            ft.Icon(ft.Icons.DESCRIPTION_ROUNDED, size=11, color=c_color),
                                            ft.Text("Voucher", size=9.5, weight=ft.FontWeight.BOLD),
                                        ],
                                        spacing=3,
                                        tight=True,
                                    ),
                                    style=ft.ButtonStyle(
                                        shape=ft.RoundedRectangleBorder(radius=6),
                                        padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                                    ),
                                    on_click=lambda _, r=(eid, eamt, epmode, edate, ecat, epaid_to, etitle): self._show_live_expense_details(r),
                                ),
                            ],
                            spacing=8,
                            vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        ),
                        padding=ft.Padding.symmetric(horizontal=8, vertical=5),
                        border_radius=8,
                        bgcolor=cur_colors["surface_alt"],
                        border=ft.Border.all(1, cur_colors["border"]),
                    )
                    exp_items.append(item)

                action_row = ft.Row(
                    controls=[
                        ft.TextButton(
                            content=ft.Row(
                                controls=[
                                    ft.Icon(ft.Icons.ADD_ROUNDED, size=13, color=ft.Colors.INDIGO_600),
                                    ft.Text(f"Log Expense in {target_cat}", size=10, weight=ft.FontWeight.BOLD),
                                ],
                                spacing=4,
                                tight=True,
                            ),
                            on_click=lambda _, cat=target_cat: self._open_add_expense_dialog(cur_colors, default_category=cat),
                        ),
                        ft.Container(expand=True),
                        ft.TextButton(
                            content=ft.Row(
                                controls=[
                                    ft.Icon(ft.Icons.ARROW_BACK_ROUNDED, size=12),
                                    ft.Text("Back to All Heads", size=10),
                                ],
                                spacing=4,
                                tight=True,
                            ),
                            on_click=lambda _: _select_category(None),
                        ),
                    ],
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                )

                pnl_explorer_content.controls = [
                    header,
                    ft.Column(controls=exp_items if exp_items else [ft.Text("No expense entries found for this category.", size=11, color=cur_colors["text_muted"])], spacing=4),
                    action_row,
                ]

        def _select_category(cat_name):
            self.selected_pnl_category = cat_name
            _render_pnl_explorer()
            pnl_explorer_container.update()

        _render_pnl_explorer()

        # ── Recent Fee Collections & Treasury Stream (Balances Left Card Height) ──
        try:
            recent_payments, _ = get_recent_executive_transactions(limit=2)
        except Exception:
            recent_payments = []

        payment_rows = []
        for p in recent_payments:
            # (id, amount, payment_mode, payment_date, receipt_number, student_name, student_id, fee_id)
            pid, p_amt, p_mode, p_date, r_no, s_name, s_id, fid = p
            p_date_str = str(p_date)[:10] if p_date else "Recently"
            payment_rows.append(
                ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Container(
                                content=ft.Icon(ft.Icons.CHECK_CIRCLE_ROUNDED, size=14, color=ft.Colors.GREEN_600),
                                width=24,
                                height=24,
                                border_radius=12,
                                bgcolor=ft.Colors.with_opacity(0.12, ft.Colors.GREEN_600),
                                alignment=ft.Alignment.CENTER,
                            ),
                            ft.Column(
                                controls=[
                                    ft.Text(s_name or "Student Inflow", size=11, weight=ft.FontWeight.BOLD, color=colors["text"], no_wrap=True),
                                    ft.Text(f"{s_id or 'STU'} • Rcpt #{r_no} • {p_mode} • {p_date_str}", size=9, color=colors["text_muted"], no_wrap=True),
                                ],
                                spacing=1,
                                expand=True,
                            ),
                            ft.Text(f"+₹{float(p_amt):,.0f}", size=11.5, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_600),
                        ],
                        spacing=8,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    padding=ft.Padding.symmetric(horizontal=8, vertical=5),
                    border_radius=8,
                    bgcolor=colors["surface_alt"],
                    border=ft.Border.all(1, colors["border"]),
                )
            )

        treasury_summary_row = ft.Container(
            content=ft.Row(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Icon(ft.Icons.ACCOUNT_BALANCE_ROUNDED, size=14, color=colors["text_muted"]),
                            ft.Text("Treasury Channels:", size=10, weight=ft.FontWeight.BOLD, color=colors["text_muted"]),
                        ],
                        spacing=4,
                    ),
                    ft.Container(
                        content=ft.Text(
                            "UPI & Digital: Active (Instant Settle)",
                            size=9.5,
                            weight=ft.FontWeight.W_500,
                            color=colors["text"],
                        ),
                        padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                        border_radius=4,
                        bgcolor=colors["surface_alt"],
                    ),
                    ft.Container(
                        content=ft.Text(
                            "Audit Reconciliation: 100% Synced",
                            size=9.5,
                            weight=ft.FontWeight.W_500,
                            color=ft.Colors.GREEN_600,
                        ),
                        padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                        border_radius=4,
                        bgcolor=colors["surface_alt"],
                    ),
                ],
                spacing=8,
                wrap=True,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            padding=ft.Padding.symmetric(vertical=2),
        )

        recent_collections_box = ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Icon(ft.Icons.RECEIPT_ROUNDED, size=14, color=ft.Colors.GREEN_600),
                            ft.Text("Recent Verified Fee Inflows & Receipts", size=10.5, weight=ft.FontWeight.BOLD, color=colors["text"]),
                            ft.Container(expand=True),
                            ft.Text(f"Gross: ₹{rev:,.0f}", size=9.5, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_600),
                        ],
                        spacing=6,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    ft.Column(controls=payment_rows if payment_rows else [ft.Text("No recent fee payments found.", size=10, color=colors["text_muted"])], spacing=4),
                    treasury_summary_row,
                ],
                spacing=6,
            ),
            padding=8,
            border_radius=8,
            bgcolor=colors["surface_alt"],
            border=ft.Border.all(1, colors["border"]),
        )

        left_content = ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Icon(ft.Icons.QUERY_STATS_ROUNDED, size=18, color=ft.Colors.INDIGO_600),
                        ft.Text("Executive Cash Flow & Net Profit Analysis", size=13, weight=ft.FontWeight.BOLD, color=colors["text"]),
                    ],
                    spacing=8,
                ),
                ft.Divider(height=1, color=colors["border"]),
                ft.Row(
                    controls=[
                        _metric_box("GROSS COLLECTIONS", f"₹{rev:,.0f}", "All Payments Inflow", ft.Colors.GREEN_600, ft.Icons.ARROW_DOWNWARD_ROUNDED),
                        _metric_box("OPERATING EXPENSES", f"-₹{exp:,.0f}", f"{len(cats)} Expense Heads", ft.Colors.RED_500, ft.Icons.ARROW_UPWARD_ROUNDED),
                        _metric_box("NET SURPLUS", f"₹{profit:,.0f}", f"{margin}% Operating Margin", ft.Colors.INDIGO_600, ft.Icons.ACCOUNT_BALANCE_WALLET_ROUNDED),
                    ],
                    spacing=8,
                ),
                margin_bar_col,
                pnl_explorer_container,
                recent_collections_box,
                ft.Container(height=4),
                ft.Row(
                    controls=[
                        ft.OutlinedButton(
                            content=ft.Row(
                                controls=[
                                    ft.Icon(ft.Icons.ARROW_FORWARD_ROUNDED, size=14, color=ft.Colors.INDIGO_600),
                                    ft.Text("Open Financial Ledger & Manage Expenses", size=11, weight=ft.FontWeight.BOLD),
                                ],
                                spacing=6,
                                tight=True,
                            ),
                            on_click=lambda _: self.on_navigate("Financial Management") if self.on_navigate else self._switch_tab(1, colors),
                            style=ft.ButtonStyle(
                                shape=ft.RoundedRectangleBorder(radius=8),
                                padding=ft.Padding.symmetric(horizontal=12, vertical=8),
                            ),
                        ),
                    ],
                    spacing=8,
                ),
            ],
            spacing=10,
        )

        left_card = ft.Container(
            content=left_content,
            padding=18,
            border_radius=12,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, colors["border"]),
            col={"xs": 12, "md": 6},
        )
        self._apply_card_hover(left_card, is_dark, hover_scale=1.01)

        # ── Right Card: Live Room & Bed Occupancy Matrix ──
        try:
            rooms_data = get_all_rooms(actor=self.user)
        except Exception:
            rooms_data = []

        total_rooms_count = len(rooms_data)
        total_beds_count = sum(int(r[3]) for r in rooms_data)
        occupied_beds_count = sum(int(r[4]) for r in rooms_data)
        vacant_beds_count = max(total_beds_count - occupied_beds_count, 0)
        overall_occ_rate = (occupied_beds_count / total_beds_count * 100.0) if total_beds_count > 0 else 0.0

        floors_set = sorted(list({int(r[2]) for r in rooms_data if r[2] is not None}))

        rooms_list_container = ft.ResponsiveRow(spacing=8, run_spacing=8)

        def _render_matrix_rooms():
            cur_f = getattr(self, "selected_matrix_filter", "All")
            if cur_f == "All":
                filtered = rooms_data
            elif cur_f == "Vacant":
                filtered = [r for r in rooms_data if int(r[5]) > 0]
            elif cur_f.startswith("Floor"):
                try:
                    f_num = int(cur_f.split()[1])
                    filtered = [r for r in rooms_data if int(r[2]) == f_num]
                except Exception:
                    filtered = rooms_data
            else:
                filtered = rooms_data

            cards = []
            for r in filtered:
                r_id, r_num, flr, cap, occ_b, avail_b, st, r_type = r[:8]
                cap = int(cap or 1)
                occ_b = int(occ_b or 0)
                avail_b = int(avail_b or 0)

                # Bed dots visual representation
                bed_dots = []
                for b_i in range(1, cap + 1):
                    is_occ = (b_i <= occ_b)
                    b_color = ft.Colors.PURPLE_600 if is_occ else ft.Colors.GREEN_600
                    bed_dots.append(
                        ft.Container(
                            tooltip=f"Bed #{b_i}: {'Occupied' if is_occ else 'Available'}",
                            width=13,
                            height=13,
                            border_radius=3,
                            bgcolor=ft.Colors.with_opacity(0.18, b_color),
                            border=ft.Border.all(1.2, b_color),
                            content=ft.Icon(
                                ft.Icons.SINGLE_BED_ROUNDED if is_occ else ft.Icons.ADD_ROUNDED,
                                size=8.5,
                                color=b_color,
                            ),
                            alignment=ft.Alignment.CENTER,
                        )
                    )

                status_bg = (
                    ft.Colors.RED_500 if avail_b == 0
                    else ft.Colors.AMBER_600 if occ_b > 0
                    else ft.Colors.GREEN_600
                )
                status_text = "Full" if avail_b == 0 else f"{avail_b} Free"

                room_card = ft.Container(
                    content=ft.Column(
                        controls=[
                            ft.Row(
                                controls=[
                                    ft.Text(f"Room {r_num}", size=11.5, weight=ft.FontWeight.BOLD, color=colors["text"]),
                                    ft.Container(
                                        content=ft.Text(f"Fl {flr}", size=8.5, weight=ft.FontWeight.W_500, color=colors["text_muted"]),
                                        padding=ft.Padding.symmetric(horizontal=4, vertical=1),
                                        border_radius=4,
                                        bgcolor=colors["surface"],
                                    ),
                                    ft.Container(expand=True),
                                    ft.Container(
                                        content=ft.Text(status_text, size=8.5, weight=ft.FontWeight.BOLD, color=status_bg),
                                        padding=ft.Padding.symmetric(horizontal=5, vertical=1.5),
                                        border_radius=4,
                                        bgcolor=ft.Colors.with_opacity(0.12, status_bg),
                                    ),
                                ],
                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                            ),
                            ft.Row(
                                controls=[
                                    ft.Row(controls=bed_dots, spacing=3),
                                    ft.Container(expand=True),
                                    ft.Text(f"{occ_b}/{cap} Beds", size=9, color=colors["text_muted"], weight=ft.FontWeight.W_500),
                                ],
                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                            ),
                        ],
                        spacing=5,
                    ),
                    padding=ft.Padding.symmetric(horizontal=8, vertical=6),
                    border_radius=8,
                    bgcolor=colors["surface_alt"],
                    border=ft.Border.all(1, colors["border"]),
                    col={"xs": 12, "sm": 6},
                    ink=True,
                    tooltip=f"Click to inspect Room {r_num} occupants & beds",
                    on_click=lambda _, rn=r_num, c=cap, fl=flr: self._show_room_occupants_dialog(rn, c, fl),
                )
                cards.append(room_card)

            if not cards:
                cards.append(
                    ft.Container(
                        content=ft.Text("No rooms match the selected filter.", size=11, color=colors["text_muted"]),
                        padding=12,
                        alignment=ft.Alignment.CENTER,
                        col={"xs": 12},
                    )
                )

            rooms_list_container.controls = cards

        def _set_matrix_filter(f_name):
            self.selected_matrix_filter = f_name
            _render_matrix_rooms()
            rooms_list_container.update()
            filter_row.controls = _build_matrix_filter_buttons()
            filter_row.update()

        def _build_matrix_filter_buttons():
            opts = [("All", f"All ({total_rooms_count})")]
            for fl in floors_set:
                f_count = sum(1 for r in rooms_data if int(r[2]) == fl)
                opts.append((f"Floor {fl}", f"Floor {fl} ({f_count})"))
            vac_count = sum(1 for r in rooms_data if int(r[5]) > 0)
            opts.append(("Vacant", f"Has Vacancy ({vac_count})"))

            btns = []
            cur_f = getattr(self, "selected_matrix_filter", "All")
            for f_val, f_label in opts:
                is_sel = (cur_f == f_val)
                btns.append(
                    ft.Container(
                        content=ft.Text(
                            f_label,
                            size=9.5,
                            weight=ft.FontWeight.BOLD if is_sel else ft.FontWeight.W_500,
                            color=ft.Colors.WHITE if is_sel else colors["text_muted"],
                        ),
                        padding=ft.Padding.symmetric(horizontal=8, vertical=4),
                        border_radius=6,
                        bgcolor=ft.Colors.INDIGO_600 if is_sel else ft.Colors.TRANSPARENT,
                        border=ft.Border.all(1, ft.Colors.INDIGO_600 if is_sel else colors["border"]),
                        ink=True,
                        on_click=lambda _, fv=f_val: _set_matrix_filter(fv),
                    )
                )
            return btns

        filter_row = ft.Row(
            controls=_build_matrix_filter_buttons(),
            spacing=6,
            wrap=True,
        )

        _render_matrix_rooms()

        # ── Recent Bed Allotments & Floor Distribution (Balances Card Height) ──
        try:
            recent_allocs = get_allocations(actor=self.user)[:3]
        except Exception:
            recent_allocs = []

        alloc_rows = []
        for a in recent_allocs:
            # (allocation_id, student_id, student_name, room_number, floor, bed_number, allocated_date)
            aid, s_id, s_name, r_num, fl, bed_n, a_date = a
            date_str = str(a_date)[:10] if a_date else "Recently"
            alloc_rows.append(
                ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Container(
                                content=ft.Icon(ft.Icons.PERSON_PIN_ROUNDED, size=14, color=ft.Colors.INDIGO_600),
                                width=24,
                                height=24,
                                border_radius=12,
                                bgcolor=ft.Colors.with_opacity(0.12, ft.Colors.INDIGO_600),
                                alignment=ft.Alignment.CENTER,
                            ),
                            ft.Column(
                                controls=[
                                    ft.Text(s_name, size=11, weight=ft.FontWeight.BOLD, color=colors["text"], no_wrap=True),
                                    ft.Text(f"{s_id} • Allotment Date: {date_str}", size=9, color=colors["text_muted"], no_wrap=True),
                                ],
                                spacing=1,
                                expand=True,
                            ),
                            ft.Container(
                                content=ft.Row(
                                    controls=[
                                        ft.Icon(ft.Icons.SINGLE_BED_ROUNDED, size=12, color=ft.Colors.PURPLE_600),
                                        ft.Text(f"Rm {r_num} • Bed {bed_n}", size=9.5, weight=ft.FontWeight.BOLD, color=ft.Colors.PURPLE_600),
                                    ],
                                    spacing=3,
                                ),
                                padding=ft.Padding.symmetric(horizontal=7, vertical=3),
                                border_radius=6,
                                bgcolor=ft.Colors.with_opacity(0.12, ft.Colors.PURPLE_600),
                            ),
                        ],
                        spacing=8,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    padding=ft.Padding.symmetric(horizontal=8, vertical=5),
                    border_radius=8,
                    bgcolor=colors["surface_alt"],
                    border=ft.Border.all(1, colors["border"]),
                )
            )

        floor_summary_row = ft.Container(
            content=ft.Row(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Icon(ft.Icons.STAIRS_ROUNDED, size=14, color=colors["text_muted"]),
                            ft.Text("Floor Occupancy:", size=10, weight=ft.FontWeight.BOLD, color=colors["text_muted"]),
                        ],
                        spacing=4,
                    ),
                    ft.Container(
                        content=ft.Text(
                            f"Floor 1: {sum(int(r[4]) for r in rooms_data if int(r[2]) == 1)}/{sum(int(r[3]) for r in rooms_data if int(r[2]) == 1)} Beds ({sum(int(r[5]) for r in rooms_data if int(r[2]) == 1)} Free)",
                            size=9.5,
                            weight=ft.FontWeight.W_500,
                            color=colors["text"],
                        ),
                        padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                        border_radius=4,
                        bgcolor=colors["surface_alt"],
                    ),
                    ft.Container(
                        content=ft.Text(
                            f"Floor 2: {sum(int(r[4]) for r in rooms_data if int(r[2]) == 2)}/{sum(int(r[3]) for r in rooms_data if int(r[2]) == 2)} Beds ({sum(int(r[5]) for r in rooms_data if int(r[2]) == 2)} Free)",
                            size=9.5,
                            weight=ft.FontWeight.W_500,
                            color=colors["text"],
                        ),
                        padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                        border_radius=4,
                        bgcolor=colors["surface_alt"],
                    ),
                    ft.Container(
                        content=ft.Text(
                            f"Hostel Living Run-Rate: {overall_occ_rate:.1f}%",
                            size=9.5,
                            weight=ft.FontWeight.W_500,
                            color=ft.Colors.PURPLE_600,
                        ),
                        padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                        border_radius=4,
                        bgcolor=colors["surface_alt"],
                    ),
                ],
                spacing=8,
                wrap=True,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            padding=ft.Padding.symmetric(vertical=2),
        )

        recent_allotments_box = ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Icon(ft.Icons.HOW_TO_REG_ROUNDED, size=14, color=ft.Colors.INDIGO_600),
                            ft.Text("Recent Resident Check-Ins & Bed Allotments", size=10.5, weight=ft.FontWeight.BOLD, color=colors["text"]),
                            ft.Container(expand=True),
                            ft.Text(f"{len(rooms_data)} Rooms Live", size=9.5, color=colors["text_muted"]),
                        ],
                        spacing=6,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    ft.Column(controls=alloc_rows if alloc_rows else [ft.Text("No recent room allocations found.", size=10, color=colors["text_muted"])], spacing=4),
                    floor_summary_row,
                ],
                spacing=6,
            ),
            padding=8,
            border_radius=8,
            bgcolor=colors["surface_alt"],
            border=ft.Border.all(1, colors["border"]),
        )

        right_content = ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Icon(ft.Icons.BED_ROUNDED, size=18, color=ft.Colors.INDIGO_600),
                        ft.Text("Live Room & Bed Occupancy Matrix", size=13, weight=ft.FontWeight.BOLD, color=colors["text"]),
                        ft.Container(expand=True),
                        ft.OutlinedButton(
                            content=ft.Row(
                                controls=[
                                    ft.Icon(ft.Icons.PERSON_ADD_ALT_1_ROUNDED, size=12, color=ft.Colors.INDIGO_600),
                                    ft.Text("Allocate Bed", size=10, weight=ft.FontWeight.BOLD),
                                ],
                                spacing=4,
                                tight=True,
                            ),
                            style=ft.ButtonStyle(
                                shape=ft.RoundedRectangleBorder(radius=6),
                                padding=ft.Padding.symmetric(horizontal=8, vertical=4),
                            ),
                            on_click=lambda _: self._open_allocate_dialog(),
                        ),
                    ],
                    spacing=8,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                ft.Divider(height=1, color=colors["border"]),
                ft.Row(
                    controls=[
                        _metric_box("TOTAL CAPACITY", f"{total_beds_count} Beds", f"{total_rooms_count} Operational Rooms", ft.Colors.INDIGO_600, ft.Icons.HOTEL_ROUNDED),
                        _metric_box("OCCUPIED BEDS", f"{occupied_beds_count} Beds", f"{overall_occ_rate:.1f}% Run-Rate", ft.Colors.PURPLE_600, ft.Icons.BED_ROUNDED),
                        _metric_box("VACANT BEDS", f"{vacant_beds_count} Free", "Immediate Move-In", ft.Colors.GREEN_600, ft.Icons.MEETING_ROOM_ROUNDED),
                    ],
                    spacing=8,
                ),
                ft.Column(
                    controls=[
                        ft.Row(
                            controls=[
                                ft.Text("Hostel Bed Capacity Utilization:", size=9.5, color=colors["text_muted"], weight=ft.FontWeight.W_500),
                                ft.Container(expand=True),
                                ft.Text(f"{overall_occ_rate:.1f}% Occupied ({occupied_beds_count}/{total_beds_count})", size=9.5, weight=ft.FontWeight.BOLD, color=ft.Colors.PURPLE_600),
                            ],
                        ),
                        ft.ProgressBar(
                            value=overall_occ_rate / 100.0,
                            color=ft.Colors.PURPLE_600,
                            bgcolor=colors["surface_alt"],
                            height=4,
                            border_radius=2,
                        ),
                    ],
                    spacing=2,
                ),
                filter_row,
                rooms_list_container,
                recent_allotments_box,
                ft.Container(height=4),
                ft.Row(
                    controls=[
                        ft.OutlinedButton(
                            content=ft.Row(
                                controls=[
                                    ft.Icon(ft.Icons.ARROW_FORWARD_ROUNDED, size=14, color=ft.Colors.INDIGO_600),
                                    ft.Text("Open Full Rooms Directory & Floor Map", size=11, weight=ft.FontWeight.BOLD),
                                ],
                                spacing=6,
                                tight=True,
                            ),
                            on_click=lambda _: self.on_navigate("Rooms") if self.on_navigate else None,
                            style=ft.ButtonStyle(
                                shape=ft.RoundedRectangleBorder(radius=8),
                                padding=ft.Padding.symmetric(horizontal=12, vertical=8),
                            ),
                        ),
                        ft.FilledButton(
                            content=ft.Row(
                                controls=[
                                    ft.Icon(ft.Icons.RESTAURANT_MENU_ROUNDED, size=14, color=ft.Colors.WHITE),
                                    ft.Text("Manage Mess Menu", size=11, weight=ft.FontWeight.BOLD),
                                ],
                                spacing=6,
                                tight=True,
                            ),
                            bgcolor=ft.Colors.AMBER_700,
                            on_click=lambda _: self.on_navigate("Mess Menu") if self.on_navigate else None,
                            style=ft.ButtonStyle(
                                shape=ft.RoundedRectangleBorder(radius=8),
                                padding=ft.Padding.symmetric(horizontal=12, vertical=8),
                            ),
                        ),
                    ],
                    spacing=8,
                    wrap=True,
                ),
            ],
            spacing=10,
        )

        right_card = ft.Container(
            content=right_content,
            padding=18,
            border_radius=12,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, colors["border"]),
            col={"xs": 12, "md": 6},
        )
        self._apply_card_hover(right_card, is_dark, hover_scale=1.01)

        return ft.ResponsiveRow(
            controls=[left_card, right_card],
            spacing=14,
            run_spacing=14,
        )

    # ── Executive Navigation Hub (4 Specialized Command Cards) ────────────────
    def _build_executive_nav_hub(self, colors: dict, is_dark: bool) -> ft.Control:
        modules = [
            (
                "Staff & Warden Management",
                "Supervise wardens, configure shifts, update phone & address, and manage credentials.",
                ft.Icons.BADGE_ROUNDED,
                ft.Colors.INDIGO_600,
                "Staff Management",
                "Manage Staff",
            ),
            (
                "Financial Management",
                "Review revenue collections, log operating expenditures, and examine ledger history.",
                ft.Icons.ACCOUNT_BALANCE_WALLET_ROUNDED,
                ft.Colors.GREEN_600,
                "Financial Management",
                "Manage Finances",
            ),
            (
                "Maintenance & Facility",
                "Inspect facility assets, preventive maintenance schedules, and active work orders.",
                ft.Icons.BUILD_CIRCLE_ROUNDED,
                ft.Colors.AMBER_700,
                "Maintenance",
                "View Facility",
            ),
            (
                "Tamper-Evident Activity Logs",
                "Immutable system audit trail tracking admin logins, expense entries, and access changes.",
                ft.Icons.SECURITY_ROUNDED,
                ft.Colors.PURPLE_600,
                "Activity Logs",
                "View Audit Logs",
            ),
            (
                "Mess & Dining Operations",
                "Supervise weekly menu planner, pantry stock alerts, diner headcount, and student feedback.",
                ft.Icons.RESTAURANT_ROUNDED,
                ft.Colors.TEAL_600,
                "Mess & Dining",
                "Manage Mess & Dining",
            ),
        ]

        cards = []
        for title, desc, icon, accent_col, route, btn_text in modules:
            bg_tint = ft.Colors.with_opacity(0.12, accent_col)
            card = ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Row(
                            controls=[
                                ft.Container(
                                    content=ft.Icon(icon, size=20, color=accent_col),
                                    width=38,
                                    height=38,
                                    border_radius=8,
                                    bgcolor=bg_tint,
                                    alignment=ft.Alignment.CENTER,
                                ),
                                ft.Text(title, size=13, weight=ft.FontWeight.BOLD, color=colors["text"], expand=True),
                            ],
                            spacing=10,
                            vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        ),
                        ft.Text(desc, size=11, color=colors["text_muted"], max_lines=2, overflow=ft.TextOverflow.ELLIPSIS),
                        ft.Container(expand=True),
                        ft.FilledButton(
                            content=ft.Row(
                                controls=[
                                    ft.Text(btn_text, size=11, weight=ft.FontWeight.BOLD),
                                    ft.Icon(ft.Icons.CHEVRON_RIGHT_ROUNDED, size=14),
                                ],
                                spacing=4,
                                tight=True,
                            ),
                            bgcolor=accent_col,
                            on_click=lambda _, r=route: self.on_navigate(r) if self.on_navigate else None,
                            style=ft.ButtonStyle(
                                shape=ft.RoundedRectangleBorder(radius=8),
                                padding=ft.Padding.symmetric(horizontal=12, vertical=8),
                            ),
                        ),
                    ],
                    spacing=8,
                ),
                padding=16,
                border_radius=12,
                bgcolor=colors["surface"],
                border=ft.Border.all(1, colors["border"]),
                col={"xs": 12, "sm": 6, "md": 4, "lg": 2.4},
                height=165,
                ink=True,
                on_click=lambda _, r=route: self.on_navigate(r) if self.on_navigate else None,
            )
            self._apply_card_hover(card, is_dark, hover_scale=1.03, accent_glow=accent_col)
            cards.append(card)

        return ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Icon(ft.Icons.HUB_ROUNDED, size=18, color=ft.Colors.INDIGO_600),
                        ft.Text("Executive Operational Modules & Workflows", size=14, weight=ft.FontWeight.BOLD, color=colors["text"]),
                    ],
                    spacing=8,
                ),
                ft.ResponsiveRow(controls=cards, spacing=14, run_spacing=14),
            ],
            spacing=10,
        )

    # ── Tabs Section (Clean Labels & Hover Effects) ───────────────────────────
    def _build_tabs_wrapper(self, colors: dict, is_dark: bool) -> ft.Control:
        tab_definitions = [
            ("Staff Management", ft.Icons.SUPERVISED_USER_CIRCLE_ROUNDED),
            ("Financial Management", ft.Icons.ACCOUNT_BALANCE_WALLET_ROUNDED),
            ("Maintenance", ft.Icons.BUILD_CIRCLE_ROUNDED),
            ("Activity Logs", ft.Icons.SECURITY_ROUNDED),
            ("Approvals Centre", ft.Icons.VERIFIED_ROUNDED),
            ("Department Scorecards", ft.Icons.ASSESSMENT_ROUNDED),
        ]

        self.tab_buttons = []
        for idx, (title, icon) in enumerate(tab_definitions):
            is_active = (idx == self.selected_tab_idx)

            btn = ft.Container(
                content=ft.Row(
                    controls=[
                        ft.Icon(icon, size=16, color=ft.Colors.WHITE if is_active else colors["text_muted"]),
                        ft.Text(title, size=12, weight=ft.FontWeight.BOLD if is_active else ft.FontWeight.NORMAL, color=ft.Colors.WHITE if is_active else colors["text_muted"]),
                    ],
                    spacing=6,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    tight=True,
                ),
                padding=ft.Padding.symmetric(horizontal=14, vertical=8),
                border_radius=8,
                bgcolor=ft.Colors.INDIGO_600 if is_active else ft.Colors.TRANSPARENT,
                on_click=lambda _, i=idx: self._switch_tab(i, colors),
                animate=ft.Animation(160, ft.AnimationCurve.EASE_OUT),
                ink=True,
            )

            # Tab hover highlight
            def _make_tab_hover(b=btn, active_idx=idx):
                def _tab_hover(e):
                    if active_idx != self.selected_tab_idx:
                        b.bgcolor = colors["surface"] if e.data == "true" else ft.Colors.TRANSPARENT
                        b.update()
                return _tab_hover

            btn.on_hover = _make_tab_hover()
            self.tab_buttons.append(btn)

        tabs_header = ft.Container(
            content=ft.Row(
                controls=self.tab_buttons,
                spacing=8,
                wrap=True,
            ),
            padding=ft.Padding.symmetric(horizontal=8, vertical=6),
            border_radius=10,
            bgcolor=colors["surface_alt"],
        )

        self._render_active_tab(colors)

        return ft.Column(
            controls=[
                tabs_header,
                ft.Container(height=4),
                self.tab_content_area,
            ],
            spacing=10,
        )

    def _switch_tab(self, idx: int, colors: dict):
        self.selected_tab_idx = idx
        for i, btn in enumerate(self.tab_buttons):
            is_active = (i == idx)
            btn.bgcolor = ft.Colors.INDIGO_600 if is_active else ft.Colors.TRANSPARENT
            row = btn.content
            row.controls[0].color = ft.Colors.WHITE if is_active else colors["text_muted"]
            row.controls[1].color = ft.Colors.WHITE if is_active else colors["text_muted"]
            row.controls[1].weight = ft.FontWeight.BOLD if is_active else ft.FontWeight.NORMAL

        self._render_active_tab(colors)
        self.app_page.update()

    def _render_active_tab(self, colors: dict):
        if self.selected_tab_idx == 0:
            self.tab_content_area.content = self._build_wardens_tab(colors)
        elif self.selected_tab_idx == 1:
            self.tab_content_area.content = self._build_financials_tab(colors)
        elif self.selected_tab_idx == 2:
            self.tab_content_area.content = self._build_facility_tab(colors)
        elif self.selected_tab_idx == 3:
            self.tab_content_area.content = self._build_audit_tab(colors)
        elif self.selected_tab_idx == 4:
            self.tab_content_area.content = self._build_approvals_centre_tab(colors)
        elif self.selected_tab_idx == 5:
            self.tab_content_area.content = self._build_department_scorecards_tab(colors)
        elif self.selected_tab_idx == 4:
            self.tab_content_area.content = self._build_approvals_centre_tab(colors)
        elif self.selected_tab_idx == 5:
            self.tab_content_area.content = self._build_department_scorecards_tab(colors)

    # ── Tab 0: Staff & Security Personnel Management ─────────────────────────
    def _build_wardens_tab(self, colors: dict) -> ft.Control:
        is_dark = self.app_page.theme_mode == ft.ThemeMode.DARK
        wardens = get_wardens_staff_list(actor=self.user)
        guards = get_guards_staff_list(actor=self.user)

        # Sub-tab pill selector (Wardens vs Security Guards)
        subtab_selector = ft.Container(
            content=ft.Row(
                controls=[
                    ft.Container(
                        content=ft.Row([
                            ft.Icon(ft.Icons.ADMIN_PANEL_SETTINGS_ROUNDED, size=14, color=ft.Colors.WHITE if self.staff_subtab == 0 else colors["text_muted"]),
                            ft.Text(f"Hostel Wardens ({len(wardens)})", size=11, weight=ft.FontWeight.BOLD if self.staff_subtab == 0 else ft.FontWeight.NORMAL, color=ft.Colors.WHITE if self.staff_subtab == 0 else colors["text_muted"]),
                        ], spacing=6, tight=True),
                        padding=ft.Padding.symmetric(horizontal=14, vertical=7),
                        border_radius=7,
                        bgcolor=ft.Colors.INDIGO_600 if self.staff_subtab == 0 else ft.Colors.TRANSPARENT,
                        ink=True,
                        on_click=lambda _: self._switch_staff_subtab(0),
                    ),
                    ft.Container(
                        content=ft.Row([
                            ft.Icon(ft.Icons.SECURITY_ROUNDED, size=14, color=ft.Colors.WHITE if self.staff_subtab == 1 else colors["text_muted"]),
                            ft.Text(f"Security Guards & Gate Staff ({len(guards)})", size=11, weight=ft.FontWeight.BOLD if self.staff_subtab == 1 else ft.FontWeight.NORMAL, color=ft.Colors.WHITE if self.staff_subtab == 1 else colors["text_muted"]),
                        ], spacing=6, tight=True),
                        padding=ft.Padding.symmetric(horizontal=14, vertical=7),
                        border_radius=7,
                        bgcolor=ft.Colors.INDIGO_600 if self.staff_subtab == 1 else ft.Colors.TRANSPARENT,
                        ink=True,
                        on_click=lambda _: self._switch_staff_subtab(1),
                    ),
                ],
                spacing=6,
            ),
            padding=4,
            border_radius=9,
            bgcolor=colors["surface_alt"],
            border=ft.Border.all(1, colors["border"]),
        )

        if self.staff_subtab == 1:
            content_section = self._build_guards_section(colors, guards, is_dark)
        else:
            content_section = self._build_wardens_section(colors, wardens, is_dark)

        return ft.Column(
            controls=[
                subtab_selector,
                content_section,
            ],
            spacing=14,
        )

    def _switch_staff_subtab(self, idx: int):
        self.staff_subtab = idx
        self.load_data()

    def _build_wardens_section(self, colors: dict, wardens: list, is_dark: bool) -> ft.Control:
        active_count = sum(1 for w in wardens if w["is_active"])

        # Overview Stats Bar
        stats_bar = ft.Container(
            content=ft.ResponsiveRow(
                controls=[
                    ft.Container(
                        content=ft.Row(
                            controls=[
                                ft.Icon(ft.Icons.VERIFIED_USER_ROUNDED, color=ft.Colors.GREEN_600, size=20),
                                ft.Text(f"Total Wardens on Staff: {len(wardens)}", size=13, weight=ft.FontWeight.BOLD, color=colors["text"]),
                                ft.Container(
                                    content=ft.Text(f"{active_count} Active", size=11, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_700 if not is_dark else ft.Colors.GREEN_300),
                                    padding=ft.Padding.symmetric(horizontal=8, vertical=2),
                                    border_radius=6,
                                    bgcolor=ft.Colors.GREEN_100 if not is_dark else ft.Colors.with_opacity(0.2, ft.Colors.GREEN_500),
                                ),
                            ],
                            spacing=8,
                            vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        ),
                        col={"xs": 12, "md": 8},
                    ),
                    ft.Container(
                        content=ft.FilledButton(
                            content=ft.Row(
                                controls=[
                                    ft.Icon(ft.Icons.PERSON_ADD_ROUNDED, size=15, color=ft.Colors.WHITE),
                                    ft.Text("Register New Warden", size=12, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                                ],
                                spacing=6,
                                tight=True,
                            ),
                            bgcolor=ft.Colors.INDIGO_600,
                            on_click=lambda _: self._open_add_warden_dialog(colors),
                        ),
                        alignment=ft.Alignment.CENTER_RIGHT,
                        col={"xs": 12, "md": 4},
                    ),
                ],
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            padding=ft.Padding.symmetric(horizontal=16, vertical=12),
            border_radius=10,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, colors["border"]),
        )

        warden_cards = []
        for w in wardens:
            is_active = w["is_active"]
            initials = "".join([part[0] for part in w["full_name"].split()[:2]]).upper() or "WA"
            shift = w.get("duty_shift") or "General Shift"

            card_actions = [
                ft.OutlinedButton(
                    content=ft.Text("Edit", size=11),
                    on_click=lambda _, wd=w: self._open_edit_warden_dialog(wd, colors),
                    style=ft.ButtonStyle(
                        shape=ft.RoundedRectangleBorder(radius=6),
                        padding=ft.Padding.symmetric(horizontal=8, vertical=4),
                    ),
                ),
                ft.OutlinedButton(
                    content=ft.Text("Suspend" if is_active else "Activate", size=11),
                    on_click=lambda _, uid=w["id"], act=is_active: self._toggle_warden(uid, not act, colors),
                    style=ft.ButtonStyle(
                        color=ft.Colors.RED_600 if is_active else ft.Colors.GREEN_600,
                        shape=ft.RoundedRectangleBorder(radius=6),
                        padding=ft.Padding.symmetric(horizontal=8, vertical=4),
                    ),
                ),
            ]

            if not is_active:
                card_actions.append(
                    ft.OutlinedButton(
                        content=ft.Row(
                            controls=[
                                ft.Icon(ft.Icons.DELETE_FOREVER_ROUNDED, size=13, color=ft.Colors.RED_600),
                                ft.Text("Delete", size=11, color=ft.Colors.RED_600, weight=ft.FontWeight.BOLD),
                            ],
                            spacing=3,
                            tight=True,
                        ),
                        on_click=lambda _, wd=w: self._confirm_delete_warden_dialog(wd, colors),
                        style=ft.ButtonStyle(
                            shape=ft.RoundedRectangleBorder(radius=6),
                            padding=ft.Padding.symmetric(horizontal=8, vertical=4),
                            side=ft.BorderSide(1, ft.Colors.RED_300),
                        ),
                    )
                )

            card_actions.extend([
                ft.OutlinedButton(
                    content=ft.Text("Reset Pwd", size=11),
                    on_click=lambda _, uid=w["id"], un=w["username"]: self._open_reset_password_dialog(uid, un, colors),
                    style=ft.ButtonStyle(
                        shape=ft.RoundedRectangleBorder(radius=6),
                        padding=ft.Padding.symmetric(horizontal=8, vertical=4),
                    ),
                ),
                ft.IconButton(
                    icon=ft.Icons.HISTORY_ROUNDED,
                    icon_size=18,
                    tooltip="View Warden Activity Logs",
                    on_click=lambda _, uid=w["id"], nm=w["full_name"]: self._open_warden_activity_dialog(uid, nm, colors),
                ),
            ])

            card_inner = ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Container(
                                content=ft.Text(initials, size=15, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                                width=44,
                                height=44,
                                border_radius=22,
                                bgcolor=ft.Colors.INDIGO_600 if is_active else ft.Colors.GREY_500,
                                alignment=ft.Alignment.CENTER,
                            ),
                            ft.Column(
                                controls=[
                                    ft.Text(w["full_name"], size=14, weight=ft.FontWeight.BOLD, color=colors["text"]),
                                    ft.Text(f"Username: {w['username']}", size=11, color=colors["text_muted"]),
                                ],
                                spacing=1,
                                expand=True,
                            ),
                            ft.Container(
                                content=ft.Text("ACTIVE" if is_active else "SUSPENDED", size=9, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_700 if is_active else ft.Colors.RED_600),
                                padding=ft.Padding.symmetric(horizontal=8, vertical=3),
                                border_radius=6,
                                bgcolor=ft.Colors.GREEN_100 if is_active else ft.Colors.RED_100,
                            ),
                        ],
                        spacing=12,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    ft.Divider(height=1, color=colors["border"]),
                    ft.Row(
                        controls=[
                            ft.Icon(ft.Icons.SCHEDULE_ROUNDED, size=14, color=ft.Colors.INDIGO_600),
                            ft.Text("Duty Shift:", size=11, weight=ft.FontWeight.BOLD, color=colors["text_muted"]),
                            ft.Container(
                                content=ft.Text(shift, size=10, weight=ft.FontWeight.BOLD, color=ft.Colors.INDIGO_700 if not is_dark else ft.Colors.INDIGO_300),
                                padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                                border_radius=4,
                                bgcolor=colors["surface_alt"],
                            ),
                        ],
                        spacing=6,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    ft.Row(
                        controls=[
                            ft.Icon(ft.Icons.PHONE_ROUNDED, size=14, color=colors["text_muted"]),
                            ft.Text(f"Phone: {w['phone']}", size=11, color=colors["text"]),
                        ],
                        spacing=6,
                    ),
                    ft.Row(
                        controls=[
                            ft.Icon(ft.Icons.EMAIL_ROUNDED, size=14, color=colors["text_muted"]),
                            ft.Text(f"Email: {w['email']}", size=11, color=colors["text"]),
                        ],
                        spacing=6,
                    ),
                    ft.Row(
                        controls=[
                            ft.Icon(ft.Icons.LOCATION_ON_ROUNDED, size=14, color=colors["text_muted"]),
                            ft.Text(f"Address: {w.get('address') or '—'}", size=11, color=colors["text"]),
                        ],
                        spacing=6,
                    ),
                    ft.Row(
                        controls=[
                            ft.Icon(ft.Icons.TASK_ALT_ROUNDED, size=14, color=ft.Colors.GREEN_600),
                            ft.Text(f"Grievances Handled: {w['resolved_complaints']} Resolved (100% SLA)", size=11, weight=ft.FontWeight.W_500, color=colors["text"]),
                        ],
                        spacing=6,
                    ),
                    ft.Divider(height=1, color=colors["border"]),
                    ft.Row(
                        controls=card_actions,
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        spacing=4,
                        wrap=True,
                    ),
                ],
                spacing=8,
            )

            w_card = ft.Container(
                content=card_inner,
                padding=18,
                border_radius=12,
                bgcolor=colors["surface"],
                border=ft.Border.all(1, colors["border"]),
                width=390,
            )

            self._apply_card_hover(w_card, is_dark, hover_scale=1.015, accent_glow=ft.Colors.INDIGO_500)
            warden_cards.append(w_card)

        cards_wrap = ft.Row(
            controls=warden_cards if warden_cards else [ft.Text("No wardens registered yet.", size=12, color=colors["text_muted"])],
            wrap=True,
            spacing=16,
        )

        return ft.Column(
            controls=[
                stats_bar,
                ft.Text("Supervise hostel wardens, assign duty shifts, monitor resolution response, and control access permissions.", size=12, color=colors["text_muted"]),
                cards_wrap,
            ],
            spacing=14,
        )

    def _build_guards_section(self, colors: dict, guards: list, is_dark: bool) -> ft.Control:
        active_count = sum(1 for g in guards if g["is_active"])

        # Security Guards Overview Bar
        stats_bar = ft.Container(
            content=ft.ResponsiveRow(
                controls=[
                    ft.Container(
                        content=ft.Row(
                            controls=[
                                ft.Icon(ft.Icons.SECURITY_ROUNDED, color=ft.Colors.BLUE_GREY_700, size=20),
                                ft.Text(f"Total Security Guards: {len(guards)}", size=13, weight=ft.FontWeight.BOLD, color=colors["text"]),
                                ft.Container(
                                    content=ft.Text(f"{active_count} On Duty", size=11, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_700 if not is_dark else ft.Colors.GREEN_300),
                                    padding=ft.Padding.symmetric(horizontal=8, vertical=2),
                                    border_radius=6,
                                    bgcolor=ft.Colors.GREEN_100 if not is_dark else ft.Colors.with_opacity(0.2, ft.Colors.GREEN_500),
                                ),
                            ],
                            spacing=8,
                            vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        ),
                        col={"xs": 12, "md": 8},
                    ),
                    ft.Container(
                        content=ft.FilledButton(
                            content=ft.Row(
                                controls=[
                                    ft.Icon(ft.Icons.PERSON_ADD_ROUNDED, size=15, color=ft.Colors.WHITE),
                                    ft.Text("Register New Guard", size=12, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                                ],
                                spacing=6,
                                tight=True,
                            ),
                            bgcolor=ft.Colors.INDIGO_600,
                            on_click=lambda _: self._open_add_guard_dialog(colors),
                        ),
                        alignment=ft.Alignment.CENTER_RIGHT,
                        col={"xs": 12, "md": 4},
                    ),
                ],
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            padding=ft.Padding.symmetric(horizontal=16, vertical=12),
            border_radius=10,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, colors["border"]),
        )

        guard_cards = []
        for g in guards:
            is_active = g["is_active"]
            initials = "".join([part[0] for part in g["full_name"].split()[:2]]).upper() or "GD"
            shift = g.get("duty_shift") or "Day Shift (Gate 1)"

            card_actions = [
                ft.OutlinedButton(
                    content=ft.Text("Edit", size=11),
                    on_click=lambda _, gd=g: self._open_edit_guard_dialog(gd, colors),
                    style=ft.ButtonStyle(
                        shape=ft.RoundedRectangleBorder(radius=6),
                        padding=ft.Padding.symmetric(horizontal=8, vertical=4),
                    ),
                ),
                ft.OutlinedButton(
                    content=ft.Text("Suspend" if is_active else "Activate", size=11),
                    on_click=lambda _, uid=g["id"], act=is_active: self._toggle_guard(uid, not act, colors),
                    style=ft.ButtonStyle(
                        color=ft.Colors.RED_600 if is_active else ft.Colors.GREEN_600,
                        shape=ft.RoundedRectangleBorder(radius=6),
                        padding=ft.Padding.symmetric(horizontal=8, vertical=4),
                    ),
                ),
            ]

            if not is_active:
                card_actions.append(
                    ft.OutlinedButton(
                        content=ft.Row(
                            controls=[
                                ft.Icon(ft.Icons.DELETE_FOREVER_ROUNDED, size=13, color=ft.Colors.RED_600),
                                ft.Text("Delete", size=11, color=ft.Colors.RED_600, weight=ft.FontWeight.BOLD),
                            ],
                            spacing=3,
                            tight=True,
                        ),
                        on_click=lambda _, gd=g: self._confirm_delete_guard_dialog(gd, colors),
                        style=ft.ButtonStyle(
                            shape=ft.RoundedRectangleBorder(radius=6),
                            padding=ft.Padding.symmetric(horizontal=8, vertical=4),
                            side=ft.BorderSide(1, ft.Colors.RED_300),
                        ),
                    )
                )

            card_actions.append(
                ft.OutlinedButton(
                    content=ft.Text("Reset Pwd", size=11),
                    on_click=lambda _, uid=g["id"], un=g["username"]: self._open_reset_guard_password_dialog(uid, un, colors),
                    style=ft.ButtonStyle(
                        shape=ft.RoundedRectangleBorder(radius=6),
                        padding=ft.Padding.symmetric(horizontal=8, vertical=4),
                    ),
                )
            )

            card_inner = ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Container(
                                content=ft.Text(initials, size=15, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                                width=44,
                                height=44,
                                border_radius=22,
                                bgcolor=ft.Colors.BLUE_GREY_700 if is_active else ft.Colors.GREY_500,
                                alignment=ft.Alignment.CENTER,
                            ),
                            ft.Column(
                                controls=[
                                    ft.Text(g["full_name"], size=14, weight=ft.FontWeight.BOLD, color=colors["text"]),
                                    ft.Text(f"Username: {g['username']}", size=11, color=colors["text_muted"]),
                                ],
                                spacing=1,
                                expand=True,
                            ),
                            ft.Container(
                                content=ft.Text("ACTIVE" if is_active else "SUSPENDED", size=9, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_700 if is_active else ft.Colors.RED_600),
                                padding=ft.Padding.symmetric(horizontal=8, vertical=3),
                                border_radius=6,
                                bgcolor=ft.Colors.GREEN_100 if is_active else ft.Colors.RED_100,
                            ),
                        ],
                        spacing=12,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    ft.Divider(height=1, color=colors["border"]),
                    ft.Row(
                        controls=[
                            ft.Icon(ft.Icons.SCHEDULE_ROUNDED, size=14, color=ft.Colors.AMBER_700),
                            ft.Text("Gate / Duty Shift:", size=11, weight=ft.FontWeight.BOLD, color=colors["text_muted"]),
                            ft.Container(
                                content=ft.Text(shift, size=10, weight=ft.FontWeight.BOLD, color=ft.Colors.AMBER_800 if not is_dark else ft.Colors.AMBER_300),
                                padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                                border_radius=4,
                                bgcolor=colors["surface_alt"],
                            ),
                        ],
                        spacing=6,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    ft.Row(
                        controls=[
                            ft.Icon(ft.Icons.PHONE_ROUNDED, size=14, color=colors["text_muted"]),
                            ft.Text(f"Phone: {g['phone']}", size=11, color=colors["text"]),
                        ],
                        spacing=6,
                    ),
                    ft.Row(
                        controls=[
                            ft.Icon(ft.Icons.LOCATION_ON_ROUNDED, size=14, color=colors["text_muted"]),
                            ft.Text(f"Assigned Checkpost: {g.get('address') or 'Main Gate Checkpost'}", size=11, color=colors["text"]),
                        ],
                        spacing=6,
                    ),
                    ft.Row(
                        controls=[
                            ft.Icon(ft.Icons.BADGE_ROUNDED, size=14, color=ft.Colors.INDIGO_600),
                            ft.Text(f"Visitor Passes Recorded: {g['visitor_passes']} (Gate Verified)", size=11, weight=ft.FontWeight.W_500, color=colors["text"]),
                        ],
                        spacing=6,
                    ),
                    ft.Divider(height=1, color=colors["border"]),
                    ft.Row(
                        controls=card_actions,
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        spacing=4,
                        wrap=True,
                    ),
                ],
                spacing=8,
            )

            g_card = ft.Container(
                content=card_inner,
                padding=18,
                border_radius=12,
                bgcolor=colors["surface"],
                border=ft.Border.all(1, colors["border"]),
                width=390,
            )

            self._apply_card_hover(g_card, is_dark, hover_scale=1.015, accent_glow=ft.Colors.BLUE_GREY_500)
            guard_cards.append(g_card)

        cards_wrap = ft.Row(
            controls=guard_cards if guard_cards else [ft.Text("No security guards registered yet.", size=12, color=colors["text_muted"])],
            wrap=True,
            spacing=16,
        )

        return ft.Column(
            controls=[
                stats_bar,
                ft.Text("Manage perimeter security guards, gate shifts, checkpost allocations, and biometric credentials.", size=12, color=colors["text_muted"]),
                cards_wrap,
            ],
            spacing=14,
        )

    # ── Tab 1: Financials & Expenses (Interactive Ledger & Filters) ───────────
    def _build_financials_tab(self, colors: dict) -> ft.Control:
        is_dark = self.app_page.theme_mode == ft.ThemeMode.DARK
        m = self.metrics
        breakdown = m.get("category_breakdown", [])

        # Expenditure Breakdown progress bars
        cat_controls = []
        for cat in breakdown:
            cat_controls.append(
                ft.Container(
                    content=ft.Column(
                        controls=[
                            ft.Row(
                                controls=[
                                    ft.Text(cat["category"], size=10.5, weight=ft.FontWeight.W_500, color=colors["text"]),
                                    ft.Container(expand=True),
                                    ft.Text(f"₹{cat['amount']:,.0f} ({cat['percent']}%)", size=10.5, weight=ft.FontWeight.BOLD, color=colors["text"]),
                                ],
                            ),
                            ft.ProgressBar(
                                value=cat["percent"] / 100.0,
                                color=ft.Colors.INDIGO_500,
                                bgcolor=colors["surface_alt"],
                                height=4,
                                border_radius=2,
                            ),
                        ],
                        spacing=2,
                    ),
                    padding=ft.Padding.only(bottom=1),
                )
            )

        cat_card = ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Icon(ft.Icons.PIE_CHART_ROUNDED, size=15, color=ft.Colors.INDIGO_600),
                            ft.Text("Expenditure Distribution by Head", size=12, weight=ft.FontWeight.BOLD, color=colors["text"]),
                        ],
                        spacing=6,
                    ),
                    ft.Divider(height=1, color=colors["border"]),
                    ft.Column(
                        controls=cat_controls if cat_controls else [ft.Text("No expenses recorded yet.", size=10.5, color=colors["text_muted"])],
                        spacing=4,
                    ),
                ],
                spacing=5,
            ),
            padding=ft.Padding.symmetric(horizontal=12, vertical=8),
            border_radius=10,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, colors["border"]),
            col={"xs": 12, "md": 6},
        )
        self._apply_card_hover(cat_card, is_dark, hover_scale=1.01)

        # Net Profit Card
        net_card = ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Row([
                                ft.Icon(ft.Icons.SAVINGS_ROUNDED, size=15, color=ft.Colors.GREEN_600),
                                ft.Text("Net Operating Cash Flow", size=12, weight=ft.FontWeight.BOLD, color=colors["text"]),
                            ], spacing=6),
                            ft.Container(expand=True),
                            ft.FilledButton(
                                content=ft.Row([
                                    ft.Icon(ft.Icons.PAYMENTS_ROUNDED, size=12, color=ft.Colors.WHITE),
                                    ft.Text("Open Fee Management", size=10, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                                ], spacing=4, tight=True),
                                bgcolor=ft.Colors.GREEN_600,
                                on_click=lambda _: self.on_navigate("Fees") if self.on_navigate else None,
                                style=ft.ButtonStyle(
                                    shape=ft.RoundedRectangleBorder(radius=6),
                                    padding=ft.Padding.symmetric(horizontal=8, vertical=4),
                                ),
                            ),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    ft.Divider(height=1, color=colors["border"]),
                    ft.Row(
                        controls=[
                            ft.Text("Gross Revenue:", size=11, color=colors["text_muted"]),
                            ft.Text(f"₹{m.get('total_revenue', 0.0):,.0f}", size=11.5, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_600),
                            ft.Container(expand=True),
                            ft.Text("Less Operating Costs:", size=11, color=colors["text_muted"]),
                            ft.Text(f"- ₹{m.get('total_expenses', 0.0):,.0f}", size=11.5, weight=ft.FontWeight.BOLD, color=ft.Colors.RED_500),
                        ],
                    ),
                    ft.Divider(height=1, color=colors["border"]),
                    ft.Row(
                        controls=[
                            ft.Text("Net Operating Profit:", size=11.5, weight=ft.FontWeight.BOLD, color=colors["text"]),
                            ft.Text(f"₹{m.get('net_profit', 0.0):,.0f}", size=13.5, weight=ft.FontWeight.BOLD, color=ft.Colors.INDIGO_600),
                            ft.Container(expand=True),
                            ft.Text("Operating Margin:", size=10.5, color=colors["text_muted"]),
                            ft.Container(
                                content=ft.Text(f"+{m.get('profit_margin_pct', 0.0)}%", size=10.5, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_700 if not is_dark else ft.Colors.GREEN_300),
                                padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                                border_radius=4,
                                bgcolor=ft.Colors.GREEN_100 if not is_dark else ft.Colors.with_opacity(0.2, ft.Colors.GREEN_500),
                            ),
                        ],
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    ft.ProgressBar(
                        value=min(max(m.get('profit_margin_pct', 0.0) / 100.0, 0.0), 1.0),
                        color=ft.Colors.GREEN_600,
                        bgcolor=colors["surface_alt"],
                        height=4,
                        border_radius=2,
                    ),
                ],
                spacing=5,
            ),
            padding=ft.Padding.symmetric(horizontal=12, vertical=8),
            border_radius=10,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, colors["border"]),
            col={"xs": 12, "md": 6},
        )
        self._apply_card_hover(net_card, is_dark, hover_scale=1.01)

        top_financials = ft.ResponsiveRow(
            controls=[cat_card, net_card],
            spacing=8,
            run_spacing=8,
        )

        # ── Interactive Filter Controls for Expenses ──
        all_expenses = get_hostel_expenses(actor=self.user)

        def _matches_category(filter_key: str, item_category: str) -> bool:
            if filter_key == "All":
                return True
            fk = filter_key.strip().lower()
            ic = item_category.strip().lower()
            if fk == ic or fk in ic or ic in fk:
                return True
            words = [w for w in fk.replace("&", " ").split() if len(w) > 2]
            return any(w in ic for w in words)

        # Filter by Category & Search Query
        filtered_expenses = []
        for exp in all_expenses:
            matches_cat = _matches_category(self.selected_expense_category, exp["category"])
            query = self.expense_search_query.strip().lower()
            matches_search = (not query) or (
                query in exp["title"].lower() or
                query in exp["paid_to"].lower() or
                query in exp["category"].lower() or
                query in exp["expense_date"].lower() or
                query in exp["payment_mode"].lower()
            )
            if matches_cat and matches_search:
                filtered_expenses.append(exp)

        # Interactive Category Filter Chips with live counts
        known_chips = [
            ("All", "All"),
            ("Mess", "Mess"),
            ("Electricity", "Electricity"),
            ("Staff Salaries", "Staff Salaries"),
            ("Maintenance", "Maintenance"),
            ("Internet", "Internet"),
            ("Security", "Security"),
            ("Miscellaneous", "Misc"),
        ]

        # Dynamically discover any custom categories recorded by owner
        known_keys = [k[0] for k in known_chips]
        for exp in all_expenses:
            cat_name = exp.get("category", "").strip()
            if cat_name and not any(_matches_category(k, cat_name) for k in known_keys):
                known_chips.append((cat_name, cat_name))
                known_keys.append(cat_name)

        cat_chips = []
        for cat_key, cat_label in known_chips:
            is_chip_selected = (self.selected_expense_category == cat_key) or (
                self.selected_expense_category != "All" and _matches_category(self.selected_expense_category, cat_key)
            )
            # Count items under this category
            count = sum(1 for exp in all_expenses if _matches_category(cat_key, exp.get("category", "")))
            badge_text = f"{cat_label} ({count})" if cat_key != "All" else f"All ({len(all_expenses)})"

            chip = ft.Container(
                content=ft.Text(
                    badge_text,
                    size=10,
                    weight=ft.FontWeight.BOLD if is_chip_selected else ft.FontWeight.NORMAL,
                    color=ft.Colors.WHITE if is_chip_selected else colors["text_muted"],
                ),
                padding=ft.Padding.symmetric(horizontal=9, vertical=4),
                border_radius=6,
                bgcolor=ft.Colors.INDIGO_600 if is_chip_selected else colors["surface_alt"],
                border=ft.Border.all(1, ft.Colors.INDIGO_500 if is_chip_selected else colors["border"]),
                on_click=lambda _, c=cat_key: self._filter_expense_category(c, colors),
                ink=True,
                animate=ft.Animation(140, ft.AnimationCurve.EASE_OUT),
                tooltip=f"Filter expenses by {cat_label}",
            )
            cat_chips.append(chip)

        # Responsive Expenses Table
        exp_columns = [
            {"title": "DATE", "weight": 11},
            {"title": "CATEGORY", "weight": 14},
            {"title": "DESCRIPTION / VENDOR", "weight": 24},
            {"title": "AMOUNT", "weight": 13, "alignment": ft.Alignment.CENTER_RIGHT},
            {"title": "PAYMENT MODE", "weight": 14},
            {"title": "ACTION", "weight": 8, "alignment": ft.Alignment.CENTER},
        ]
        exp_rows = []
        for exp in filtered_expenses:
            exp_rows.append([
                ft.Text(exp["expense_date"], size=10.5, color=colors["text"]),
                ft.Container(
                    content=ft.Text(exp["category"], size=9, weight=ft.FontWeight.BOLD, color=ft.Colors.INDIGO_700 if not is_dark else ft.Colors.INDIGO_300),
                    padding=ft.Padding.symmetric(horizontal=5, vertical=1),
                    border_radius=4,
                    bgcolor=colors["surface_alt"],
                ),
                ft.Column(
                    controls=[
                        ft.Text(exp["title"], size=11, weight=ft.FontWeight.BOLD, color=colors["text"], no_wrap=True, overflow=ft.TextOverflow.ELLIPSIS),
                        ft.Text(f"Paid to: {exp['paid_to']}", size=9.5, color=colors["text_muted"], no_wrap=True, overflow=ft.TextOverflow.ELLIPSIS),
                    ],
                    spacing=0,
                ),
                ft.Text(f"₹{exp['amount']:,.0f}", size=11, weight=ft.FontWeight.BOLD, color=colors["text"]),
                ft.Text(exp["payment_mode"], size=10, color=colors["text_muted"]),
                ft.IconButton(
                    icon=ft.Icons.DELETE_OUTLINE_ROUNDED,
                    icon_size=15,
                    icon_color=ft.Colors.RED_500,
                    tooltip="Delete Expense",
                    on_click=lambda _, e_item=exp: self._confirm_delete_expense_dialog(e_item, colors),
                ),
            ])

        filtered_sum = sum(e["amount"] for e in filtered_expenses)
        table_widget = build_responsive_table(
            columns=exp_columns,
            rows=exp_rows,
            colors=colors,
            empty_message="No matching operational expenses found.",
        )

        table_header = ft.Row(
            controls=[
                ft.Row(
                    controls=[
                        ft.Icon(ft.Icons.RECEIPT_ROUNDED, size=15, color=ft.Colors.INDIGO_600),
                        ft.Text("Hostel Operational Expenses Ledger", size=12.5, weight=ft.FontWeight.BOLD, color=colors["text"]),
                        ft.Container(
                            content=ft.Text(f"Showing {len(filtered_expenses)} items • Total: ₹{filtered_sum:,.0f}", size=10, weight=ft.FontWeight.BOLD, color=colors["text_muted"]),
                            padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                            border_radius=4,
                            bgcolor=colors["surface_alt"],
                        ),
                    ],
                    spacing=6,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                ft.Container(expand=True),
                ft.OutlinedButton(
                    content=ft.Row([ft.Icon(ft.Icons.TRENDING_UP_ROUNDED, size=13), ft.Text("Forecast & P&L", size=10.5)], spacing=4, tight=True),
                    on_click=lambda _: self._open_owner_forecast_pnl_dialog(colors),
                    style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=6), padding=ft.Padding.symmetric(horizontal=8, vertical=5)),
                ),
                ft.OutlinedButton(
                    content=ft.Row([ft.Icon(ft.Icons.PIE_CHART_OUTLINE_ROUNDED, size=13), ft.Text("Budget vs Actual", size=10.5)], spacing=4, tight=True),
                    on_click=lambda _: self._open_owner_budget_vs_actual_dialog(colors),
                    style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=6), padding=ft.Padding.symmetric(horizontal=8, vertical=5)),
                ),
                ft.OutlinedButton(
                    content=ft.Row([ft.Icon(ft.Icons.WARNING_AMBER_ROUNDED, size=13, color=ft.Colors.AMBER_700), ft.Text("Smart Alerts", size=10.5)], spacing=4, tight=True),
                    on_click=lambda _: self._open_owner_smart_alerts_dialog(colors),
                    style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=6), padding=ft.Padding.symmetric(horizontal=8, vertical=5)),
                ),
                ft.OutlinedButton(
                    content=ft.Row([ft.Icon(ft.Icons.ACCOUNT_BALANCE_ROUNDED, size=13), ft.Text("Recon & Refunds", size=10.5)], spacing=4, tight=True),
                    on_click=lambda _: self._open_owner_recon_refunds_dialog(colors),
                    style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=6), padding=ft.Padding.symmetric(horizontal=8, vertical=5)),
                ),
                ft.FilledButton(
                    content=ft.Row(
                        controls=[
                            ft.Icon(ft.Icons.ADD_ROUNDED, size=13, color=ft.Colors.WHITE),
                            ft.Text("Record Expense", size=11, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                        ],
                        spacing=4,
                        tight=True,
                    ),
                    bgcolor=ft.Colors.INDIGO_600,
                    on_click=lambda _: self._open_add_expense_dialog(colors),
                    style=ft.ButtonStyle(
                        shape=ft.RoundedRectangleBorder(radius=6),
                        padding=ft.Padding.symmetric(horizontal=10, vertical=5),
                    ),
                ),
            ],
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

        chips_row = ft.Row(
            controls=cat_chips,
            spacing=6,
            scroll=ft.ScrollMode.AUTO,
        )

        table_card = ft.Container(
            content=ft.Column(
                controls=[
                    table_header,
                    ft.Divider(height=1, color=colors["border"]),
                    chips_row,
                    ft.Container(
                        content=table_widget,
                        expand=True,
                    ),
                ],
                spacing=6,
                expand=True,
            ),
            padding=ft.Padding.symmetric(horizontal=12, vertical=8),
            border_radius=10,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, colors["border"]),
            expand=True,
        )
        self._apply_card_hover(table_card, is_dark, hover_scale=1.005)

        return ft.Column(
            controls=[top_financials, table_card],
            spacing=8,
            expand=True,
        )

    def _filter_expense_category(self, cat: str, colors: dict):
        self.selected_expense_category = cat
        if self.mode == "financial":
            self._render_view()
        else:
            self._render_active_tab(colors)
            self.app_page.update()

    def _on_expense_search_change(self, query: str, colors: dict):
        self.expense_search_query = query
        if self.mode == "financial":
            self._render_view()
        else:
            self._render_active_tab(colors)
            self.app_page.update()

    # ── Tab 2: Facility, Bed Valuation & Maintenance ───────────────────────────
    def _build_facility_tab(self, colors: dict) -> ft.Control:
        is_dark = self.app_page.theme_mode == ft.ThemeMode.DARK
        m = self.metrics
        tasks = get_facility_maintenance_tasks(actor=self.user)

        open_tasks = [t for t in tasks if t["status"] in ("Scheduled", "In Progress")]
        completed_tasks = [t for t in tasks if t["status"] == "Completed"]
        total_maint_cost = sum(t["estimated_cost"] for t in tasks)

        # ── 1. Top Facility Executive KPI Cards ──
        bg_green = ft.Colors.GREEN_50 if not is_dark else ft.Colors.with_opacity(0.15, ft.Colors.GREEN_500)
        bg_indigo = ft.Colors.INDIGO_50 if not is_dark else ft.Colors.with_opacity(0.15, ft.Colors.INDIGO_500)
        bg_amber = ft.Colors.AMBER_50 if not is_dark else ft.Colors.with_opacity(0.15, ft.Colors.AMBER_500)
        bg_purple = ft.Colors.PURPLE_50 if not is_dark else ft.Colors.with_opacity(0.15, ft.Colors.PURPLE_500)

        def _make_metric_box(title, val, subtext, icon, col, bg_tint):
            box = ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Row(
                            controls=[
                                ft.Text(title.upper(), size=10, weight=ft.FontWeight.BOLD, color=colors["text_muted"], expand=True),
                                ft.Container(
                                    content=ft.Icon(icon, size=14, color=col),
                                    width=26,
                                    height=26,
                                    border_radius=6,
                                    bgcolor=bg_tint,
                                    alignment=ft.Alignment.CENTER,
                                ),
                            ],
                            vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        ),
                        ft.Text(val, size=15, weight=ft.FontWeight.BOLD, color=colors["text"], no_wrap=True),
                        ft.Text(subtext, size=9, color=col, weight=ft.FontWeight.W_500, no_wrap=True, overflow=ft.TextOverflow.ELLIPSIS),
                    ],
                    spacing=4,
                ),
                padding=14,
                border_radius=12,
                bgcolor=colors["surface"],
                border=ft.Border.all(1, colors["border"]),
                col={"xs": 12, "sm": 6, "md": 3},
            )
            self._apply_card_hover(box, is_dark, hover_scale=1.02, accent_glow=col)
            return box

        box1 = _make_metric_box(
            "Infrastructure Health",
            "96.8%",
            "✔ 0 Critical System Outages",
            ft.Icons.HEALTH_AND_SAFETY_ROUNDED,
            ft.Colors.GREEN_600,
            bg_green,
        )
        box2 = _make_metric_box(
            "Monthly Run-Rate Yield",
            f"₹{m.get('current_monthly_run_rate', 0.0):,.0f} / mo",
            f"{m.get('occupied_beds', 0)} of {m.get('total_beds', 0)} Beds Allocated",
            ft.Icons.MONETIZATION_ON_ROUNDED,
            ft.Colors.INDIGO_600,
            bg_indigo,
        )
        box3 = _make_metric_box(
            "Active Work Orders",
            f"{len(open_tasks)} Open",
            f"{len(completed_tasks)} Completed this month",
            ft.Icons.ENGINEERING_ROUNDED,
            ft.Colors.AMBER_600,
            bg_amber,
        )
        box4 = _make_metric_box(
            "Maintenance Outlay",
            f"₹{total_maint_cost:,.0f}",
            "Across all facility repair heads",
            ft.Icons.RECEIPT_ROUNDED,
            ft.Colors.PURPLE_600,
            bg_purple,
        )

        kpi_row = ft.ResponsiveRow(controls=[box1, box2, box3, box4], spacing=14, run_spacing=14)

        # ── 2. Work Orders & Repair Ledger ──
        filtered_tasks = []
        for t in tasks:
            if self.selected_maintenance_filter == "All":
                filtered_tasks.append(t)
            elif self.selected_maintenance_filter == "Open / Scheduled" and t["status"] in ("Scheduled", "In Progress"):
                filtered_tasks.append(t)
            elif self.selected_maintenance_filter.lower() in t["status"].lower():
                filtered_tasks.append(t)

        filter_keys = ["All", "Open / Scheduled", "In Progress", "Completed"]
        chips = []
        for fk in filter_keys:
            is_sel = (self.selected_maintenance_filter == fk)
            count = len(tasks) if fk == "All" else (
                len(open_tasks) if fk == "Open / Scheduled" else sum(1 for t in tasks if fk.lower() in t["status"].lower())
            )
            chip = ft.Container(
                content=ft.Text(f"{fk} ({count})", size=11, weight=ft.FontWeight.BOLD if is_sel else ft.FontWeight.NORMAL, color=ft.Colors.WHITE if is_sel else colors["text_muted"]),
                padding=ft.Padding.symmetric(horizontal=12, vertical=7),
                border_radius=8,
                bgcolor=ft.Colors.INDIGO_600 if is_sel else colors["surface_alt"],
                border=ft.Border.all(1, ft.Colors.INDIGO_500 if is_sel else colors["border"]),
                on_click=lambda _, f=fk: self._filter_maintenance_status(f, colors),
                ink=True,
            )
            chips.append(chip)

        task_header_row = ft.ResponsiveRow(
            controls=[
                ft.Container(
                    content=ft.Row(controls=chips, spacing=8, wrap=True),
                    col={"xs": 12, "md": 8},
                ),
                ft.Container(
                    content=ft.FilledButton(
                        content=ft.Row(
                            controls=[
                                ft.Icon(ft.Icons.ADD_TASK_ROUNDED, size=15, color=ft.Colors.WHITE),
                                ft.Text("Log Maintenance Task", size=12, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                            ],
                            spacing=6,
                            tight=True,
                        ),
                        bgcolor=ft.Colors.INDIGO_600,
                        on_click=lambda _: self._open_add_maintenance_dialog(colors),
                        style=ft.ButtonStyle(
                            shape=ft.RoundedRectangleBorder(radius=8),
                            padding=ft.Padding.symmetric(horizontal=16, vertical=10),
                        ),
                    ),
                    alignment=ft.Alignment.CENTER_RIGHT,
                    col={"xs": 12, "md": 4},
                ),
            ],
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

        task_columns = [
            {"title": "TICKET ID", "weight": 11},
            {"title": "FACILITY / LOCATION", "weight": 18},
            {"title": "ISSUE DESCRIPTION", "weight": 25},
            {"title": "CATEGORY", "weight": 14},
            {"title": "PRIORITY", "weight": 10},
            {"title": "ASSIGNED VENDOR", "weight": 14},
            {"title": "EST. COST", "weight": 10, "alignment": ft.Alignment.CENTER_RIGHT},
            {"title": "STATUS", "weight": 12, "alignment": ft.Alignment.CENTER},
            {"title": "ACTION", "weight": 8, "alignment": ft.Alignment.CENTER},
        ]
        task_rows = []
        for t in filtered_tasks:
            status_str = t["status"]
            status_col = ft.Colors.GREEN_600 if status_str == "Completed" else (ft.Colors.AMBER_600 if status_str == "In Progress" else ft.Colors.BLUE_600)
            prio_str = t["priority"]
            prio_col = ft.Colors.RED_500 if prio_str in ("Urgent", "Emergency", "High") else (ft.Colors.AMBER_500 if prio_str == "Medium" else ft.Colors.BLUE_500)

            status_badge = ft.Container(
                content=ft.Text(status_str, size=10, weight=ft.FontWeight.BOLD, color=status_col),
                padding=ft.Padding.symmetric(horizontal=8, vertical=3),
                border_radius=10,
                bgcolor=ft.Colors.with_opacity(0.12, status_col),
            )
            prio_badge = ft.Container(
                content=ft.Text(prio_str, size=10, weight=ft.FontWeight.BOLD, color=prio_col),
                padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                border_radius=6,
                bgcolor=ft.Colors.with_opacity(0.12, prio_col),
            )

            task_rows.append([
                ft.Text(t["ticket_id"], size=12, weight=ft.FontWeight.BOLD, color=ft.Colors.INDIGO_500),
                ft.Text(t["facility_name"], size=12, weight=ft.FontWeight.BOLD, color=colors["text"]),
                ft.Column(
                    controls=[
                        ft.Text(t["issue_description"], size=12, color=colors["text"]),
                        ft.Text(f"Target: {t['target_date']}", size=10, color=colors["text_muted"]),
                    ],
                    spacing=2,
                ),
                ft.Container(
                    content=ft.Text(t["category"], size=10, weight=ft.FontWeight.W_500, color=colors["text"]),
                    padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                    border_radius=4,
                    bgcolor=colors["surface_alt"],
                ),
                prio_badge,
                ft.Text(t["assigned_vendor"], size=11, color=colors["text"]),
                ft.Text(f"₹{t['estimated_cost']:,.0f}", size=12, weight=ft.FontWeight.BOLD, color=colors["text"]),
                status_badge,
                ft.IconButton(
                    icon=ft.Icons.TUNE_ROUNDED,
                    icon_size=16,
                    icon_color=ft.Colors.INDIGO_500,
                    tooltip="Update Work Order Status",
                    on_click=lambda _, tk=t: self._open_update_maintenance_dialog(tk, colors),
                ),
            ])

        task_table = build_responsive_table(
            columns=task_columns,
            rows=task_rows,
            colors=colors,
            empty_message="No maintenance work orders found for this filter.",
        )

        work_order_card = ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Icon(ft.Icons.BUILD_ROUNDED, size=18, color=ft.Colors.INDIGO_600),
                            ft.Text("Active Infrastructure Work Orders & Repair Ledger", size=14, weight=ft.FontWeight.BOLD, color=colors["text"]),
                            ft.Container(expand=True),
                            ft.Text(f"Showing {len(filtered_tasks)} Tasks", size=11, weight=ft.FontWeight.BOLD, color=colors["text_muted"]),
                        ],
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    ft.Divider(height=1, color=colors["border"]),
                    task_header_row,
                    ft.Container(height=4),
                    task_table,
                ],
                spacing=12,
            ),
            padding=18,
            border_radius=12,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, colors["border"]),
        )
        self._apply_card_hover(work_order_card, is_dark, hover_scale=1.005)

        # ── 3. Preventive Maintenance Checklist & Assets ──
        assets = [
            ("Solar Water Heating & Geysers", "Floors 1 & 2 Active", "Operational", ft.Colors.GREEN_600, ft.Icons.WB_SUNNY_ROUNDED, "Serviced: 22 Oct · Next: 20 Nov"),
            ("High-Speed Fiber Leased Line", "500 Mbps Dual Failover", "99.9% Uptime", ft.Colors.GREEN_600, ft.Icons.WIFI_ROUNDED, "Active · Mesh Routers Healthy"),
            ("Commercial RO Drinking Plant", "500 LPH Capacity", "TDS 85 Pure", ft.Colors.GREEN_600, ft.Icons.WATER_DROP_ROUNDED, "Filters Replaced: 18 Oct"),
            ("Fire & Campus Safety Extinguishers", "Corridors & Mess Hall", "Certified", ft.Colors.BLUE_600, ft.Icons.FIRE_EXTINGUISHER_ROUNDED, "Hydrostatic Audit Passed"),
        ]
        asset_cards = []
        for name, sub, st, st_col, icon, audit_note in assets:
            c = ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Row(
                            controls=[
                                ft.Container(
                                    content=ft.Icon(icon, size=15, color=st_col),
                                    width=26,
                                    height=26,
                                    border_radius=6,
                                    bgcolor=ft.Colors.with_opacity(0.12, st_col),
                                    alignment=ft.Alignment.CENTER,
                                ),
                                ft.Container(
                                    content=ft.Text(st, size=8.5, weight=ft.FontWeight.BOLD, color=st_col),
                                    padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                                    border_radius=6,
                                    bgcolor=ft.Colors.with_opacity(0.12, st_col),
                                ),
                            ],
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                            vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        ),
                        ft.Column(
                            controls=[
                                ft.Text(name, size=10.5, weight=ft.FontWeight.BOLD, color=colors["text"], no_wrap=True, overflow=ft.TextOverflow.ELLIPSIS),
                                ft.Text(sub, size=9, color=colors["text_muted"], no_wrap=True, overflow=ft.TextOverflow.ELLIPSIS),
                            ],
                            spacing=1,
                        ),
                        ft.Divider(height=1, color=colors["border"]),
                        ft.Text(audit_note, size=8.5, color=colors["text_muted"], no_wrap=True, overflow=ft.TextOverflow.ELLIPSIS),
                    ],
                    spacing=5,
                ),
                padding=10,
                border_radius=8,
                bgcolor=colors["surface"],
                border=ft.Border.all(1, colors["border"]),
                col={"xs": 12, "sm": 6, "md": 3},
            )
            self._apply_card_hover(c, is_dark, hover_scale=1.02, accent_glow=st_col)
            asset_cards.append(c)

        preventive_section = ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Icon(ft.Icons.VERIFIED_ROUNDED, size=18, color=ft.Colors.INDIGO_600),
                        ft.Text("Preventive Maintenance & Core Infrastructure Health", size=13, weight=ft.FontWeight.BOLD, color=colors["text"]),
                    ],
                    spacing=8,
                ),
                ft.ResponsiveRow(controls=asset_cards, spacing=12, run_spacing=12),
            ],
            spacing=8,
        )

        return ft.Column(
            controls=[
                kpi_row,
                preventive_section,
                work_order_card,
            ],
            spacing=16,
        )

    def _open_room_inspection_dialog(self, room_info, monthly_rate: float, rtype: str, colors: dict):
        rid = room_info[0]
        rnum = str(room_info[1])
        floor = room_info[2]
        cap = int(room_info[3] or 1)
        occ_b = int(room_info[4] or 0)
        avail_b = int(room_info[5] or max(0, cap - occ_b))

        from database import get_connection
        conn = get_connection()
        try:
            alloc_rows = conn.execute("""
                SELECT a.bed_number, s.name, s.student_id, s.phone, s.course, a.allocated_at
                FROM room_allocations a
                JOIN students s ON a.student_id = s.id
                WHERE a.room_id = ? AND a.vacated_at IS NULL
                ORDER BY a.bed_number ASC
            """, (rid,)).fetchall()
        finally:
            conn.close()

        alloc_by_bed = {row[0]: row for row in alloc_rows}

        bed_widgets = []
        for bed_idx in range(1, cap + 1):
            if bed_idx in alloc_by_bed:
                b_row = alloc_by_bed[bed_idx]
                sname, sid, sphone, scourse = b_row[1], b_row[2], b_row[3], b_row[4]
                bed_tile = ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Container(
                                content=ft.Icon(ft.Icons.BED_ROUNDED, size=18, color=ft.Colors.INDIGO_600),
                                width=36,
                                height=36,
                                border_radius=8,
                                bgcolor=ft.Colors.with_opacity(0.12, ft.Colors.INDIGO_600),
                                alignment=ft.Alignment.CENTER,
                            ),
                            ft.Column(
                                controls=[
                                    ft.Row(
                                        controls=[
                                            ft.Text(f"Bed #{bed_idx}: {sname}", size=13, weight=ft.FontWeight.BOLD, color=colors["text"]),
                                            ft.Container(
                                                content=ft.Text(sid, size=10, weight=ft.FontWeight.BOLD, color=ft.Colors.INDIGO_700),
                                                padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                                                border_radius=4,
                                                bgcolor=colors["surface_alt"],
                                            ),
                                        ],
                                        spacing=8,
                                    ),
                                    ft.Text(f"Course: {scourse or '—'} · Phone: {sphone or '—'}", size=11, color=colors["text_muted"]),
                                ],
                                spacing=2,
                                expand=True,
                            ),
                            ft.Container(
                                content=ft.Text("OCCUPIED", size=9, weight=ft.FontWeight.BOLD, color=ft.Colors.AMBER_800),
                                padding=ft.Padding.symmetric(horizontal=8, vertical=4),
                                border_radius=6,
                                bgcolor=ft.Colors.AMBER_100,
                            ),
                        ],
                        spacing=12,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    padding=10,
                    border_radius=8,
                    bgcolor=colors["surface"],
                    border=ft.Border.all(1, colors["border"]),
                )
            else:
                def _go_allocate(_):
                    dlg.open = False
                    self.app_page.update()
                    if self.on_navigate:
                        self.on_navigate("Students")

                bed_tile = ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Container(
                                content=ft.Icon(ft.Icons.HOTEL_OUTLINED, size=18, color=ft.Colors.GREEN_600),
                                width=36,
                                height=36,
                                border_radius=8,
                                bgcolor=ft.Colors.with_opacity(0.12, ft.Colors.GREEN_600),
                                alignment=ft.Alignment.CENTER,
                            ),
                            ft.Column(
                                controls=[
                                    ft.Text(f"Bed #{bed_idx}: Vacant Bed", size=13, weight=ft.FontWeight.BOLD, color=colors["text"]),
                                    ft.Text("Available for student admission & room allocation", size=11, color=colors["text_muted"]),
                                ],
                                spacing=2,
                                expand=True,
                            ),
                            ft.OutlinedButton(
                                content=ft.Row(
                                    controls=[
                                        ft.Icon(ft.Icons.PERSON_ADD_ROUNDED, size=13, color=ft.Colors.GREEN_600),
                                        ft.Text("Assign Student", size=11, color=ft.Colors.GREEN_600, weight=ft.FontWeight.BOLD),
                                    ],
                                    spacing=4,
                                    tight=True,
                                ),
                                on_click=_go_allocate,
                                style=ft.ButtonStyle(
                                    shape=ft.RoundedRectangleBorder(radius=6),
                                    padding=ft.Padding.symmetric(horizontal=10, vertical=6),
                                    side=ft.BorderSide(1, ft.Colors.GREEN_400),
                                ),
                            ),
                        ],
                        spacing=12,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    padding=10,
                    border_radius=8,
                    bgcolor=colors["surface"],
                    border=ft.Border.all(1, colors["border"]),
                )
            bed_widgets.append(bed_tile)

        def _manage_in_rooms(_):
            dlg.open = False
            self.app_page.update()
            if self.on_navigate:
                self.on_navigate("Rooms")

        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Row(
                controls=[
                    ft.Icon(ft.Icons.MEETING_ROOM_ROUNDED, color=ft.Colors.INDIGO_600),
                    ft.Text(f"Room {rnum} — Bed Allocation & Asset Valuation", weight=ft.FontWeight.BOLD, size=16),
                ],
                spacing=8,
            ),
            content=ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Row(
                            controls=[
                                ft.Text(f"Floor {floor} · {rtype} · Monthly Rate: ₹{monthly_rate:,.0f} / bed", size=12, color=colors["text_muted"]),
                                ft.Container(expand=True),
                                ft.Text(f"{occ_b} Occupied, {avail_b} Vacant", size=12, weight=ft.FontWeight.BOLD, color=colors["text"]),
                            ],
                        ),
                        ft.Divider(height=1, color=colors["border"]),
                        ft.Column(controls=bed_widgets, spacing=8),
                    ],
                    spacing=12,
                    tight=True,
                ),
                width=520,
            ),
            actions=[
                ft.TextButton("Open in Rooms Management", on_click=_manage_in_rooms),
                ft.FilledButton("Close", bgcolor=ft.Colors.INDIGO_600, on_click=lambda _: self._close_dialog(dlg)),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        self.app_page.show_dialog(dlg)

    def _filter_maintenance_status(self, status: str, colors: dict):
        self.selected_maintenance_filter = status
        if self.mode == "maintenance":
            self._render_view()
        else:
            self._render_active_tab(colors)
            self.app_page.update()

    def _open_add_maintenance_dialog(self, colors: dict):
        loc_in = ft.TextField(label="Facility / Room Location", hint_text="e.g. Room 102, Dining Hall, Solar Geysers", border_radius=8)
        desc_in = ft.TextField(label="Issue Description", hint_text="Describe maintenance or repair required...", border_radius=8, multiline=True, min_lines=2)
        cat_drop = ft.Dropdown(
            label="Maintenance Category",
            options=[
                ft.dropdown.Option("Plumbing & Heating"),
                ft.dropdown.Option("Electrical"),
                ft.dropdown.Option("RO & Water"),
                ft.dropdown.Option("Carpentry & Furniture"),
                ft.dropdown.Option("IT & Wi-Fi"),
                ft.dropdown.Option("Safety & Security"),
                ft.dropdown.Option("Pest Control"),
                ft.dropdown.Option("Painting & Civil"),
                ft.dropdown.Option("General"),
            ],
            value="Plumbing & Heating",
            border_radius=8,
        )
        prio_drop = ft.Dropdown(
            label="Priority Level",
            options=[
                ft.dropdown.Option("Routine"),
                ft.dropdown.Option("Medium"),
                ft.dropdown.Option("High"),
                ft.dropdown.Option("Urgent"),
            ],
            value="Medium",
            border_radius=8,
        )
        vendor_in = ft.TextField(label="Assigned Vendor / Technician", hint_text="e.g. Haldwani Sanitary Works", border_radius=8)
        cost_in = ft.TextField(label="Estimated Cost (₹)", hint_text="e.g. 1500", border_radius=8, keyboard_type=ft.KeyboardType.NUMBER)
        date_in = ft.TextField(label="Target Completion Date", value=datetime.now().strftime("%Y-%m-%d"), border_radius=8)

        def _save(_):
            ok, msg = add_facility_maintenance_task(
                facility_name=loc_in.value,
                issue_description=desc_in.value,
                category=cat_drop.value,
                priority=prio_drop.value,
                assigned_vendor=vendor_in.value,
                estimated_cost=cost_in.value,
                target_date=date_in.value,
                actor=self.user,
            )
            dlg.open = False
            self.app_page.update()
            if ok:
                self._show_toast("Maintenance task registered successfully!", is_error=False)
                self.load_data()
            else:
                self._show_toast(msg, is_error=True)

        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Row(
                controls=[
                    ft.Icon(ft.Icons.ADD_TASK_ROUNDED, color=ft.Colors.INDIGO_600),
                    ft.Text("Log Maintenance Work Order", weight=ft.FontWeight.BOLD, size=16),
                ],
                spacing=8,
            ),
            content=ft.Container(
                content=ft.Column(
                    controls=[loc_in, desc_in, cat_drop, prio_drop, vendor_in, cost_in, date_in],
                    spacing=12,
                    tight=True,
                ),
                width=450,
            ),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dialog(dlg)),
                ft.FilledButton("Register Work Order", bgcolor=ft.Colors.INDIGO_600, on_click=_save),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        self.app_page.show_dialog(dlg)

    def _open_update_maintenance_dialog(self, task: dict, colors: dict):
        status_drop = ft.Dropdown(
            label="Work Order Status",
            options=[
                ft.dropdown.Option("Scheduled"),
                ft.dropdown.Option("In Progress"),
                ft.dropdown.Option("Completed"),
            ],
            value=task["status"],
            border_radius=8,
        )

        def _save_status(_):
            ok, msg = update_facility_maintenance_status(task["id"], status_drop.value, actor=self.user)
            dlg.open = False
            self.app_page.update()
            if ok:
                self._show_toast(msg, is_error=False)
                self.load_data()
            else:
                self._show_toast(msg, is_error=True)

        def _confirm_delete(_):
            def _really_delete(_):
                self._close_dialog(confirm_dlg)
                self._close_dialog(dlg)
                ok, msg = delete_facility_maintenance_task(task["id"], actor=self.user)
                if ok:
                    self._show_toast(msg, is_error=False)
                    self.load_data()
                else:
                    self._show_toast(msg, is_error=True)

            confirm_dlg = ft.AlertDialog(
                modal=True,
                title=ft.Row(
                    controls=[
                        ft.Icon(ft.Icons.WARNING_ROUNDED, color=ft.Colors.RED_500, size=22),
                        ft.Text("Delete Maintenance Ticket?", weight=ft.FontWeight.BOLD, size=16),
                    ],
                    spacing=8,
                ),
                content=ft.Container(
                    content=ft.Column(
                        controls=[
                            ft.Text(f"Are you sure you want to delete maintenance ticket '{task['ticket_id']}' ({task['facility_name']})?", size=13, color=colors["text"]),
                            ft.Text("This maintenance record and work history will be permanently deleted. This cannot be undone.", size=11, color=ft.Colors.RED_400),
                        ],
                        spacing=6,
                        tight=True,
                    ),
                    width=400,
                ),
                actions=[
                    ft.OutlinedButton("Cancel", on_click=lambda _: self._close_dialog(confirm_dlg)),
                    ft.FilledButton(
                        content=ft.Row([
                            ft.Icon(ft.Icons.DELETE_FOREVER_ROUNDED, size=15, color=ft.Colors.WHITE),
                            ft.Text("Yes, Delete Ticket", color=ft.Colors.WHITE, weight=ft.FontWeight.BOLD),
                        ], spacing=4, tight=True),
                        bgcolor=ft.Colors.RED_600,
                        on_click=_really_delete,
                    ),
                ],
                actions_alignment=ft.MainAxisAlignment.END,
            )
            self.app_page.show_dialog(confirm_dlg)

        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Row(
                controls=[
                    ft.Icon(ft.Icons.TUNE_ROUNDED, color=ft.Colors.INDIGO_600),
                    ft.Text(f"Update {task['ticket_id']} - {task['facility_name']}", weight=ft.FontWeight.BOLD, size=16),
                ],
                spacing=8,
            ),
            content=ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Text(f"Current Issue: {task['issue_description']}", size=12, color=colors["text_muted"]),
                        ft.Text(f"Assigned Vendor: {task['assigned_vendor']} · Est. Cost: ₹{task['estimated_cost']:,.0f}", size=11, color=colors["text_muted"]),
                        ft.Container(height=6),
                        status_drop,
                    ],
                    spacing=10,
                    tight=True,
                ),
                width=420,
            ),
            actions=[
                ft.TextButton("Delete Ticket", style=ft.ButtonStyle(color=ft.Colors.RED_500), on_click=_confirm_delete),
                ft.TextButton("Cancel", on_click=lambda _: self._close_dialog(dlg)),
                ft.FilledButton("Update Status", bgcolor=ft.Colors.INDIGO_600, on_click=_save_status),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        self.app_page.show_dialog(dlg)

    # ── Tab 3: Security & Audit Log (Interactive Filter + Hover) ──────────────
    def _build_audit_tab(self, colors: dict) -> ft.Control:
        is_dark = self.app_page.theme_mode == ft.ThemeMode.DARK
        logs = get_system_audit_logs(actor=self.user, limit=50)

        # Interactive filter by module
        filtered_logs = []
        for lg in logs:
            if self.selected_audit_module == "All" or self.selected_audit_module.lower() in lg["module"].lower():
                filtered_logs.append(lg)

        module_chips = []
        for mod in ["All", "Auth", "Expense", "Warden", "Notice"]:
            is_mod_sel = (self.selected_audit_module == mod)
            chip = ft.Container(
                content=ft.Text(
                    mod,
                    size=11,
                    weight=ft.FontWeight.BOLD if is_mod_sel else ft.FontWeight.NORMAL,
                    color=ft.Colors.WHITE if is_mod_sel else colors["text_muted"],
                ),
                padding=ft.Padding.symmetric(horizontal=10, vertical=5),
                border_radius=6,
                bgcolor=ft.Colors.INDIGO_600 if is_mod_sel else colors["surface_alt"],
                border=ft.Border.all(1, ft.Colors.INDIGO_500 if is_mod_sel else colors["border"]),
                on_click=lambda _, m=mod: self._filter_audit_module(m, colors),
                ink=True,
            )
            module_chips.append(chip)

        log_columns = [
            {"title": "TIMESTAMP", "weight": 14},
            {"title": "MODULE", "weight": 12},
            {"title": "ACTION EVENT DESCRIPTION", "weight": 42},
            {"title": "ACTOR / ROLE", "weight": 16},
        ]
        log_rows = []
        for lg in filtered_logs:
            log_rows.append([
                ft.Text(lg["timestamp"], size=11, color=colors["text_muted"]),
                ft.Container(
                    content=ft.Text(lg["module"], size=10, weight=ft.FontWeight.BOLD, color=ft.Colors.INDIGO_700 if not is_dark else ft.Colors.INDIGO_300),
                    padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                    border_radius=4,
                    bgcolor=colors["surface_alt"],
                ),
                ft.Text(lg["action"], size=11, weight=ft.FontWeight.W_500, color=colors["text"]),
                ft.Text(f"{lg['username']} ({lg['role']})", size=11, color=colors["text_muted"]),
            ])

        table_widget = build_responsive_table(
            columns=log_columns,
            rows=log_rows,
            colors=colors,
            empty_message="No audit events logged for selected filter.",
        )

        audit_container = ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Icon(ft.Icons.SECURITY_ROUNDED, size=18, color=ft.Colors.INDIGO_600),
                            ft.Text("System Security & Audit Trail (Tamper-Evident)", size=13, weight=ft.FontWeight.BOLD, color=colors["text"]),
                            ft.Container(expand=True),
                            ft.IconButton(
                                icon=ft.Icons.REFRESH_ROUNDED,
                                icon_size=16,
                                tooltip="Refresh Logs",
                                on_click=lambda _: self._render_active_tab(colors),
                            ),
                        ],
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    ft.Divider(height=1, color=colors["border"]),
                    ft.Row(controls=module_chips, spacing=6),
                    ft.Container(height=4),
                    table_widget,
                ],
                spacing=10,
            ),
            padding=18,
            border_radius=12,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, colors["border"]),
        )
        self._apply_card_hover(audit_container, is_dark, hover_scale=1.005)

        return audit_container

    def _filter_audit_module(self, mod: str, colors: dict):
        self.selected_audit_module = mod
        if self.mode == "audit":
            self._render_view()
        else:
            self._render_active_tab(colors)
            self.app_page.update()

    # ── Action Dialogs ────────────────────────────────────────────────────────
    def _open_add_expense_dialog(self, colors: dict, default_category: str = None):
        valid_cats = [
            "Mess & Dining",
            "Electricity & Water",
            "Staff Salaries",
            "Maintenance & Repairs",
            "Internet & IT",
            "Security & Guard Services",
            "Miscellaneous",
        ]
        initial_val = default_category if default_category in valid_cats else "Mess & Dining"
        cat_drop = ft.Dropdown(
            label="Expense Category",
            options=[
                ft.dropdown.Option("Mess & Dining"),
                ft.dropdown.Option("Electricity & Water"),
                ft.dropdown.Option("Staff Salaries"),
                ft.dropdown.Option("Maintenance & Repairs"),
                ft.dropdown.Option("Internet & IT"),
                ft.dropdown.Option("Security & Guard Services"),
                ft.dropdown.Option("Miscellaneous"),
                ft.dropdown.Option("Other (Enter Custom Category)"),
            ],
            value=initial_val,
            border_radius=8,
        )
        custom_cat_in = ft.TextField(
            label="Custom Category Name",
            hint_text="e.g. Sports & Gym Equipment",
            border_radius=8,
            visible=False,
        )

        def _on_cat_change(_):
            custom_cat_in.visible = (cat_drop.value == "Other (Enter Custom Category)")
            dlg.update()

        cat_drop.on_change = _on_cat_change

        title_in = ft.TextField(label="Title / Description", hint_text="e.g. Monthly Ration Grocery Supply", border_radius=8)
        amt_in = ft.TextField(label="Amount (₹)", hint_text="e.g. 25000", border_radius=8, keyboard_type=ft.KeyboardType.NUMBER)
        paid_to_in = ft.TextField(label="Paid To / Vendor", hint_text="e.g. Kisan Mandi Traders", border_radius=8)
        mode_drop = ft.Dropdown(
            label="Payment Mode",
            options=[
                ft.dropdown.Option("Bank Transfer / NEFT"),
                ft.dropdown.Option("UPI / QR"),
                ft.dropdown.Option("Cash"),
                ft.dropdown.Option("Cheque"),
            ],
            value="Bank Transfer / NEFT",
            border_radius=8,
        )
        date_in = ft.TextField(label="Expense Date (YYYY-MM-DD)", value=datetime.now().strftime("%Y-%m-%d"), border_radius=8)
        notes_in = ft.TextField(label="Notes / Voucher Ref", hint_text="Optional remarks", border_radius=8, multiline=True, min_lines=2)

        def _save(_):
            category = cat_drop.value
            if category == "Other (Enter Custom Category)":
                category = (custom_cat_in.value or "").strip()
                if not category:
                    self._show_toast("Please enter the custom category name.", is_error=True)
                    return

            ok, msg = add_hostel_expense(
                category=category,
                title=title_in.value,
                amount=amt_in.value,
                expense_date=date_in.value,
                paid_to=paid_to_in.value,
                payment_mode=mode_drop.value,
                notes=notes_in.value,
                actor=self.user,
            )
            dlg.open = False
            self.app_page.update()
            if ok:
                self._show_toast("Expense recorded successfully!", is_error=False)
                self.load_data()
            else:
                self._show_toast(msg, is_error=True)

        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Row(
                controls=[
                    ft.Icon(ft.Icons.RECEIPT_LONG_ROUNDED, color=ft.Colors.INDIGO_600),
                    ft.Text("Record Hostel Expenditure", weight=ft.FontWeight.BOLD, size=16),
                ],
                spacing=8,
            ),
            content=ft.Container(
                content=ft.Column(
                    controls=[cat_drop, custom_cat_in, title_in, amt_in, paid_to_in, mode_drop, date_in, notes_in],
                    spacing=12,
                    tight=True,
                ),
                width=450,
            ),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dialog(dlg)),
                ft.FilledButton("Save Expense", bgcolor=ft.Colors.INDIGO_600, on_click=_save),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        self.app_page.show_dialog(dlg)

    def _confirm_delete_expense_dialog(self, exp: dict, colors: dict):
        def _delete(_):
            self._close_dialog(dlg)
            self._delete_expense(exp["id"], colors)

        title = exp.get("title") or exp.get("description") or "Expense Record"
        amount = exp.get("amount", 0)
        category = exp.get("category", "")
        paid_to = exp.get("paid_to", "")
        date_str = exp.get("expense_date", "")

        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Row(
                controls=[
                    ft.Icon(ft.Icons.WARNING_ROUNDED, color=ft.Colors.RED_500, size=24),
                    ft.Text("Confirm Delete Expense?", weight=ft.FontWeight.BOLD, size=16),
                ],
                spacing=8,
            ),
            content=ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Text("Are you sure you want to permanently delete this expense record?", size=13, color=colors["text"]),
                        ft.Container(
                            content=ft.Column([
                                ft.Row([
                                    ft.Text("Expense:", size=12, weight=ft.FontWeight.BOLD, color=colors["text"]),
                                    ft.Text(f"{title}", size=12, weight=ft.FontWeight.W_500, color=colors["text"]),
                                ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                                ft.Row([
                                    ft.Text("Category / Vendor:", size=11, color=colors["text_muted"]),
                                    ft.Text(f"{category} • {paid_to}" if paid_to else category, size=11, color=colors["text_muted"]),
                                ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                                ft.Row([
                                    ft.Text("Amount / Date:", size=11, color=colors["text_muted"]),
                                    ft.Text(f"₹{amount:,.0f} ({date_str})", size=11, weight=ft.FontWeight.BOLD, color=ft.Colors.RED_600),
                                ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                            ], spacing=5),
                            padding=12,
                            border_radius=8,
                            bgcolor=colors["surface"],
                            border=ft.Border.all(1, colors["border"]),
                        ),
                        ft.Text("This action will remove the record from financial accounts and adjust hostel balances. This cannot be undone.", size=11, color=ft.Colors.RED_400),
                    ],
                    spacing=10,
                    tight=True,
                ),
                width=420,
            ),
            actions=[
                ft.OutlinedButton("Cancel", on_click=lambda _: self._close_dialog(dlg)),
                ft.FilledButton(
                    content=ft.Row(
                        controls=[
                            ft.Icon(ft.Icons.DELETE_FOREVER_ROUNDED, size=15, color=ft.Colors.WHITE),
                            ft.Text("Yes, Delete Expense", color=ft.Colors.WHITE, weight=ft.FontWeight.BOLD),
                        ],
                        spacing=4,
                        tight=True,
                    ),
                    bgcolor=ft.Colors.RED_600,
                    on_click=_delete,
                ),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        self.app_page.show_dialog(dlg)

    def _delete_expense(self, expense_id: int, colors: dict):
        ok, msg = delete_hostel_expense(expense_id, actor=self.user)
        if ok:
            self._show_toast("Expense deleted successfully.", is_error=False)
            self.load_data()
        else:
            self._show_toast(msg, is_error=True)

    def _open_add_warden_dialog(self, colors: dict):
        un_in = ft.TextField(label="Username", hint_text="e.g. warden_ramesh", border_radius=8)
        pwd_in = ft.TextField(label="Password", hint_text="Min 6 characters", password=True, can_reveal_password=True, border_radius=8)
        name_in = ft.TextField(label="Full Name", hint_text="e.g. Ramesh Chandra Pant", border_radius=8)
        email_in = ft.TextField(label="Email Address", hint_text="e.g. ramesh@hostelhub.com", border_radius=8)
        phone_in = ft.TextField(label="Mobile Phone (10 Digits)", hint_text="e.g. 9876543210", max_length=10, border_radius=8)
        addr_in = ft.TextField(label="Residential Address", hint_text="e.g. Flat 402, Shivalik Residency, Dehradun", border_radius=8, multiline=True, min_lines=2)
        shift_drop = ft.Dropdown(
            label="Duty Shift & Responsibilities",
            options=[
                ft.dropdown.Option("General Shift (9 AM - 6 PM)"),
                ft.dropdown.Option("Day Shift - Gate & Admissions (8 AM - 4 PM)"),
                ft.dropdown.Option("Night Shift - Curfew & Security (8 PM - 6 AM)"),
                ft.dropdown.Option("Chief Hostel Warden (24/7 Oversight)"),
            ],
            value="General Shift (9 AM - 6 PM)",
            border_radius=8,
        )

        def _save(_):
            ok, msg = create_warden_account(
                username=un_in.value,
                password=pwd_in.value,
                full_name=name_in.value,
                email=email_in.value,
                phone=phone_in.value,
                duty_shift=shift_drop.value,
                address=addr_in.value,
                actor=self.user,
            )
            dlg.open = False
            self.app_page.update()
            if ok:
                self._show_toast(msg, is_error=False)
                self.load_data()
            else:
                self._show_toast(msg, is_error=True)

        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Row(
                controls=[
                    ft.Icon(ft.Icons.PERSON_ADD_ROUNDED, color=ft.Colors.INDIGO_600),
                    ft.Text("Register New Hostel Warden", weight=ft.FontWeight.BOLD, size=16),
                ],
                spacing=8,
            ),
            content=ft.Container(
                content=ft.Column(
                    controls=[name_in, un_in, pwd_in, email_in, phone_in, addr_in, shift_drop],
                    spacing=12,
                    tight=True,
                ),
                width=450,
            ),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dialog(dlg)),
                ft.FilledButton("Create Warden", bgcolor=ft.Colors.INDIGO_600, on_click=_save),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        self.app_page.show_dialog(dlg)

    def _open_edit_warden_dialog(self, warden: dict, colors: dict):
        name_in = ft.TextField(label="Full Name", value=warden["full_name"], border_radius=8)
        email_in = ft.TextField(label="Email Address", value=warden["email"] if warden["email"] != "—" else "", border_radius=8)
        phone_in = ft.TextField(label="Mobile Phone (10 Digits)", value=warden["phone"] if warden["phone"] != "—" else "", max_length=10, border_radius=8)
        addr_in = ft.TextField(label="Residential Address", value=warden.get("address") if warden.get("address") != "—" else "", hint_text="Full residential address", border_radius=8, multiline=True, min_lines=2)
        shift_drop = ft.Dropdown(
            label="Duty Shift & Responsibilities",
            options=[
                ft.dropdown.Option("General Shift (9 AM - 6 PM)"),
                ft.dropdown.Option("Day Shift - Gate & Admissions (8 AM - 4 PM)"),
                ft.dropdown.Option("Night Shift - Curfew & Security (8 PM - 6 AM)"),
                ft.dropdown.Option("Chief Hostel Warden (24/7 Oversight)"),
            ],
            value=warden.get("duty_shift") or "General Shift (9 AM - 6 PM)",
            border_radius=8,
        )

        def _save(_):
            ok, msg = update_warden_account(
                user_id=warden["id"],
                full_name=name_in.value,
                email=email_in.value,
                phone=phone_in.value,
                duty_shift=shift_drop.value,
                address=addr_in.value,
                actor=self.user,
            )
            dlg.open = False
            self.app_page.update()
            if ok:
                self._show_toast(msg, is_error=False)
                self.load_data()
            else:
                self._show_toast(msg, is_error=True)

        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Row(
                controls=[
                    ft.Icon(ft.Icons.EDIT_ROUNDED, color=ft.Colors.INDIGO_600),
                    ft.Text(f"Edit Warden: {warden['full_name']}", weight=ft.FontWeight.BOLD, size=16),
                ],
                spacing=8,
            ),
            content=ft.Container(
                content=ft.Column(
                    controls=[name_in, email_in, phone_in, addr_in, shift_drop],
                    spacing=12,
                    tight=True,
                ),
                width=450,
            ),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dialog(dlg)),
                ft.FilledButton("Save Changes", bgcolor=ft.Colors.INDIGO_600, on_click=_save),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        self.app_page.show_dialog(dlg)

    def _open_warden_activity_dialog(self, warden_id: int, warden_name: str, colors: dict):
        logs = get_warden_activity_logs(warden_id, actor=self.user, limit=20)
        items = []
        if logs:
            for l in logs:
                items.append(
                    ft.Container(
                        content=ft.Row(
                            controls=[
                                ft.Container(
                                    content=ft.Text(l["module"][:4].upper(), size=9, weight=ft.FontWeight.BOLD, color=ft.Colors.INDIGO_700),
                                    padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                                    border_radius=4,
                                    bgcolor=colors["surface_alt"],
                                ),
                                ft.Text(l["action"], size=11, color=colors["text"], expand=True),
                                ft.Text(l["timestamp"], size=10, color=colors["text_muted"]),
                            ],
                            spacing=8,
                        ),
                        padding=ft.Padding.symmetric(vertical=4),
                    )
                )
        else:
            items.append(ft.Text("No recent recorded actions for this warden.", size=11, color=colors["text_muted"]))

        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Row(
                controls=[
                    ft.Icon(ft.Icons.HISTORY_ROUNDED, color=ft.Colors.INDIGO_600),
                    ft.Text(f"Activity Log: {warden_name}", weight=ft.FontWeight.BOLD, size=15),
                ],
                spacing=8,
            ),
            content=ft.Container(
                content=ft.Column(controls=items, spacing=6, tight=True, scroll=ft.ScrollMode.AUTO),
                width=500,
                height=300,
            ),
            actions=[
                ft.FilledButton("Close", bgcolor=ft.Colors.INDIGO_600, on_click=lambda _: self._close_dialog(dlg)),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        self.app_page.show_dialog(dlg)

    def _toggle_warden(self, user_id: int, new_status: bool, colors: dict):
        ok, msg = toggle_warden_status(user_id, new_status, actor=self.user)
        if ok:
            self._show_toast(msg, is_error=False)
            self.load_data()
        else:
            self._show_toast(msg, is_error=True)

    def _confirm_delete_warden_dialog(self, warden: dict, colors: dict):
        def _delete(_):
            ok, msg = delete_warden_account(warden["id"], actor=self.user)
            dlg.open = False
            self.app_page.update()
            if ok:
                self._show_toast(msg, is_error=False)
                self.load_data()
            else:
                self._show_toast(msg, is_error=True)

        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Row(
                controls=[
                    ft.Icon(ft.Icons.WARNING_ROUNDED, color=ft.Colors.RED_500),
                    ft.Text("Permanently Delete Warden?", weight=ft.FontWeight.BOLD, size=16),
                ],
                spacing=8,
            ),
            content=ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Text(f"Are you sure you want to permanently delete the warden account for '{warden['full_name']}' (@{warden['username']})?", size=13, color=colors["text"]),
                        ft.Text("This account will be permanently erased from the hostel system and active sessions will be terminated. This action cannot be reversed.", size=11, color=ft.Colors.RED_400),
                    ],
                    spacing=8,
                    tight=True,
                ),
                width=440,
            ),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dialog(dlg)),
                ft.FilledButton(
                    content=ft.Row(
                        controls=[
                            ft.Icon(ft.Icons.DELETE_FOREVER_ROUNDED, size=15, color=ft.Colors.WHITE),
                            ft.Text("Delete Permanently", color=ft.Colors.WHITE, weight=ft.FontWeight.BOLD),
                        ],
                        spacing=4,
                        tight=True,
                    ),
                    bgcolor=ft.Colors.RED_600,
                    on_click=_delete,
                ),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        self.app_page.show_dialog(dlg)

    def _open_reset_password_dialog(self, user_id: int, username: str, colors: dict):
        pwd_in = ft.TextField(label="New Password", hint_text="Min 6 characters", password=True, can_reveal_password=True, border_radius=8)

        def _save(_):
            ok, msg = reset_warden_password(user_id, pwd_in.value, actor=self.user)
            dlg.open = False
            self.app_page.update()
            if ok:
                self._show_toast(msg, is_error=False)
            else:
                self._show_toast(msg, is_error=True)

        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Row(
                controls=[
                    ft.Icon(ft.Icons.LOCK_RESET_ROUNDED, color=ft.Colors.INDIGO_600),
                    ft.Text(f"Reset Password for '{username}'", weight=ft.FontWeight.BOLD, size=15),
                ],
                spacing=8,
            ),
            content=ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Text("Enter a new password for this warden account:", size=12, color=colors["text_muted"]),
                        pwd_in,
                    ],
                    spacing=12,
                    tight=True,
                ),
                width=400,
            ),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dialog(dlg)),
                ft.FilledButton("Update Password", bgcolor=ft.Colors.INDIGO_600, on_click=_save),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        self.app_page.show_dialog(dlg)

    def _open_add_guard_dialog(self, colors: dict):
        un_in = ft.TextField(label="Username", hint_text="e.g. guard_gate2", border_radius=8)
        pwd_in = ft.TextField(label="Password", hint_text="Min 6 characters", password=True, can_reveal_password=True, border_radius=8)
        name_in = ft.TextField(label="Full Name", hint_text="e.g. Shyam Lal", border_radius=8)
        phone_in = ft.TextField(label="Mobile Phone (10 Digits)", hint_text="e.g. 9876543298", max_length=10, border_radius=8)
        addr_in = ft.TextField(label="Assigned Gate / Post", hint_text="e.g. Main Gate Checkpost", value="Main Gate Checkpost", border_radius=8)
        shift_drop = ft.Dropdown(
            label="Security Duty Shift & Post",
            options=[
                ft.dropdown.Option("Day Shift (Gate 1)"),
                ft.dropdown.Option("Night Shift (Gate 1)"),
                ft.dropdown.Option("Rotational Shift (Gate 2)"),
                ft.dropdown.Option("Perimeter Patrol & Relief"),
            ],
            value="Day Shift (Gate 1)",
            border_radius=8,
        )

        def _save(_):
            ok, msg = create_guard_account(
                username=un_in.value,
                password=pwd_in.value,
                full_name=name_in.value,
                phone=phone_in.value,
                duty_shift=shift_drop.value,
                address=addr_in.value,
                actor=self.user,
            )
            dlg.open = False
            self.app_page.update()
            if ok:
                self._show_toast(msg, is_error=False)
                self.load_data()
            else:
                self._show_toast(msg, is_error=True)

        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Row(
                controls=[
                    ft.Icon(ft.Icons.SECURITY_ROUNDED, color=ft.Colors.INDIGO_600),
                    ft.Text("Register New Security Guard", weight=ft.FontWeight.BOLD, size=16),
                ],
                spacing=8,
            ),
            content=ft.Container(
                content=ft.Column(
                    controls=[name_in, un_in, pwd_in, phone_in, shift_drop, addr_in],
                    spacing=12,
                    tight=True,
                ),
                width=450,
            ),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dialog(dlg)),
                ft.FilledButton("Create Guard", bgcolor=ft.Colors.INDIGO_600, on_click=_save),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        self.app_page.show_dialog(dlg)

    def _open_edit_guard_dialog(self, guard: dict, colors: dict):
        name_in = ft.TextField(label="Full Name", value=guard["full_name"], border_radius=8)
        phone_in = ft.TextField(label="Mobile Phone (10 Digits)", value=guard["phone"] if guard["phone"] != "—" else "", max_length=10, border_radius=8)
        addr_in = ft.TextField(label="Assigned Gate / Post", value=guard.get("address") if guard.get("address") != "—" else "Main Gate Checkpost", border_radius=8)
        shift_drop = ft.Dropdown(
            label="Security Duty Shift & Post",
            options=[
                ft.dropdown.Option("Day Shift (Gate 1)"),
                ft.dropdown.Option("Night Shift (Gate 1)"),
                ft.dropdown.Option("Rotational Shift (Gate 2)"),
                ft.dropdown.Option("Perimeter Patrol & Relief"),
            ],
            value=guard.get("duty_shift") or "Day Shift (Gate 1)",
            border_radius=8,
        )

        def _save(_):
            ok, msg = update_guard_account(
                user_id=guard["id"],
                full_name=name_in.value,
                phone=phone_in.value,
                duty_shift=shift_drop.value,
                address=addr_in.value,
                actor=self.user,
            )
            dlg.open = False
            self.app_page.update()
            if ok:
                self._show_toast(msg, is_error=False)
                self.load_data()
            else:
                self._show_toast(msg, is_error=True)

        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Row(
                controls=[
                    ft.Icon(ft.Icons.EDIT_ROUNDED, color=ft.Colors.INDIGO_600),
                    ft.Text(f"Edit Guard: {guard['full_name']}", weight=ft.FontWeight.BOLD, size=16),
                ],
                spacing=8,
            ),
            content=ft.Container(
                content=ft.Column(
                    controls=[name_in, phone_in, shift_drop, addr_in],
                    spacing=12,
                    tight=True,
                ),
                width=450,
            ),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dialog(dlg)),
                ft.FilledButton("Save Changes", bgcolor=ft.Colors.INDIGO_600, on_click=_save),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        self.app_page.show_dialog(dlg)

    def _toggle_guard(self, user_id: int, new_status: bool, colors: dict):
        ok, msg = toggle_guard_status(user_id, new_status, actor=self.user)
        if ok:
            self._show_toast(msg, is_error=False)
            self.load_data()
        else:
            self._show_toast(msg, is_error=True)

    def _open_reset_guard_password_dialog(self, user_id: int, username: str, colors: dict):
        pwd_in = ft.TextField(label="New Password", hint_text="Min 6 characters", password=True, can_reveal_password=True, border_radius=8)

        def _save(_):
            ok, msg = reset_guard_password(user_id, pwd_in.value, actor=self.user)
            dlg.open = False
            self.app_page.update()
            if ok:
                self._show_toast(msg, is_error=False)
            else:
                self._show_toast(msg, is_error=True)

        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Row(
                controls=[
                    ft.Icon(ft.Icons.LOCK_RESET_ROUNDED, color=ft.Colors.INDIGO_600),
                    ft.Text(f"Reset Password for '{username}'", weight=ft.FontWeight.BOLD, size=15),
                ],
                spacing=8,
            ),
            content=ft.Container(
                content=ft.Column([
                    ft.Text("Enter a new password for this security guard account:", size=12, color=colors["text_muted"]),
                    pwd_in
                ], spacing=12, tight=True),
                width=400,
            ),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dialog(dlg)),
                ft.FilledButton("Reset Password", bgcolor=ft.Colors.INDIGO_600, on_click=_save),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        self.app_page.show_dialog(dlg)

    def _confirm_delete_guard_dialog(self, guard: dict, colors: dict):
        def _delete(_):
            ok, msg = delete_guard_account(guard["id"], actor=self.user)
            dlg.open = False
            self.app_page.update()
            if ok:
                self._show_toast(msg, is_error=False)
                self.load_data()
            else:
                self._show_toast(msg, is_error=True)

        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Row(
                controls=[
                    ft.Icon(ft.Icons.WARNING_ROUNDED, color=ft.Colors.RED_500),
                    ft.Text("Delete Security Guard?", weight=ft.FontWeight.BOLD, size=16),
                ],
                spacing=8,
            ),
            content=ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Text(f"Are you sure you want to remove the guard account for '{guard['full_name']}' (@{guard['username']})?", size=13, color=colors["text"]),
                        ft.Text("If this guard has logged gate movements or visitor passes, their account will be safely deactivated to preserve audit compliance.", size=11, color=colors["text_muted"]),
                    ],
                    spacing=8,
                    tight=True,
                ),
                width=440,
            ),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dialog(dlg)),
                ft.FilledButton("Confirm Delete", bgcolor=ft.Colors.RED_600, on_click=_delete),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        self.app_page.show_dialog(dlg)

    def _open_broadcast_dialog(self, colors: dict):
        title_in = ft.TextField(label="Notice Subject", hint_text="e.g. Semester Fee Clearance Deadline & Guidelines", border_radius=8)
        msg_in = ft.TextField(label="Notice Body / Instructions", hint_text="Enter official instructions from hostel management...", border_radius=8, multiline=True, min_lines=3)

        def _send(_):
            ok, res = broadcast_owner_notice(title_in.value, msg_in.value, actor=self.user)
            dlg.open = False
            self.app_page.update()
            if ok:
                self._show_toast(res, is_error=False)
                self.load_data()
            else:
                self._show_toast(res, is_error=True)

        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Row(
                controls=[
                    ft.Icon(ft.Icons.CAMPAIGN_ROUNDED, color=ft.Colors.AMBER_600),
                    ft.Text("Broadcast Official Owner Notice", weight=ft.FontWeight.BOLD, size=16),
                ],
                spacing=8,
            ),
            content=ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Text("This announcement will be dispatched to all registered Students and Wardens instantaneously.", size=12, color=colors["text_muted"]),
                        title_in,
                        msg_in,
                    ],
                    spacing=12,
                    tight=True,
                ),
                width=480,
            ),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dialog(dlg)),
                ft.FilledButton("Broadcast Notice", bgcolor=ft.Colors.AMBER_700, on_click=_send),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        self.app_page.show_dialog(dlg)

    def _show_live_receipt_slip(self, p_row):
        pid, amt, pmode, pdate, rcpt_no, sname, sid, fee_id = p_row
        colors = get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)
        dlg = ft.AlertDialog(
            title=ft.Row([
                ft.Icon(ft.Icons.RECEIPT_ROUNDED, color=ft.Colors.GREEN_600, size=22),
                ft.Text(f"Official Receipt #{rcpt_no}", weight=ft.FontWeight.BOLD, size=16),
            ], spacing=8),
            content=ft.Container(
                content=ft.Column([
                    ft.Row([ft.Text("Student:", color=colors["text_muted"], size=12), ft.Container(expand=True), ft.Text(f"{sname} ({sid})", weight=ft.FontWeight.BOLD, size=12)]),
                    ft.Row([ft.Text("Invoice Ref:", color=colors["text_muted"], size=12), ft.Container(expand=True), ft.Text(f"INV-{fee_id:04d}", weight=ft.FontWeight.W_500, size=12)]),
                    ft.Row([ft.Text("Payment Mode:", color=colors["text_muted"], size=12), ft.Container(expand=True), ft.Text(str(pmode), weight=ft.FontWeight.W_500, size=12)]),
                    ft.Row([ft.Text("Date & Time:", color=colors["text_muted"], size=12), ft.Container(expand=True), ft.Text(str(pdate), size=11, color=colors["text_muted"])]),
                    ft.Divider(height=1),
                    ft.Container(
                        content=ft.Row([
                            ft.Text("Amount Paid:", weight=ft.FontWeight.BOLD, size=13),
                            ft.Container(expand=True),
                            ft.Text(f"₹{amt:,.2f}", weight=ft.FontWeight.BOLD, size=18, color=ft.Colors.GREEN_600),
                        ]),
                        padding=10,
                        border_radius=8,
                        bgcolor=ft.Colors.with_opacity(0.1, ft.Colors.GREEN_600),
                    ),
                    ft.Text("✔ Payment Verified & Settled in Ledger", size=11, color=ft.Colors.GREEN_600, weight=ft.FontWeight.W_500),
                ], spacing=8, tight=True),
                width=360,
                padding=10,
            ),
            actions=[
                ft.FilledButton("Close", on_click=lambda _: self._close_dialog(dlg)),
            ],
        )
        self.app_page.show_dialog(dlg)

    def _show_live_expense_details(self, e_row):
        if isinstance(e_row, dict):
            eid = e_row.get("id")
            amt = float(e_row.get("amount", 0.0))
            pmode = e_row.get("payment_mode")
            edate = e_row.get("expense_date")
            cat = e_row.get("category")
            paid_to = e_row.get("paid_to")
            title = e_row.get("title")
        else:
            eid, amt, pmode, edate, cat, paid_to, title = e_row
        colors = get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)
        dlg = ft.AlertDialog(
            title=ft.Row([
                ft.Icon(ft.Icons.RECEIPT_LONG_ROUNDED, color=ft.Colors.AMBER_600, size=22),
                ft.Text("Operational Expense Voucher", weight=ft.FontWeight.BOLD, size=16),
            ], spacing=8),
            content=ft.Container(
                content=ft.Column([
                    ft.Row([ft.Text("Category:", color=colors["text_muted"], size=12), ft.Container(expand=True), ft.Text(cat, weight=ft.FontWeight.BOLD, size=12)]),
                    ft.Row([ft.Text("Description:", color=colors["text_muted"], size=12), ft.Container(expand=True), ft.Text(title or "—", weight=ft.FontWeight.W_500, size=12)]),
                    ft.Row([ft.Text("Paid To / Vendor:", color=colors["text_muted"], size=12), ft.Container(expand=True), ft.Text(paid_to or "—", size=12)]),
                    ft.Row([ft.Text("Payment Mode:", color=colors["text_muted"], size=12), ft.Container(expand=True), ft.Text(pmode or "Cash", size=12)]),
                    ft.Row([ft.Text("Disbursement Date:", color=colors["text_muted"], size=12), ft.Container(expand=True), ft.Text(str(edate), size=11, color=colors["text_muted"])]),
                    ft.Divider(height=1),
                    ft.Container(
                        content=ft.Row([
                            ft.Text("Disbursed Amount:", weight=ft.FontWeight.BOLD, size=13),
                            ft.Container(expand=True),
                            ft.Text(f"-₹{amt:,.2f}", weight=ft.FontWeight.BOLD, size=18, color=ft.Colors.RED_500),
                        ]),
                        padding=10,
                        border_radius=8,
                        bgcolor=ft.Colors.with_opacity(0.1, ft.Colors.RED_500),
                    ),
                    ft.Text("✔ Approved Operational Expenditure", size=11, color=ft.Colors.AMBER_700 if not (self.app_page.theme_mode == ft.ThemeMode.DARK) else ft.Colors.AMBER_300, weight=ft.FontWeight.W_500),
                ], spacing=8, tight=True),
                width=360,
                padding=10,
            ),
            actions=[
                ft.FilledButton("Close", on_click=lambda _: self._close_dialog(dlg)),
            ],
        )
        self.app_page.show_dialog(dlg)

    def _close_dialog(self, dlg):
        dlg.open = False
        self.app_page.update()

    def _show_toast(self, message: str, is_error: bool = False):
        sb = ft.SnackBar(
            content=ft.Text(message, color=ft.Colors.WHITE, size=12),
            bgcolor=ft.Colors.RED_600 if is_error else ft.Colors.GREEN_600,
            duration=ft.Duration(seconds=3),
        )
        self.app_page.snack_bar = sb
        self.app_page.update()

    def _show_room_occupants_dialog(self, room_number, capacity, floor=1):
        colors = get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)
        try:
            occupants = get_room_occupants(room_number, actor=self.user)
        except Exception as e:
            self._show_toast(f"Error fetching occupants: {e}", is_error=True)
            return

        avail_beds = max(int(capacity) - len(occupants), 0)

        if not occupants:
            occupants_content = ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Icon(ft.Icons.BED_ROUNDED, size=40, color=colors["text_muted"]),
                        ft.Text("No students currently allocated", size=14, weight=ft.FontWeight.BOLD, color=colors["text"]),
                        ft.Text(f"All {capacity} beds are vacant in Room {room_number}.", size=11, color=colors["text_muted"]),
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=4,
                ),
                padding=20,
                alignment=ft.Alignment.CENTER,
            )
        else:
            occ_list = []
            for occ in occupants:
                sid, sname, bed_num, alloc_at, phone, course, branch, year_num, flr, cap = occ
                acad = f"{course or ''} {branch or ''}".strip()
                occ_list.append(
                    ft.Container(
                        content=ft.Row(
                            controls=[
                                ft.Container(
                                    content=ft.Row(
                                        controls=[
                                            ft.Icon(ft.Icons.SINGLE_BED_ROUNDED, size=13, color=ft.Colors.PURPLE_600),
                                            ft.Text(f"Bed #{bed_num}", size=11, weight=ft.FontWeight.BOLD, color=ft.Colors.PURPLE_600),
                                        ],
                                        spacing=3,
                                    ),
                                    padding=ft.Padding.symmetric(horizontal=8, vertical=4),
                                    border_radius=6,
                                    bgcolor=ft.Colors.with_opacity(0.12, ft.Colors.PURPLE_600),
                                ),
                                ft.Column(
                                    controls=[
                                        ft.Text(sname, size=12, weight=ft.FontWeight.BOLD, color=colors["text"]),
                                        ft.Text(f"{sid} • {acad or 'Enrolled'}", size=10, color=colors["text_muted"]),
                                    ],
                                    spacing=1,
                                    expand=True,
                                ),
                                ft.Text(phone or "-", size=10, color=colors["text_muted"]),
                            ],
                            spacing=8,
                            vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        ),
                        padding=ft.Padding.symmetric(horizontal=10, vertical=6),
                        border_radius=8,
                        bgcolor=colors["surface_alt"],
                        border=ft.Border.all(1, colors["border"]),
                    )
                )
            occupants_content = ft.Column(controls=occ_list, spacing=6, tight=True)

        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Row(
                controls=[
                    ft.Icon(ft.Icons.MEETING_ROOM_ROUNDED, color=ft.Colors.INDIGO_600),
                    ft.Column(
                        controls=[
                            ft.Text(f"Room {room_number} Occupants & Bed Allocation", weight=ft.FontWeight.BOLD, size=15),
                            ft.Text(f"Floor {floor} • Capacity: {capacity} Beds ({len(occupants)} Occupied, {avail_beds} Available)", size=11, color=colors["text_muted"]),
                        ],
                        spacing=1,
                    ),
                ],
                spacing=8,
            ),
            content=ft.Container(
                content=occupants_content,
                width=420,
            ),
            actions=[
                ft.TextButton("Close", on_click=lambda _: self._close_dialog(dlg)),
                ft.FilledButton(
                    "+ Allocate Bed Here",
                    bgcolor=ft.Colors.INDIGO_600,
                    on_click=lambda _: [self._close_dialog(dlg), self._open_allocate_dialog(default_room_number=room_number)],
                ) if avail_beds > 0 else ft.Container(),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        self.app_page.show_dialog(dlg)

    def _open_allocate_dialog(self, default_room_number=None):
        try:
            from flet_views.rooms_view import RoomsSubView
            rv = RoomsSubView(self.app_page, self.user)
            orig_load = self.load_data
            rv.load_data = lambda: orig_load()
            rv._open_allocate_dialog(default_room_number=default_room_number)
        except Exception:
            if self.on_navigate:
                self.on_navigate("Rooms")


    def _set_approval_filter(self, key: str):
        self.selected_approval_filter = key
        self._render_view()

    # ── Phase 9: Approvals Centre Tab ─────────────────────────────────────────
    def _build_approvals_centre_tab(self, colors: dict) -> ft.Control:
        is_dark = self.app_page.theme_mode == ft.ThemeMode.DARK
        try:
            all_approvals = get_owner_pending_approvals(actor=self.user)
        except Exception:
            all_approvals = []

        filter_opts = [
            ("All", "All"),
            ("purchase_order", "Purchase Orders"),
            ("facility_maintenance", "Maintenance (>₹2.5k)"),
            ("fee_refund", "Fee Refunds"),
            ("room_change", "Room Transfers"),
            ("staff_leave", "Staff Leaves"),
            ("student_leave", "Student Leaves"),
        ]
        if self.selected_approval_filter == "All":
            approvals = all_approvals
        else:
            approvals = [a for a in all_approvals if a.get("type") == self.selected_approval_filter]

        total_cnt = len(all_approvals)
        high_cnt = sum(1 for a in all_approvals if a.get("priority") == "High")
        total_val = sum(a.get("amount", 0.0) for a in all_approvals)

        filter_chips = ft.Row(
            controls=[
                ft.Container(
                    content=ft.Text(
                        f"{lbl} ({len(all_approvals) if k == 'All' else sum(1 for a in all_approvals if a.get('type') == k)})",
                        size=10,
                        weight=ft.FontWeight.BOLD if self.selected_approval_filter == k else ft.FontWeight.NORMAL,
                        color=ft.Colors.WHITE if self.selected_approval_filter == k else colors["text_muted"],
                    ),
                    padding=ft.Padding.symmetric(horizontal=10, vertical=5),
                    border_radius=14,
                    bgcolor=ft.Colors.INDIGO_600 if self.selected_approval_filter == k else colors["surface_alt"],
                    border=ft.Border.all(1, ft.Colors.INDIGO_600 if self.selected_approval_filter == k else colors["border"]),
                    ink=True,
                    on_click=lambda _, fk=k: self._set_approval_filter(fk),
                )
                for k, lbl in filter_opts
            ],
            spacing=6,
            scroll=ft.ScrollMode.AUTO,
        )

        # Header summary row
        summary_row = ft.ResponsiveRow(
            controls=[
                ft.Container(
                    content=ft.Row([
                        ft.Icon(ft.Icons.PENDING_ACTIONS_ROUNDED, size=24, color=ft.Colors.AMBER_600),
                        ft.Column([
                            ft.Text("Pending Approvals", size=11, color=colors["text_muted"]),
                            ft.Text(f"{total_cnt} Requests", size=18, weight=ft.FontWeight.BOLD, color=colors["text"]),
                        ], spacing=1),
                    ], spacing=12),
                    padding=14,
                    border_radius=10,
                    bgcolor=colors["surface"],
                    border=ft.Border.all(1, colors["border"]),
                    col={"xs": 12, "sm": 4},
                ),
                ft.Container(
                    content=ft.Row([
                        ft.Icon(ft.Icons.PRIORITY_HIGH_ROUNDED, size=24, color=ft.Colors.RED_500),
                        ft.Column([
                            ft.Text("High Priority", size=11, color=colors["text_muted"]),
                            ft.Text(f"{high_cnt} Critical", size=18, weight=ft.FontWeight.BOLD, color=ft.Colors.RED_500),
                        ], spacing=1),
                    ], spacing=12),
                    padding=14,
                    border_radius=10,
                    bgcolor=colors["surface"],
                    border=ft.Border.all(1, colors["border"]),
                    col={"xs": 12, "sm": 4},
                ),
                ft.Container(
                    content=ft.Row([
                        ft.Icon(ft.Icons.ACCOUNT_BALANCE_WALLET_ROUNDED, size=24, color=ft.Colors.GREEN_600),
                        ft.Column([
                            ft.Text("Requested Value", size=11, color=colors["text_muted"]),
                            ft.Text(f"₹{total_val:,.2f}", size=18, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_600),
                        ], spacing=1),
                    ], spacing=12),
                    padding=14,
                    border_radius=10,
                    bgcolor=colors["surface"],
                    border=ft.Border.all(1, colors["border"]),
                    col={"xs": 12, "sm": 4},
                ),
            ],
            spacing=10,
        )

        if not approvals:
            empty_state = ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Icon(ft.Icons.CHECK_CIRCLE_OUTLINE_ROUNDED, size=48, color=ft.Colors.GREEN_500),
                        ft.Text("All Departmental Approvals Up to Date", size=16, weight=ft.FontWeight.BOLD, color=colors["text"]),
                        ft.Text("There are no pending purchase orders, leave requests, or high-value repairs awaiting review.", size=12, color=colors["text_muted"]),
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=8,
                ),
                padding=40,
                alignment=ft.Alignment.CENTER,
                border_radius=12,
                bgcolor=colors["surface"],
                border=ft.Border.all(1, colors["border"]),
            )
            return ft.Column([summary_row, filter_chips, ft.Container(height=6), empty_state], spacing=10)

        # Cards list
        approval_cards = []
        for app in approvals:
            a_type = app.get("type", "general")
            a_id = app.get("id")
            title = app.get("title", "Request")
            subtitle = app.get("subtitle", "")
            req_by = app.get("requested_by", "Staff")
            prio = app.get("priority", "Medium")

            prio_color = ft.Colors.RED_500 if prio == "High" else (ft.Colors.AMBER_500 if prio == "Medium" else ft.Colors.BLUE_400)
            icon_map = {
                "purchase_order": ft.Icons.SHOPPING_BAG_ROUNDED,
                "fee_refund": ft.Icons.CURRENCY_RUPEE_ROUNDED,
                "room_change": ft.Icons.SWAP_HORIZ_ROUNDED,
                "facility_maintenance": ft.Icons.BUILD_ROUNDED,
                "staff_leave": ft.Icons.BADGE_ROUNDED,
                "student_leave": ft.Icons.TIME_TO_LEAVE_ROUNDED,
            }

            card = ft.Container(
                content=ft.Row(
                    controls=[
                        ft.Container(
                            content=ft.Icon(
                                icon_map.get(a_type, ft.Icons.CHECKLIST_ROUNDED),
                                color=prio_color,
                                size=22,
                            ),
                            width=42,
                            height=42,
                            border_radius=8,
                            bgcolor=ft.Colors.with_opacity(0.12, prio_color),
                            alignment=ft.Alignment.CENTER,
                        ),
                        ft.Column(
                            controls=[
                                ft.Row([
                                    ft.Text(title, size=13, weight=ft.FontWeight.BOLD, color=colors["text"]),
                                    ft.Container(
                                        content=ft.Text(f"{prio} Priority", size=9.5, weight=ft.FontWeight.BOLD, color=prio_color),
                                        padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                                        border_radius=4,
                                        bgcolor=ft.Colors.with_opacity(0.12, prio_color),
                                    ),
                                ], spacing=8),
                                ft.Text(subtitle, size=11, color=colors["text_muted"]),
                                ft.Text(f"Requester: {req_by}", size=10, color=colors["text_muted"]),
                            ],
                            spacing=3,
                            expand=True,
                        ),
                        ft.Row(
                            controls=[
                                ft.FilledButton(
                                    content=ft.Row([ft.Icon(ft.Icons.CHECK_ROUNDED, size=14), ft.Text("Approve", size=11)], spacing=4),
                                    style=ft.ButtonStyle(
                                        bgcolor=ft.Colors.GREEN_600,
                                        color=ft.Colors.WHITE,
                                        shape=ft.RoundedRectangleBorder(radius=6),
                                        padding=ft.Padding.symmetric(horizontal=12, vertical=6),
                                    ),
                                    on_click=lambda _, it=app: self._open_process_approval_dialog(it, "Approved", colors),
                                ),
                                ft.OutlinedButton(
                                    content=ft.Row([ft.Icon(ft.Icons.CLOSE_ROUNDED, size=14), ft.Text("Reject", size=11)], spacing=4),
                                    style=ft.ButtonStyle(
                                        color=ft.Colors.RED_500,
                                        shape=ft.RoundedRectangleBorder(radius=6),
                                        padding=ft.Padding.symmetric(horizontal=12, vertical=6),
                                    ),
                                    on_click=lambda _, it=app: self._open_process_approval_dialog(it, "Rejected", colors),
                                ),
                            ],
                            spacing=8,
                        ),
                    ],
                    spacing=14,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                padding=14,
                border_radius=10,
                bgcolor=colors["surface"],
                border=ft.Border.all(1, colors["border"]),
            )
            approval_cards.append(card)

        return ft.Column([summary_row, filter_chips, ft.Container(height=6), ft.Column(approval_cards, spacing=8)], spacing=8)

    def _open_process_approval_dialog(self, item: dict, decision: str, colors: dict):
        remarks_field = ft.TextField(
            label="Decision Remarks / Reason (Optional)",
            hint_text=f"Reason for {decision.lower()}ing this request...",
            multiline=True,
            min_lines=2,
            max_lines=3,
            dense=True,
        )

        def _execute(_):
            remarks = remarks_field.value.strip() if remarks_field.value else ""
            success, msg = process_owner_approval(item["type"], item["id"], decision, remarks, actor=self.user)
            self._close_dialog(dlg)
            self._show_toast(msg, is_error=not success)
            if success:
                self.load_data()

        dlg = ft.AlertDialog(
            title=ft.Text(f"Confirm {decision} Request", weight=ft.FontWeight.BOLD),
            content=ft.Column([
                ft.Text(f"Are you sure you want to mark this request as {decision.upper()}?"),
                ft.Text(f"{item.get('title')}", weight=ft.FontWeight.BOLD, size=12),
                ft.Container(height=6),
                remarks_field,
            ], tight=True, spacing=6, width=420),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dialog(dlg)),
                ft.FilledButton(
                    f"Confirm {decision}",
                    style=ft.ButtonStyle(
                        bgcolor=ft.Colors.GREEN_600 if decision == "Approved" else ft.Colors.RED_600,
                        color=ft.Colors.WHITE,
                    ),
                    on_click=_execute,
                ),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        self._open_dialog(dlg)

    # ── Phase 9: Department Performance Scorecards Tab ────────────────────────
    def _build_department_scorecards_tab(self, colors: dict) -> ft.Control:
        try:
            sc = get_owner_department_scorecards(actor=self.user)
        except Exception:
            sc = {}

        tiles = []
        domains = [
            ("maintenance", "Facility Maintenance", ft.Icons.HANDYMAN_ROUNDED, ft.Colors.BLUE_600,
             f"{sc.get('maintenance', {}).get('resolution_rate', 0)}% Resolution Rate",
             f"Total Tickets: {sc.get('maintenance', {}).get('total_tickets', 0)} | Resolved: {sc.get('maintenance', {}).get('resolved_tickets', 0)}",
             sc.get('maintenance', {}).get('health_status', 'Good'), "Maintenance"),
            ("housekeeping", "Housekeeping & Hygiene", ft.Icons.CLEANING_SERVICES_ROUNDED, ft.Colors.CYAN_600,
             f"{sc.get('housekeeping', {}).get('completion_rate', 0)}% Completion",
             f"Total Cleaning Tasks: {sc.get('housekeeping', {}).get('total_tasks', 0)}",
             sc.get('housekeeping', {}).get('health_status', 'Good'), "Task Checklists"),
            ("mess", "Mess & Dining Operations", ft.Icons.RESTAURANT_ROUNDED, ft.Colors.AMBER_600,
             f"★ {sc.get('mess', {}).get('average_rating', 4.2)} / 5.0 Rating",
             f"Active Diets: {sc.get('mess', {}).get('active_special_diets', 0)}",
             sc.get('mess', {}).get('health_status', 'Good'), "Mess & Dining"),
            ("accounts", "Accounts & Billing", ft.Icons.ACCOUNT_BALANCE_WALLET_ROUNDED, ft.Colors.GREEN_600,
             f"{sc.get('accounts', {}).get('collection_efficiency', 0)}% Collection Rate",
             "Liquidity & Payment Flow",
             sc.get('accounts', {}).get('health_status', 'Good'), "Financial Management"),
            ("security", "Security & Gatehouse", ft.Icons.DOOR_SLIDING_ROUNDED, ft.Colors.DEEP_PURPLE_500,
             f"{sc.get('security', {}).get('today_visitors', 0)} Visitors Today",
             f"Active Inside: {sc.get('security', {}).get('active_visitors_inside', 0)} | Incidents: {sc.get('security', {}).get('recent_incidents', 0)}",
             sc.get('security', {}).get('health_status', 'Good'), "Visitor Log"),
            ("hr", "Human Resources", ft.Icons.BADGE_ROUNDED, ft.Colors.INDIGO_600,
             f"{sc.get('hr', {}).get('active_staff_strength', 0)} Staff Members",
             f"On Duty Today: {sc.get('hr', {}).get('on_duty_today', 0)}",
             sc.get('hr', {}).get('health_status', 'Good'), "Staff Management"),
            ("reception", "Front Desk & Admissions", ft.Icons.CONTACT_SUPPORT_ROUNDED, ft.Colors.TEAL_600,
             f"{sc.get('reception', {}).get('pending_enquiries', 0)} Inquiries",
             f"Undelivered Parcels: {sc.get('reception', {}).get('undelivered_parcels', 0)}",
             sc.get('reception', {}).get('health_status', 'Good'), "Enquiries"),
            ("inventory", "Store & Asset Inventory", ft.Icons.INVENTORY_2_ROUNDED, ft.Colors.ORANGE_600,
             f"{sc.get('inventory', {}).get('low_stock_warnings', 0)} Low Stock Alerts",
             f"Pending Purchase Orders: {sc.get('inventory', {}).get('pending_purchase_orders', 0)}",
             sc.get('inventory', {}).get('health_status', 'Good'), "Store Inventory"),
        ]

        for key, title, icon, accent, metric_str, sub_str, status_str, nav_tgt in domains:
            stat_color = ft.Colors.GREEN_600 if "Good" in status_str or "Optimal" in status_str or "Excellent" in status_str or "Secure" in status_str else ft.Colors.AMBER_600

            tile = ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Row([
                            ft.Container(
                                content=ft.Icon(icon, size=18, color=accent),
                                width=36,
                                height=36,
                                border_radius=8,
                                bgcolor=ft.Colors.with_opacity(0.12, accent),
                                alignment=ft.Alignment.CENTER,
                            ),
                            ft.Column([
                                ft.Text(title, size=12, weight=ft.FontWeight.BOLD, color=colors["text"]),
                                ft.Container(
                                    content=ft.Text(status_str, size=9, weight=ft.FontWeight.BOLD, color=stat_color),
                                    padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                                    border_radius=4,
                                    bgcolor=ft.Colors.with_opacity(0.12, stat_color),
                                ),
                            ], spacing=2, expand=True),
                        ], spacing=10),
                        ft.Container(height=4),
                        ft.Text(metric_str, size=15, weight=ft.FontWeight.BOLD, color=colors["text"]),
                        ft.Text(sub_str, size=10, color=colors["text_muted"]),
                    ],
                    spacing=3,
                ),
                padding=14,
                border_radius=10,
                bgcolor=colors["surface"],
                border=ft.Border.all(1, colors["border"]),
                col={"xs": 12, "sm": 6, "md": 3},
                ink=True,
                on_click=lambda _, tgt=nav_tgt: self.on_navigate(tgt) if self.on_navigate else None,
            )
            tiles.append(tile)

        try:
            rankings = get_department_performance_ranking(actor=self.user)
        except Exception:
            rankings = []

        rank_rows = []
        for idx, rk in enumerate(rankings):
            sc_val = float(rk.get("score", 0.0))
            sc_col = ft.Colors.GREEN_600 if sc_val >= 85 else (ft.Colors.AMBER_600 if sc_val >= 65 else ft.Colors.RED_500)
            rank_rows.append(
                ft.Container(
                    content=ft.Row([
                        ft.Container(
                            content=ft.Text(f"#{idx + 1}", size=11, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                            width=28,
                            height=28,
                            border_radius=14,
                            bgcolor=sc_col,
                            alignment=ft.Alignment.CENTER,
                        ),
                        ft.Column([
                            ft.Text(rk.get("department", ""), size=12, weight=ft.FontWeight.BOLD, color=colors["text"]),
                            ft.Text(rk.get("kpi", ""), size=10.5, color=colors["text_muted"]),
                        ], spacing=1, expand=True),
                        ft.Text(f"{sc_val:.1f} / 100", size=12, weight=ft.FontWeight.BOLD, color=sc_col),
                        ft.Container(
                            content=ft.Text(rk.get("status", ""), size=9.5, weight=ft.FontWeight.BOLD, color=sc_col),
                            padding=ft.Padding.symmetric(horizontal=8, vertical=3),
                            border_radius=6,
                            bgcolor=ft.Colors.with_opacity(0.12, sc_col),
                        ),
                    ], spacing=10, vertical_alignment=ft.CrossAxisAlignment.CENTER),
                    padding=10,
                    border_radius=8,
                    bgcolor=colors["surface_alt"],
                    border=ft.Border.all(1, colors["border"]),
                )
            )

        ranking_card = ft.Container(
            content=ft.Column([
                ft.Row([
                    ft.Icon(ft.Icons.LEADERBOARD_ROUNDED, size=18, color=ft.Colors.INDIGO_600),
                    ft.Text("Live Department Performance Leaderboard (Real Database KPIs)", size=13, weight=ft.FontWeight.BOLD, color=colors["text"]),
                ], spacing=8),
                ft.Column(rank_rows, spacing=6) if rank_rows else ft.Text("No ranking metrics available.", size=11, color=colors["text_muted"]),
            ], spacing=10),
            padding=14,
            border_radius=12,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, colors["border"]),
        )

        return ft.Column([
            ft.ResponsiveRow(controls=tiles, spacing=10),
            ft.Container(height=6),
            ranking_card,
        ], spacing=8)

    # ── Phase 9: Critical Alerts Card for Dashboard Overview ─────────────────
    def _build_critical_alerts_card(self, colors: dict, is_dark: bool) -> ft.Control:
        try:
            alerts = get_owner_critical_alerts(actor=self.user)
        except Exception:
            alerts = []

        if not alerts:
            return None

        alert_items = []
        for al in alerts[:3]:
            cat = al.get("category", "Alert")
            title = al.get("title", "")
            desc = al.get("description", "")
            tgt = al.get("action_target", "Dashboard")

            item = ft.Container(
                content=ft.Row(
                    controls=[
                        ft.Icon(ft.Icons.WARNING_AMBER_ROUNDED, color=ft.Colors.AMBER_400, size=18),
                        ft.Column([
                            ft.Text(title, size=11.5, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                            ft.Text(desc, size=10, color=ft.Colors.WHITE_70),
                        ], spacing=1, expand=True),
                        ft.TextButton(
                            "Resolve",
                            style=ft.ButtonStyle(color=ft.Colors.AMBER_300),
                            on_click=lambda _, t=tgt: self.on_navigate(t) if self.on_navigate else None,
                        ),
                    ],
                    spacing=8,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                padding=ft.Padding.symmetric(horizontal=10, vertical=6),
                border_radius=6,
                bgcolor=ft.Colors.with_opacity(0.18, ft.Colors.BLACK),
            )
            alert_items.append(item)

        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row([
                        ft.Icon(ft.Icons.NOTIFICATIONS_ACTIVE_ROUNDED, color=ft.Colors.AMBER_400, size=18),
                        ft.Text(f"Critical Hostel Escalations & Bottlenecks ({len(alerts)} Action Items)", size=12.5, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                    ], spacing=8),
                    ft.Column(alert_items, spacing=6),
                ],
                spacing=8,
            ),
            padding=14,
            border_radius=12,
            bgcolor=ft.Colors.RED_900 if is_dark else ft.Colors.RED_800,
            border=ft.Border.all(1.5, ft.Colors.RED_400),
        )

    # ── Phase 1: 12-Department Command Hub ───────────────────────────────────
    def _build_department_hub_tab(self, colors: dict, is_dark: bool) -> ft.Control:
        departments = [
            (
                "Executive Administration",
                "Owner / Executive Suite",
                "Hostel capital, financial audits, departmental budgets, executive approvals, and strategy.",
                ft.Icons.WORKSPACE_PREMIUM_ROUNDED,
                ft.Colors.AMBER_700,
                "Dashboard",
                "Executive Desk",
                "Active • Super Admin",
            ),
            (
                "Chief Warden Administration",
                "Warden / Admin Office",
                "Student admissions, room allocations, discipline, night attendance, and hostel rules.",
                ft.Icons.ADMIN_PANEL_SETTINGS_ROUNDED,
                ft.Colors.INDIGO_600,
                "Students",
                "Open Admin Desk",
                "Active • 24/7 Watch",
            ),
            (
                "Finance & Accounting",
                "Accountant / Cashier",
                "Fee collection, fee receipts, payment reconciliation, vendor vouchers, and ledgers.",
                ft.Icons.ACCOUNT_BALANCE_WALLET_ROUNDED,
                ft.Colors.GREEN_600,
                "Accountant Desk",
                "Open Finance Desk",
                "Active • Verified",
            ),
            (
                "Front Desk & Admissions",
                "Receptionist Desk",
                "Visitor check-ins, admission inquiries, student key issuance, and mail/package logs.",
                ft.Icons.SUPPORT_AGENT_ROUNDED,
                ft.Colors.PURPLE_600,
                "Reception Desk",
                "Open Front Desk",
                "Active • Shift In-Duty",
            ),
            (
                "Campus Security & Guard",
                "Security Gate Control",
                "Student gate passes, entry/exit logs, perimeter watch, night checks, and incident reports.",
                ft.Icons.SHIELD_ROUNDED,
                ft.Colors.RED_600,
                "Security Desk",
                "Open Gate Control",
                "Active • Gate Armed",
            ),
            (
                "Facility Maintenance",
                "Maintenance Supervisor",
                "Electrical, plumbing, carpentry work orders, asset repair SLAs, and vendor work orders.",
                ft.Icons.HANDYMAN_ROUNDED,
                ft.Colors.ORANGE_600,
                "Maintenance Desk",
                "Open Maintenance",
                "Active • On-Call",
            ),
            (
                "Housekeeping & Hygiene",
                "Housekeeping Manager",
                "Daily room cleaning, sanitization logs, washroom inspections, and waste disposal.",
                ft.Icons.CLEANING_SERVICES_ROUNDED,
                ft.Colors.TEAL_600,
                "Housekeeping Desk",
                "Open Housekeeping",
                "Active • Rostered",
            ),
            (
                "Mess & Food Services",
                "Mess / Catering Manager",
                "Weekly meal rosters, kitchen pantry stock, meal attendance, and student dining ratings.",
                ft.Icons.RESTAURANT_ROUNDED,
                ft.Colors.CYAN_700,
                "Mess & Dining",
                "Open Dining Desk",
                "Active • In-Service",
            ),
            (
                "Human Resources & Payroll",
                "HR / Staff Operations",
                "Staff directory, biometric attendance, duty shifts, leave requests, and payroll generation.",
                ft.Icons.PEOPLE_ALT_ROUNDED,
                ft.Colors.BLUE_600,
                "HR & Payroll",
                "Open HR Desk",
                "Active • Staff Rostered",
            ),
            (
                "Store & Material Inventory",
                "Inventory / Store Keeper",
                "Hostel consumables, asset catalog, stock threshold alerts, and purchase orders.",
                ft.Icons.INVENTORY_2_ROUNDED,
                ft.Colors.AMBER_800,
                "Inventory & Store",
                "Open Store Desk",
                "Active • In-Stock",
            ),
            (
                "Student Resident Portal",
                "Resident Student Desk",
                "Bed allocation view, digital fee slips, maintenance complaint logging, and gate pass requests.",
                ft.Icons.SCHOOL_ROUNDED,
                ft.Colors.LIGHT_BLUE_700,
                "Student Portal",
                "Open Student View",
                "Active • Self-Service",
            ),
            (
                "Parent / Guardian Portal",
                "Guardian Oversight",
                "Student attendance summaries, fee payment records, discipline notices, and leaves.",
                ft.Icons.FAMILY_RESTROOM_ROUNDED,
                ft.Colors.DEEP_PURPLE_600,
                "Parent Portal",
                "Open Parent View",
                "Active • Verified",
            ),
        ]

        cards = []
        for name, role_title, desc, icon, accent, nav_route, btn_label, stat in departments:
            card = ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Row(
                            controls=[
                                ft.Container(
                                    content=ft.Icon(icon, size=20, color=accent),
                                    width=40,
                                    height=40,
                                    border_radius=10,
                                    bgcolor=ft.Colors.with_opacity(0.12, accent),
                                    alignment=ft.Alignment.CENTER,
                                ),
                                ft.Column(
                                    controls=[
                                        ft.Text(name, size=13, weight=ft.FontWeight.BOLD, color=colors["text"]),
                                        ft.Text(role_title, size=11, weight=ft.FontWeight.W_500, color=accent),
                                    ],
                                    spacing=1,
                                    expand=True,
                                ),
                                ft.Container(
                                    content=ft.Text(stat, size=9.5, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_600),
                                    padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                                    border_radius=4,
                                    bgcolor=ft.Colors.with_opacity(0.12, ft.Colors.GREEN_600),
                                ),
                            ],
                            spacing=10,
                            vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        ),
                        ft.Container(height=4),
                        ft.Text(desc, size=11, color=colors["text_muted"], max_lines=2, overflow=ft.TextOverflow.ELLIPSIS),
                        ft.Container(expand=True),
                        ft.FilledButton(
                            content=ft.Row([
                                ft.Text(btn_label, size=11, weight=ft.FontWeight.BOLD),
                                ft.Icon(ft.Icons.ARROW_FORWARD_ROUNDED, size=14),
                            ], spacing=4, tight=True),
                            style=ft.ButtonStyle(
                                bgcolor=accent,
                                color=ft.Colors.WHITE,
                                shape=ft.RoundedRectangleBorder(radius=8),
                                padding=ft.Padding.symmetric(horizontal=12, vertical=8),
                            ),
                            on_click=lambda _, r=nav_route: self.on_navigate(r) if self.on_navigate else None,
                        ),
                    ],
                    spacing=6,
                ),
                padding=16,
                border_radius=12,
                bgcolor=colors["surface"],
                border=ft.Border.all(1, colors["border"]),
                col={"xs": 12, "sm": 6, "md": 4},
                height=185,
            )
            cards.append(card)

        info_banner = ft.Container(
            content=ft.Row([
                ft.Icon(ft.Icons.HUB_ROUNDED, color=ft.Colors.INDIGO_400, size=20),
                ft.Text(
                    "Centralized Executive Department Switching: You can launch and manage any of the 12 specialized departmental workspaces directly without logging out.",
                    size=11.5,
                    color=colors["text"],
                    expand=True,
                ),
            ], spacing=10),
            padding=12,
            border_radius=8,
            bgcolor=colors["surface_alt"],
            border=ft.Border.all(1, colors["border"]),
        )

        return ft.Column([
            info_banner,
            ft.Container(height=8),
            ft.ResponsiveRow(controls=cards, spacing=14),
        ], spacing=10)

    # ── Phase 2: Enterprise User & Access Management Tab ─────────────────────
    def _build_user_management_tab(self, colors: dict, is_dark: bool) -> ft.Control:
        search_field = ft.TextField(
            hint_text="Search staff by username, name, or phone...",
            prefix_icon=ft.Icons.SEARCH_ROUNDED,
            dense=True,
            expand=True,
            text_size=12,
        )

        role_filter_dropdown = ft.Dropdown(
            label="Role Filter",
            value="All Roles",
            options=[
                ft.dropdown.Option("All Roles"),
                ft.dropdown.Option("admin", "Admin / Chief Warden"),
                ft.dropdown.Option("accountant", "Accountant"),
                ft.dropdown.Option("receptionist", "Receptionist"),
                ft.dropdown.Option("guard", "Security Guard"),
                ft.dropdown.Option("maint_supervisor", "Maintenance Supervisor"),
                ft.dropdown.Option("housekeeping", "Housekeeping Manager"),
                ft.dropdown.Option("mess_manager", "Mess Manager"),
                ft.dropdown.Option("hr_manager", "HR Manager"),
                ft.dropdown.Option("inventory", "Inventory Manager"),
                ft.dropdown.Option("student", "Student"),
                ft.dropdown.Option("parent", "Parent"),
            ],
            dense=True,
            width=220,
        )

        user_table_container = ft.Column(spacing=8)

        def _refresh_user_list():
            r_val = role_filter_dropdown.value
            r_filter = None if r_val in (None, "All Roles") else r_val
            s_val = search_field.value or ""
            users = get_all_system_users(role_filter=r_filter, search_term=s_val, actor=self.user)

            if not users:
                user_table_container.controls = [
                    ft.Container(
                        content=ft.Column([
                            ft.Icon(ft.Icons.PERSON_OFF_ROUNDED, size=40, color=colors["text_muted"]),
                            ft.Text("No accounts found matching search filters.", size=13, color=colors["text_muted"]),
                        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=6),
                        padding=40,
                        alignment=ft.Alignment.CENTER,
                    )
                ]
            else:
                user_cards = []
                for u in users:
                    u_id = u["id"]
                    u_name = u["username"]
                    u_fullname = u["full_name"]
                    u_role = u["role"]
                    u_phone = u["phone"]
                    u_active = u["is_active"]

                    status_color = ft.Colors.GREEN_600 if u_active else ft.Colors.RED_500
                    status_text = "Active" if u_active else "Suspended"

                    role_color_map = {
                        "owner": ft.Colors.AMBER_700,
                        "admin": ft.Colors.INDIGO_600,
                        "accountant": ft.Colors.GREEN_600,
                        "receptionist": ft.Colors.PURPLE_600,
                        "guard": ft.Colors.RED_600,
                        "maint_supervisor": ft.Colors.ORANGE_600,
                        "housekeeping": ft.Colors.TEAL_600,
                        "mess_manager": ft.Colors.CYAN_700,
                        "hr_manager": ft.Colors.BLUE_600,
                        "inventory": ft.Colors.AMBER_800,
                        "student": ft.Colors.LIGHT_BLUE_700,
                        "parent": ft.Colors.DEEP_PURPLE_600,
                    }
                    r_col = role_color_map.get(u_role, ft.Colors.GREY_600)

                    row_card = ft.Container(
                        content=ft.Row(
                            controls=[
                                ft.Container(
                                    content=ft.Text(str(u_id), size=11, weight=ft.FontWeight.BOLD, color=colors["text_muted"]),
                                    width=32,
                                ),
                                ft.Column(
                                    controls=[
                                        ft.Text(u_fullname, size=12.5, weight=ft.FontWeight.BOLD, color=colors["text"]),
                                        ft.Text(f"@{u_name} • Phone: {u_phone}", size=11, color=colors["text_muted"]),
                                    ],
                                    spacing=2,
                                    expand=True,
                                ),
                                ft.Container(
                                    content=ft.Text(u_role.upper(), size=9.5, weight=ft.FontWeight.BOLD, color=r_col),
                                    padding=ft.Padding.symmetric(horizontal=8, vertical=3),
                                    border_radius=4,
                                    bgcolor=ft.Colors.with_opacity(0.12, r_col),
                                ),
                                ft.Container(
                                    content=ft.Text(status_text, size=9.5, weight=ft.FontWeight.BOLD, color=status_color),
                                    padding=ft.Padding.symmetric(horizontal=8, vertical=3),
                                    border_radius=4,
                                    bgcolor=ft.Colors.with_opacity(0.12, status_color),
                                ),
                                ft.Row([
                                    ft.IconButton(
                                        icon=ft.Icons.BLOCK_ROUNDED if u_active else ft.Icons.CHECK_CIRCLE_ROUNDED,
                                        icon_color=ft.Colors.AMBER_700 if u_active else ft.Colors.GREEN_600,
                                        tooltip="Suspend Account" if u_active else "Activate Account",
                                        icon_size=18,
                                        on_click=lambda _, uid=u_id, act=u_active: self._toggle_user_status(uid, act, _refresh_user_list),
                                    ),
                                    ft.IconButton(
                                        icon=ft.Icons.LOCK_RESET_ROUNDED,
                                        icon_color=ft.Colors.BLUE_600,
                                        tooltip="Reset Password",
                                        icon_size=18,
                                        on_click=lambda _, uid=u_id, uname=u_name: self._open_reset_password_dialog(uid, uname, colors),
                                    ),
                                ], spacing=2),
                            ],
                            spacing=10,
                            vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        ),
                        padding=ft.Padding.symmetric(horizontal=12, vertical=8),
                        border_radius=8,
                        bgcolor=colors["surface"],
                        border=ft.Border.all(1, colors["border"]),
                    )
                    user_cards.append(row_card)
                user_table_container.controls = user_cards
            if self.app_page:
                self.app_page.update()

        search_field.on_submit = lambda _: _refresh_user_list()
        role_filter_dropdown.on_change = lambda _: _refresh_user_list()

        btn_search = ft.FilledButton(
            content=ft.Row([ft.Icon(ft.Icons.SEARCH_ROUNDED, size=14), ft.Text("Filter", size=11)], spacing=4),
            style=ft.ButtonStyle(
                bgcolor=ft.Colors.INDIGO_600,
                color=ft.Colors.WHITE,
                shape=ft.RoundedRectangleBorder(radius=6),
            ),
            on_click=lambda _: _refresh_user_list(),
        )

        btn_add_staff = ft.FilledButton(
            content=ft.Row([ft.Icon(ft.Icons.PERSON_ADD_ROUNDED, size=15), ft.Text("Onboard New Staff", size=11, weight=ft.FontWeight.BOLD)], spacing=5),
            style=ft.ButtonStyle(
                bgcolor=ft.Colors.GREEN_600,
                color=ft.Colors.WHITE,
                shape=ft.RoundedRectangleBorder(radius=6),
            ),
            on_click=lambda _: self._open_add_staff_dialog(colors, _refresh_user_list),
        )

        controls_row = ft.Row([
            search_field,
            role_filter_dropdown,
            btn_search,
            btn_add_staff,
        ], spacing=10)

        _refresh_user_list()

        return ft.Column([
            controls_row,
            ft.Container(height=6),
            user_table_container,
        ], spacing=10)

    def _toggle_user_status(self, user_id: int, current_active: bool, refresh_cb):
        ok, msg = toggle_user_active_status(user_id=user_id, actor=self.user)
        if self.app_page:
            self.app_page.snack_bar = ft.SnackBar(
                content=ft.Text(msg, color=ft.Colors.WHITE),
                bgcolor=ft.Colors.GREEN_700 if ok else ft.Colors.RED_700,
                open=True,
            )
        refresh_cb()

    def _open_reset_password_dialog(self, user_id: int, username: str, colors: dict):
        new_pass_field = ft.TextField(
            label="New Secure Password",
            password=True,
            can_reveal_password=True,
            dense=True,
            text_size=12,
        )

        def _do_reset(_):
            new_pwd = new_pass_field.value or ""
            if len(new_pwd) < 6:
                if self.app_page:
                    self.app_page.snack_bar = ft.SnackBar(ft.Text("Password must be at least 6 characters.", color=ft.Colors.WHITE), bgcolor=ft.Colors.RED_700, open=True)
                    self.app_page.update()
                return
            ok, msg = admin_reset_user_password(user_id=user_id, new_password=new_pwd, actor=self.user)
            if self.app_page:
                dlg.open = False
                self.app_page.snack_bar = ft.SnackBar(
                    content=ft.Text(msg, color=ft.Colors.WHITE),
                    bgcolor=ft.Colors.GREEN_700 if ok else ft.Colors.RED_700,
                    open=True,
                )
                self.app_page.update()

        dlg = ft.AlertDialog(
            title=ft.Text(f"Reset Password for @{username}", size=14, weight=ft.FontWeight.BOLD),
            content=ft.Container(
                content=ft.Column([
                    ft.Text("Assign a new temporary password for this user. System audit trail will log this reset without exposing the password.", size=11, color=colors["text_muted"]),
                    new_pass_field,
                ], spacing=10, tight=True),
                width=380,
            ),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: setattr(dlg, "open", False) or self.app_page.update()),
                ft.FilledButton("Confirm Reset", on_click=_do_reset, style=ft.ButtonStyle(bgcolor=ft.Colors.INDIGO_600, color=ft.Colors.WHITE)),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        if self.app_page:
            self.app_page.dialog = dlg
            dlg.open = True
            self.app_page.update()

    def _open_add_staff_dialog(self, colors: dict, refresh_cb):
        uname_field = ft.TextField(label="Username", dense=True, text_size=12)
        name_field = ft.TextField(label="Full Name", dense=True, text_size=12)
        role_dropdown = ft.Dropdown(
            label="Department Role",
            value="admin",
            options=[
                ft.dropdown.Option("admin", "Admin / Chief Warden"),
                ft.dropdown.Option("accountant", "Accountant"),
                ft.dropdown.Option("receptionist", "Receptionist"),
                ft.dropdown.Option("guard", "Security Guard"),
                ft.dropdown.Option("maint_supervisor", "Maintenance Supervisor"),
                ft.dropdown.Option("housekeeping", "Housekeeping Manager"),
                ft.dropdown.Option("mess_manager", "Mess Manager"),
                ft.dropdown.Option("hr_manager", "HR Manager"),
                ft.dropdown.Option("inventory", "Inventory Manager"),
            ],
            dense=True,
        )
        phone_field = ft.TextField(label="Phone Number (10 Digits)", dense=True, text_size=12)
        email_field = ft.TextField(label="Email Address (Optional)", dense=True, text_size=12)
        pass_field = ft.TextField(label="Initial Password", password=True, can_reveal_password=True, dense=True, text_size=12)

        def _do_create(_):
            ok, msg = create_staff_account(
                username=uname_field.value or "",
                full_name=name_field.value or "",
                role=role_dropdown.value or "admin",
                phone=phone_field.value or "",
                email=email_field.value or "",
                password=pass_field.value or "",
                actor=self.user,
            )
            if self.app_page:
                if ok:
                    dlg.open = False
                    refresh_cb()
                self.app_page.snack_bar = ft.SnackBar(
                    content=ft.Text(msg, color=ft.Colors.WHITE),
                    bgcolor=ft.Colors.GREEN_700 if ok else ft.Colors.RED_700,
                    open=True,
                )
                self.app_page.update()

        dlg = ft.AlertDialog(
            title=ft.Text("Onboard New Hostel Staff Member", size=14, weight=ft.FontWeight.BOLD),
            content=ft.Container(
                content=ft.Column([
                    uname_field,
                    name_field,
                    role_dropdown,
                    phone_field,
                    email_field,
                    pass_field,
                ], spacing=8, tight=True),
                width=420,
            ),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: setattr(dlg, "open", False) or self.app_page.update()),
                ft.FilledButton("Create Account", on_click=_do_create, style=ft.ButtonStyle(bgcolor=ft.Colors.GREEN_600, color=ft.Colors.WHITE)),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        if self.app_page:
            self.app_page.dialog = dlg
            dlg.open = True
            self.app_page.update()

    # ── Phase 3: Emergency & Incident Command Tab ────────────────────────────
    def _build_emergency_command_tab(self, colors: dict, is_dark: bool) -> ft.Control:
        level_dropdown = ft.Dropdown(
            label="Severity Level",
            value="Critical",
            options=[
                ft.dropdown.Option("High", "High Severity"),
                ft.dropdown.Option("Critical", "Critical Emergency"),
            ],
            dense=True,
            width=180,
        )

        incident_dropdown = ft.Dropdown(
            label="Incident Category",
            value="Medical Emergency",
            options=[
                ft.dropdown.Option("Medical Emergency"),
                ft.dropdown.Option("Fire Incident"),
                ft.dropdown.Option("Electrical Hazard"),
                ft.dropdown.Option("Security Alert"),
                ft.dropdown.Option("Infrastructure Breakdown"),
                ft.dropdown.Option("General Emergency Alert"),
            ],
            dense=True,
            width=240,
        )

        message_field = ft.TextField(
            label="Emergency Broadcast Message",
            hint_text="Enter critical incident instructions for all staff and residents...",
            multiline=True,
            min_lines=2,
            max_lines=3,
            dense=True,
            expand=True,
        )

        active_alerts_col = ft.Column(spacing=6)

        def _refresh_alerts():
            alerts = get_active_emergency_alerts(limit=8, actor=self.user)
            if not alerts:
                active_alerts_col.controls = [
                    ft.Container(
                        content=ft.Text("No active emergency alerts recorded. Campus status is normal.", size=12, color=colors["text_muted"]),
                        padding=12,
                    )
                ]
            else:
                items = []
                for a in alerts:
                    sev = a.get("severity", "High")
                    sev_col = ft.Colors.RED_500 if sev == "Critical" else ft.Colors.ORANGE_500
                    items.append(
                        ft.Container(
                            content=ft.Row([
                                ft.Icon(ft.Icons.WARNING_ROUNDED, color=sev_col, size=18),
                                ft.Column([
                                    ft.Row([
                                        ft.Text(a.get("incident_type", "Emergency"), size=12, weight=ft.FontWeight.BOLD, color=colors["text"]),
                                        ft.Container(
                                            content=ft.Text(sev.upper(), size=9, weight=ft.FontWeight.BOLD, color=sev_col),
                                            padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                                            border_radius=4,
                                            bgcolor=ft.Colors.with_opacity(0.12, sev_col),
                                        ),
                                    ], spacing=6),
                                    ft.Text(a.get("message", ""), size=11, color=colors["text"]),
                                    ft.Text(f"Logged by: {a.get('logged_by_name', 'System')} • {a.get('created_at', '')}", size=9.5, color=colors["text_muted"]),
                                ], spacing=2, expand=True),
                            ], spacing=10),
                            padding=10,
                            border_radius=8,
                            bgcolor=colors["surface"],
                            border=ft.Border.all(1, colors["border"]),
                        )
                    )
                active_alerts_col.controls = items
            if self.app_page:
                self.app_page.update()

        def _trigger_broadcast(_):
            msg = message_field.value or ""
            if not msg.strip():
                if self.app_page:
                    self.app_page.snack_bar = ft.SnackBar(ft.Text("Broadcast message cannot be empty.", color=ft.Colors.WHITE), bgcolor=ft.Colors.RED_700, open=True)
                    self.app_page.update()
                return
            ok, res_msg = trigger_emergency_broadcast(
                incident_type=incident_dropdown.value or "General Alert",
                location="Hostel Campus",
                description=msg.strip(),
                severity=level_dropdown.value or "Critical",
                actor=self.user,
            )
            if self.app_page:
                self.app_page.snack_bar = ft.SnackBar(
                    content=ft.Text(res_msg, color=ft.Colors.WHITE),
                    bgcolor=ft.Colors.GREEN_700 if ok else ft.Colors.RED_700,
                    open=True,
                )
            message_field.value = ""
            _refresh_alerts()

        btn_broadcast = ft.FilledButton(
            content=ft.Row([ft.Icon(ft.Icons.CAMPAIGN_ROUNDED, size=16), ft.Text("Broadcast Emergency Alert", size=11, weight=ft.FontWeight.BOLD)], spacing=6),
            style=ft.ButtonStyle(
                bgcolor=ft.Colors.RED_700,
                color=ft.Colors.WHITE,
                shape=ft.RoundedRectangleBorder(radius=8),
                padding=ft.Padding.symmetric(horizontal=14, vertical=10),
            ),
            on_click=_trigger_broadcast,
        )

        dispatch_card = ft.Container(
            content=ft.Column([
                ft.Row([
                    ft.Icon(ft.Icons.REPORT_PROBLEM_ROUNDED, color=ft.Colors.RED_500, size=20),
                    ft.Text("Live Emergency Dispatch & Notification Broadcast", size=13, weight=ft.FontWeight.BOLD, color=colors["text"]),
                ], spacing=8),
                ft.Text("Dispatches high-priority system alerts and SMS push notifications immediately to warden, guards, and resident students.", size=11, color=colors["text_muted"]),
                ft.Row([level_dropdown, incident_dropdown], spacing=10),
                message_field,
                btn_broadcast,
            ], spacing=10),
            padding=16,
            border_radius=10,
            bgcolor=colors["surface"],
            border=ft.Border.all(1.5, ft.Colors.RED_400),
        )

        directory_card = ft.Container(
            content=ft.Column([
                ft.Row([
                    ft.Icon(ft.Icons.LOCAL_PHONE_ROUNDED, color=ft.Colors.INDIGO_500, size=18),
                    ft.Text("Rapid Emergency Response Directory", size=12.5, weight=ft.FontWeight.BOLD, color=colors["text"]),
                ], spacing=8),
                ft.Row([
                    ft.Text("• Chief Warden Desk: +91 98765 43210\n• Main Security Gate: +91 98765 43211", size=11, color=colors["text_muted"]),
                    ft.Text("• Campus Medical Room: +91 98765 43212\n• Facility Maintenance: +91 98765 43213", size=11, color=colors["text_muted"]),
                    ft.Text("• Local Police Station: 100 / 112\n• Fire Emergency Services: 101", size=11, color=colors["text_muted"]),
                ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            ], spacing=8),
            padding=14,
            border_radius=10,
            bgcolor=colors["surface_alt"],
            border=ft.Border.all(1, colors["border"]),
        )

        _refresh_alerts()

        return ft.Column([
            dispatch_card,
            directory_card,
            ft.Text("Recent Emergency & Crisis Incident Logs", size=13, weight=ft.FontWeight.BOLD, color=colors["text"]),
            active_alerts_col,
        ], spacing=12)

    # ── Phase 4: Universal ERP Search & Intelligence Tab ─────────────────────
    def _build_global_search_tab(self, colors: dict, is_dark: bool) -> ft.Control:
        search_input = ft.TextField(
            hint_text="Search by student name, room number, staff account, complaint issue, or inventory item...",
            prefix_icon=ft.Icons.SEARCH_ROUNDED,
            dense=True,
            expand=True,
            text_size=12,
        )

        results_col = ft.Column(spacing=10)

        def _execute_search():
            q = search_input.value or ""
            if not q.strip() or len(q.strip()) < 2:
                results_col.controls = [
                    ft.Container(
                        content=ft.Text("Enter at least 2 characters to perform global cross-system search.", size=12, color=colors["text_muted"]),
                        padding=20,
                    )
                ]
                if self.app_page:
                    self.app_page.update()
                return

            res = execute_global_erp_search(search_query=q.strip(), actor=self.user)
            total = res.get("total_matches", 0)

            sections = [
                ft.Row([
                    ft.Icon(ft.Icons.SAVED_SEARCH_ROUNDED, color=ft.Colors.INDIGO_600, size=20),
                    ft.Text(f"Found {total} matches across Hostel ERP for '{q}'", size=13, weight=ft.FontWeight.BOLD, color=colors["text"]),
                ], spacing=8)
            ]

            def _build_category_box(title, icon, items, render_item_fn):
                if not items:
                    return None
                return ft.Container(
                    content=ft.Column([
                        ft.Row([
                            ft.Icon(icon, size=16, color=ft.Colors.INDIGO_600),
                            ft.Text(f"{title} ({len(items)})", size=12.5, weight=ft.FontWeight.BOLD, color=colors["text"]),
                        ], spacing=6),
                        ft.Column([render_item_fn(it) for it in items], spacing=6),
                    ], spacing=8),
                    padding=14,
                    border_radius=10,
                    bgcolor=colors["surface"],
                    border=ft.Border.all(1, colors["border"]),
                )

            # 1. Students
            box_stu = _build_category_box(
                "Students",
                ft.Icons.SCHOOL_ROUNDED,
                res.get("students", []),
                lambda s: ft.Row([
                    ft.Text(s["name"], size=12, weight=ft.FontWeight.BOLD, color=colors["text"]),
                    ft.Text(f"ID: {s['code']} • Room: {s['room']} • Course: {s['course']}", size=11, color=colors["text_muted"], expand=True),
                    ft.Text(s["status"], size=10, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_600 if s["status"] == "Active" else ft.Colors.ORANGE_600),
                ], spacing=10),
            )
            if box_stu: sections.append(box_stu)

            # 2. Staff
            box_staff = _build_category_box(
                "Hostel Staff & Users",
                ft.Icons.BADGE_ROUNDED,
                res.get("staff", []),
                lambda u: ft.Row([
                    ft.Text(u["name"], size=12, weight=ft.FontWeight.BOLD, color=colors["text"]),
                    ft.Text(f"@{u['username']} • Role: {u['role'].upper()} • Phone: {u['phone']}", size=11, color=colors["text_muted"], expand=True),
                    ft.Text("Active" if u["active"] else "Suspended", size=10, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_600 if u["active"] else ft.Colors.RED_500),
                ], spacing=10),
            )
            if box_staff: sections.append(box_staff)

            # 3. Rooms
            box_rooms = _build_category_box(
                "Rooms & Accommodations",
                ft.Icons.MEETING_ROOM_ROUNDED,
                res.get("rooms", []),
                lambda r: ft.Row([
                    ft.Text(f"Room {r['room_number']}", size=12, weight=ft.FontWeight.BOLD, color=colors["text"]),
                    ft.Text(f"Type: {r['type']} • Capacity: {r['capacity']} beds • Occupied: {r['occupied']}", size=11, color=colors["text_muted"], expand=True),
                    ft.Text(r["status"], size=10, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_600),
                ], spacing=10),
            )
            if box_rooms: sections.append(box_rooms)

            # 4. Complaints
            box_comp = _build_category_box(
                "Complaints & Work Requests",
                ft.Icons.REPORT_ROUNDED,
                res.get("complaints", []),
                lambda c: ft.Row([
                    ft.Text(c["category"], size=12, weight=ft.FontWeight.BOLD, color=colors["text"]),
                    ft.Text(f"{c['desc']} (By {c['student']})", size=11, color=colors["text_muted"], expand=True),
                    ft.Text(f"{c['priority']} • {c['status']}", size=10, weight=ft.FontWeight.BOLD, color=ft.Colors.AMBER_700),
                ], spacing=10),
            )
            if box_comp: sections.append(box_comp)

            # 5. Inventory
            box_inv = _build_category_box(
                "Store Inventory & Consumables",
                ft.Icons.INVENTORY_2_ROUNDED,
                res.get("inventory", []),
                lambda i: ft.Row([
                    ft.Text(i["name"], size=12, weight=ft.FontWeight.BOLD, color=colors["text"]),
                    ft.Text(f"Code: {i['code']} • On Hand: {i['qty']} • Cost: {i['cost']}", size=11, color=colors["text_muted"], expand=True),
                ], spacing=10),
            )
            if box_inv: sections.append(box_inv)

            # 6. Visitors
            box_vis = _build_category_box(
                "Campus Visitor Logs",
                ft.Icons.CO_PRESENT_ROUNDED,
                res.get("visitors", []),
                lambda v: ft.Row([
                    ft.Text(v["name"], size=12, weight=ft.FontWeight.BOLD, color=colors["text"]),
                    ft.Text(f"Purpose: {v['purpose']} • Vehicle: {v['vehicle']} • Entry: {v['entry']}", size=11, color=colors["text_muted"], expand=True),
                    ft.Text(v["status"], size=10, weight=ft.FontWeight.BOLD, color=ft.Colors.BLUE_600),
                ], spacing=10),
            )
            if box_vis: sections.append(box_vis)

            if total == 0:
                sections.append(
                    ft.Container(
                        content=ft.Text(f"No records found matching '{q}'. Try a different search query.", size=12, color=colors["text_muted"]),
                        padding=20,
                    )
                )

            results_col.controls = sections
            if self.app_page:
                self.app_page.update()

        search_input.on_submit = lambda _: _execute_search()

        btn_search = ft.FilledButton(
            content=ft.Row([ft.Icon(ft.Icons.SEARCH_ROUNDED, size=15), ft.Text("Search ERP", size=11, weight=ft.FontWeight.BOLD)], spacing=5),
            style=ft.ButtonStyle(
                bgcolor=ft.Colors.INDIGO_600,
                color=ft.Colors.WHITE,
                shape=ft.RoundedRectangleBorder(radius=6),
                padding=ft.Padding.symmetric(horizontal=16, vertical=10),
            ),
            on_click=lambda _: _execute_search(),
        )

        return ft.Column([
            ft.Row([search_input, btn_search], spacing=10),
            ft.Container(height=8),
            results_col,
        ], spacing=10)

    # ── Phase 4 Financial Intelligence Dialogs ─────────────────────────────────
    def _open_owner_forecast_pnl_dialog(self, colors: dict):
        try:
            fc = get_financial_forecasting(months_ahead=3, actor=self.user)
            pnl = get_monthly_profit_and_loss(actor=self.user)
        except Exception as e:
            self._show_toast(f"Failed loading forecast: {e}", is_error=True)
            return

        fc_rows = [
            ft.Container(
                content=ft.Row([
                    ft.Text(f["month"], size=11.5, weight=ft.FontWeight.BOLD, width=115, color=colors["text"]),
                    ft.Text(f"Rev: ₹{f['projected_revenue']:,.0f}", size=11, color=ft.Colors.GREEN_600, width=115),
                    ft.Text(f"Exp: ₹{f['projected_expenses']:,.0f}", size=11, color=ft.Colors.AMBER_700, width=115),
                    ft.Text(f"Net: ₹{f['projected_net_cashflow']:,.0f} ({f['margin_pct']}%)", size=11, weight=ft.FontWeight.BOLD, color=ft.Colors.INDIGO_600, expand=True),
                ], spacing=8),
                padding=8,
                border_radius=6,
                bgcolor=colors["surface_alt"],
            )
            for f in fc.get("forecast_months", [])
        ]
        pnl_rows = [
            ft.Container(
                content=ft.Row([
                    ft.Text(p["month"], size=11.5, weight=ft.FontWeight.BOLD, width=85, color=colors["text"]),
                    ft.Text(f"Rev: ₹{p['revenue']:,.0f}", size=11, color=ft.Colors.GREEN_600, width=110),
                    ft.Text(f"Exp: ₹{p['expenses']:,.0f}", size=11, color=ft.Colors.AMBER_700, width=110),
                    ft.Text(f"Net: ₹{p['net_profit']:,.0f} ({p['margin_pct']}%)", size=11, weight=ft.FontWeight.BOLD,
                            color=ft.Colors.GREEN_600 if p["net_profit"] >= 0 else ft.Colors.RED_500, expand=True),
                ], spacing=8),
                padding=8,
                border_radius=6,
                bgcolor=colors["surface_alt"],
            )
            for p in pnl[-6:]
        ]

        dlg = ft.AlertDialog(
            title=ft.Text("Executive Financial Forecasting & Monthly P&L", size=15, weight=ft.FontWeight.BOLD),
            content=ft.Container(
                content=ft.Column([
                    ft.Text(f"Active Residents: {fc.get('active_residents', 0)} | Est. Monthly Revenue Base: ₹{fc.get('base_monthly_revenue', 0):,.0f}", size=11, color=colors["text_muted"]),
                    ft.Text("3-Month Cash Flow Forecast (95% collection assumption, 2% inflation):", size=12, weight=ft.FontWeight.BOLD),
                    ft.Column(fc_rows, spacing=4),
                    ft.Divider(height=8),
                    ft.Text("Historical Monthly Profit & Loss Ledger:", size=12, weight=ft.FontWeight.BOLD),
                    ft.Column(pnl_rows, spacing=4) if pnl_rows else ft.Text("No monthly P&L transactions yet.", size=11, color=colors["text_muted"]),
                ], spacing=8, scroll=ft.ScrollMode.AUTO),
                width=540,
                height=380,
            ),
            actions=[ft.TextButton("Close", on_click=lambda _: self._close_dialog(dlg))],
        )
        self._open_dialog(dlg)

    def _open_owner_budget_vs_actual_dialog(self, colors: dict):
        try:
            bva = get_budget_vs_actual_analysis(actor=self.user)
        except Exception as e:
            self._show_toast(f"Failed loading budget variance: {e}", is_error=True)
            return

        items = [
            ft.Container(
                content=ft.Column([
                    ft.Row([
                        ft.Text(row["category"], size=11.5, weight=ft.FontWeight.BOLD, color=colors["text"], expand=True),
                        ft.Text(f"Budget: ₹{row['budget']:,.0f} | Actual: ₹{row['actual']:,.0f}", size=10.5, color=colors["text_muted"]),
                        ft.Container(
                            content=ft.Text(row["status"], size=9.5, weight=ft.FontWeight.BOLD,
                                            color=ft.Colors.RED_500 if row["status"] == "Over Budget" else ft.Colors.GREEN_600),
                            padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                            border_radius=4,
                            bgcolor=ft.Colors.with_opacity(0.12, ft.Colors.RED_500 if row["status"] == "Over Budget" else ft.Colors.GREEN_600),
                        ),
                    ], spacing=6),
                    ft.ProgressBar(value=min(1.0, row.get("utilization_pct", 0) / 100.0),
                                   color=ft.Colors.RED_500 if row["status"] == "Over Budget" else ft.Colors.INDIGO_600,
                                   bgcolor=colors["surface"], height=5, border_radius=3),
                ], spacing=4),
                padding=8,
                border_radius=8,
                bgcolor=colors["surface_alt"],
            )
            for row in bva.get("analysis", [])
        ]

        dlg = ft.AlertDialog(
            title=ft.Text("Department Budget vs. Actual Expense Variance", size=15, weight=ft.FontWeight.BOLD),
            content=ft.Container(
                content=ft.Column([
                    ft.Text(f"Total Budget: ₹{bva.get('total_budget', 0):,.0f} | Actual Spent: ₹{bva.get('total_actual', 0):,.0f} | Variance: ₹{bva.get('total_variance', 0):,.0f}", size=11, weight=ft.FontWeight.BOLD, color=colors["accent"]),
                    ft.Column(items, spacing=6),
                ], spacing=8, scroll=ft.ScrollMode.AUTO),
                width=540,
                height=380,
            ),
            actions=[ft.TextButton("Close", on_click=lambda _: self._close_dialog(dlg))],
        )
        self._open_dialog(dlg)

    def _open_owner_smart_alerts_dialog(self, colors: dict):
        try:
            alerts = get_smart_unusual_expense_alerts(actor=self.user)
        except Exception as e:
            self._show_toast(f"Failed checking smart alerts: {e}", is_error=True)
            return

        rows = [
            ft.Container(
                content=ft.Row([
                    ft.Icon(ft.Icons.WARNING_AMBER_ROUNDED, color=ft.Colors.RED_500 if a["severity"] == "High" else ft.Colors.AMBER_600, size=20),
                    ft.Column([
                        ft.Text(f"{a['title']} ({a['category']})", size=11.5, weight=ft.FontWeight.BOLD, color=colors["text"]),
                        ft.Text(f"Paid to: {a['paid_to']} • {a['expense_date']} • {a['reason']}", size=10, color=colors["text_muted"]),
                    ], spacing=1, expand=True),
                    ft.Text(f"₹{a['amount']:,.0f}", size=12, weight=ft.FontWeight.BOLD, color=ft.Colors.RED_500),
                ], spacing=8),
                padding=8,
                border_radius=8,
                bgcolor=colors["surface_alt"],
            )
            for a in alerts
        ]

        dlg = ft.AlertDialog(
            title=ft.Text("Smart Unusual Expense Anomaly Alerts", size=15, weight=ft.FontWeight.BOLD),
            content=ft.Container(
                content=ft.Column(
                    rows if rows else [ft.Text("No unusual expense threshold breaches detected.", size=12, color=colors["text_muted"])],
                    spacing=6,
                    scroll=ft.ScrollMode.AUTO,
                ),
                width=520,
                height=340,
            ),
            actions=[ft.TextButton("Close", on_click=lambda _: self._close_dialog(dlg))],
        )
        self._open_dialog(dlg)

    def _open_owner_recon_refunds_dialog(self, colors: dict):
        try:
            refunds = get_fee_refund_requests(actor=self.user)
            recons = get_bank_reconciliation_history(actor=self.user)
        except Exception as e:
            self._show_toast(f"Failed loading reconciliation data: {e}", is_error=True)
            return

        bank_field = ft.TextField(label="Current Bank Statement Balance (₹)", value="0", dense=True, expand=True)
        cash_field = ft.TextField(label="Physical Cash Counter Balance (₹)", value="0", dense=True, expand=True)

        def _do_recon(_):
            try:
                b_val = float(bank_field.value or 0)
                c_val = float(cash_field.value or 0)
            except ValueError:
                self._show_toast("Enter valid numeric bank and cash balances.", is_error=True)
                return
            res = reconcile_bank_and_cash(self.user, b_val, c_val, "Owner verification audit")
            self._close_dialog(dlg)
            if res.get("success"):
                self._show_toast(f"Reconciliation logged: {res['status']} (Variance: ₹{res['variance']:,.0f})")
            else:
                self._show_toast(res.get("error", "Reconciliation failed"), is_error=True)

        ref_controls = [
            ft.Container(
                content=ft.Row([
                    ft.Column([
                        ft.Text(f"{r['student_name']} ({r['student_code']}) • ₹{r['amount']:,.0f}", size=11, weight=ft.FontWeight.BOLD),
                        ft.Text(f"Reason: {r['reason']} • {r['status']}", size=9.5, color=colors["text_muted"]),
                    ], expand=True),
                    ft.TextButton("Review in Approvals", on_click=lambda _: (self._close_dialog(dlg), self.on_navigate("Approvals Centre") if self.on_navigate else None)),
                ]),
                padding=6,
                border_radius=6,
                bgcolor=colors["surface_alt"],
            )
            for r in refunds[:6]
        ]
        recon_controls = [
            ft.Container(
                content=ft.Row([
                    ft.Text(rc["date"], size=10.5, width=85),
                    ft.Text(f"Bank: ₹{rc['bank_balance']:,.0f}", size=10.5, width=110),
                    ft.Text(f"Book: ₹{rc['cash_book_balance']:,.0f}", size=10.5, width=110),
                    ft.Text(f"{rc['status']} (₹{rc['difference']:,.0f})", size=10.5, weight=ft.FontWeight.BOLD,
                            color=ft.Colors.GREEN_600 if rc["status"] == "Balanced" else ft.Colors.AMBER_700, expand=True),
                ], spacing=6),
                padding=6,
                border_radius=6,
                bgcolor=colors["surface_alt"],
            )
            for rc in recons[:5]
        ]

        dlg = ft.AlertDialog(
            title=ft.Text("Bank Reconciliation & Fee Refund Monitoring", size=15, weight=ft.FontWeight.BOLD),
            content=ft.Container(
                content=ft.Column([
                    ft.Text("Quick Bank vs Cash-Book Audit:", size=12, weight=ft.FontWeight.BOLD),
                    ft.Row([bank_field, cash_field], spacing=8),
                    ft.FilledButton("Run Reconciliation Audit", on_click=_do_recon),
                    ft.Divider(height=8),
                    ft.Text(f"Recent Reconciliation Logs ({len(recons)}):", size=11.5, weight=ft.FontWeight.BOLD),
                    ft.Column(recon_controls if recon_controls else [ft.Text("No reconciliation logs yet.", size=10.5, color=colors["text_muted"])], spacing=4),
                    ft.Divider(height=8),
                    ft.Text(f"Fee Refund Requests ({len(refunds)}):", size=11.5, weight=ft.FontWeight.BOLD),
                    ft.Column(ref_controls if ref_controls else [ft.Text("No refund requests registered.", size=10.5, color=colors["text_muted"])], spacing=4),
                ], spacing=6, scroll=ft.ScrollMode.AUTO),
                width=560,
                height=410,
            ),
            actions=[ft.TextButton("Close", on_click=lambda _: self._close_dialog(dlg))],
        )
        self._open_dialog(dlg)
