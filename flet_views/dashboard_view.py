"""Modern SaaS Dashboard built with Flet."""

import flet as ft
from datetime import datetime
from database import get_connection
from analytics.dashboard_analytics import get_dashboard_statistics
from services.notification_service import get_unread_count
from utils.role_access import get_menu_for_role
from flet_views.theme import get_colors, build_responsive_table

MENU_ICONS = {
    "Dashboard": ft.Icons.DASHBOARD_ROUNDED,
    "Students": ft.Icons.PEOPLE_ALT_ROUNDED,
    "Rooms": ft.Icons.MEETING_ROOM_ROUNDED,
    "Fees": ft.Icons.PAYMENTS_ROUNDED,
    "Complaints": ft.Icons.CHAT_BUBBLE_OUTLINE_ROUNDED,
    "Attendance": ft.Icons.CHECKLIST_ROUNDED,
    "Feedback": ft.Icons.STAR_BORDER_ROUNDED,
    "Quality Dashboard": ft.Icons.ANALYTICS_ROUNDED,
    "Reports": ft.Icons.SUMMARIZE_ROUNDED,
    "Profile": ft.Icons.ACCOUNT_CIRCLE_ROUNDED,
    "Settings": ft.Icons.SETTINGS_ROUNDED,
    "Notifications": ft.Icons.NOTIFICATIONS_ROUNDED,
    "Gatepass & Logs": ft.Icons.DOOR_SLIDING_ROUNDED,
    "Active Outpass": ft.Icons.DIRECTIONS_WALK_ROUNDED,
    "Visitor Log": ft.Icons.BADGE_ROUNDED,
    "Mess Menu": ft.Icons.RESTAURANT_ROUNDED,
    "Mess & Dining": ft.Icons.RESTAURANT_ROUNDED,
    "Grocery & Inventory": ft.Icons.INVENTORY_ROUNDED,
    "Grocery & Pantry Stock": ft.Icons.INVENTORY_ROUNDED,
    "Meal Headcount & Diets": ft.Icons.HOW_TO_REG_ROUNDED,
    "Dining Reviews & Quality": ft.Icons.REVIEWS_ROUNDED,
    "Kitchen Staff Shifts": ft.Icons.BADGE_ROUNDED,
    "Staff Management": ft.Icons.SUPERVISED_USER_CIRCLE_ROUNDED,
    "Financial Management": ft.Icons.ACCOUNT_BALANCE_WALLET_ROUNDED,
    "Maintenance": ft.Icons.HANDYMAN_ROUNDED,
        "Activity Logs": ft.Icons.HISTORY_ROUNDED,
    # Phase 9 ERP Central Command
    "Approvals Centre": ft.Icons.VERIFIED_ROUNDED,
    "Department Scorecards": ft.Icons.ASSESSMENT_ROUNDED,
    "Operations Checklist": ft.Icons.CHECKLIST_RTL_ROUNDED,
    "Department Tasks": ft.Icons.ASSIGNMENT_ROUNDED,
    # Receptionist Desk
    "Enquiries": ft.Icons.CONTACT_SUPPORT_ROUNDED,
    "Admissions": ft.Icons.HOW_TO_REG_ROUNDED,
    "Visitor Appointments": ft.Icons.EVENT_AVAILABLE_ROUNDED,
    "Room Availability": ft.Icons.MEETING_ROOM_ROUNDED,
    "Parcel Desk": ft.Icons.MARKUNREAD_MAILBOX_ROUNDED,
    "Emergency Directory": ft.Icons.CONTACT_PHONE_ROUNDED,
    # Maintenance Desk
    "Work Orders": ft.Icons.HANDYMAN_ROUNDED,
    "Technicians": ft.Icons.ENGINEERING_ROUNDED,
    "Preventive Schedules": ft.Icons.CALENDAR_MONTH_ROUNDED,
    "Maintenance Costs": ft.Icons.ACCOUNT_BALANCE_WALLET_ROUNDED,
    # Housekeeping Desk
    "Cleaning Schedules": ft.Icons.CLEANING_SERVICES_ROUNDED,
    "Task Checklists": ft.Icons.CHECKLIST_RTL_ROUNDED,
    "Cleanliness Complaints": ft.Icons.REPORT_PROBLEM_ROUNDED,
    "Inspection Reports": ft.Icons.FACT_CHECK_ROUNDED,
    # HR Desk
    "Employee Directory": ft.Icons.BADGE_ROUNDED,
    "Staff Attendance": ft.Icons.SCHEDULE_ROUNDED,
    "Leave Requests": ft.Icons.TIME_TO_LEAVE_ROUNDED,
    "Payroll & Wages": ft.Icons.PAYMENTS_ROUNDED,
    # Inventory Desk
    "Store Inventory": ft.Icons.INVENTORY_2_ROUNDED,
    "Purchase Orders": ft.Icons.SHOPPING_BAG_ROUNDED,
    "Vendor Directory": ft.Icons.STOREFRONT_ROUNDED,
    "Stock Movement": ft.Icons.SWAP_HORIZ_ROUNDED,
    "Low Stock Alerts": ft.Icons.WARNING_AMBER_ROUNDED,
    # Phase 4 Enterprise Features
    "Audit Trail": ft.Icons.SECURITY_ROUNDED,
    "Backup & Recovery": ft.Icons.BACKUP_ROUNDED,
}


class DashboardView(ft.Row):
    def __init__(self, page: ft.Page, user: dict, on_logout):
        super().__init__()
        self.app_page = page
        self.user = user
        self.on_logout = on_logout
        self.expand = True
        self.spacing = 0

        self.current_menu = "Dashboard"
        self.sidebar_buttons = {}

        # Content container where active view renders
        self.content_area = ft.Container(
            expand=True,
            padding=ft.Padding.only(left=16, right=16, top=10, bottom=14),
        )

        self.sidebar = self._build_sidebar()
        self.controls = [self.sidebar, self.content_area]

        self.load_view("Dashboard")

    # ── Sidebar ───────────────────────────────────────────────────────────────
    def _build_sidebar(self) -> ft.Container:
        is_dark = self.app_page.theme_mode == ft.ThemeMode.DARK
        colors = get_colors(is_dark)

        # Brand Logo Pill
        logo = ft.Container(
            content=ft.Row(
                controls=[
                    ft.Container(
                        content=ft.Text("H", size=15, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                        width=34,
                        height=34,
                        border_radius=8,
                        bgcolor=ft.Colors.INDIGO_600,
                        alignment=ft.Alignment.CENTER,
                    ),
                    ft.Column(
                        controls=[
                            ft.Text("Hostel ERP", size=14, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                            ft.Text("Enterprise Suite", size=10.5, color=colors["sidebar_sub"]),
                        ],
                        spacing=0,
                    ),
                ],
                spacing=10,
            ),
            padding=ft.Padding.symmetric(horizontal=10, vertical=10),
        )

        # Navigation items
        menu_items = get_menu_for_role(self.user["role"])
        nav_buttons = []
        for name in menu_items:
            icon = MENU_ICONS.get(name, ft.Icons.CIRCLE)
            is_active = (name == self.current_menu)

            item_controls = [
                ft.Icon(icon, size=18, color=ft.Colors.WHITE if is_active else colors["sidebar_sub"]),
                ft.Text(name, size=12.5, weight=ft.FontWeight.BOLD if is_active else ft.FontWeight.NORMAL,
                    color=ft.Colors.WHITE if is_active else colors["sidebar_sub"],
                    expand=True,
                ),
            ]

            if name == "Notifications":
                try:
                    unread = get_unread_count(self.user["id"], actor=self.user)
                except Exception:
                    unread = 0
                if unread > 0:
                    badge_dot = ft.Container(
                        content=ft.Row(
                            controls=[
                                ft.Container(
                                    width=7,
                                    height=7,
                                    border_radius=4,
                                    bgcolor=ft.Colors.WHITE,
                                ),
                                ft.Text(
                                    str(unread) if unread < 100 else "99+",
                                    size=10.5,
                                    weight=ft.FontWeight.BOLD,
                                    color=ft.Colors.WHITE,
                                ),
                            ],
                            spacing=3,
                            alignment=ft.MainAxisAlignment.CENTER,
                        ),
                        bgcolor=ft.Colors.RED_500,
                        border_radius=10,
                        padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                        alignment=ft.Alignment.CENTER,
                    )
                    item_controls.append(badge_dot)

            btn = ft.Container(
                content=ft.Row(
                    controls=item_controls,
                    spacing=10,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                padding=ft.Padding.symmetric(horizontal=12, vertical=8),
                border_radius=8,
                bgcolor=colors["sidebar_active"] if is_active else ft.Colors.TRANSPARENT,
                ink=True,
                on_click=lambda e, n=name: self._menu_item_clicked(n),
            )
            self.sidebar_buttons[name] = btn
            nav_buttons.append(btn)

        nav_col = ft.Column(
            controls=nav_buttons,
            spacing=3,
            scroll=ft.ScrollMode.AUTO,
            expand=True,
        )

        # User Profile badge at bottom (links to Settings)
        initials = (self.user.get("full_name") or self.user.get("username") or "?")[:2].upper()
        display_name = self.user.get("full_name") or self.user["username"]
        self.user_badge = ft.Container(
            content=ft.Row(
                controls=[
                    ft.Container(
                        content=ft.Text(initials, size=12, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                        width=32,
                        height=32,
                        border_radius=16,
                        bgcolor=ft.Colors.INDIGO_500,
                        alignment=ft.Alignment.CENTER,
                    ),
                    ft.Column(
                        controls=[
                            ft.Text(display_name, size=12, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE, no_wrap=True),
                            ft.Text(self.user["role"].replace("_", " ").title(), size=10, color=colors["sidebar_sub"]),
                        ],
                        spacing=0,
                        expand=True,
                    ),
                ],
                spacing=10,
            ),
            padding=ft.Padding.symmetric(horizontal=12, vertical=10),
            border_radius=10,
            bgcolor=colors["sidebar_active"],
            ink=True,
            on_click=lambda _: self.load_view("Settings"),
        )
        user_badge = self.user_badge

        sidebar_container = ft.Container(
            content=ft.Column(
                controls=[
                    logo,
                    ft.Divider(height=1, color=colors["border"]),
                    ft.Container(height=6),
                    nav_col,
                    ft.Divider(height=1, color=colors["border"]),
                    user_badge,
                ],
                spacing=8,
            ),
            width=225,
            bgcolor=colors["sidebar"],
            padding=ft.Padding.only(left=10, right=10, top=4, bottom=16),
        )

        return sidebar_container

    def _menu_item_clicked(self, name: str):
        self.load_view(name)

    def _update_sidebar_active_state(self):
        is_dark = self.app_page.theme_mode == ft.ThemeMode.DARK
        colors = get_colors(is_dark)

        for name, btn in self.sidebar_buttons.items():
            is_active = (name == self.current_menu)
            row = btn.content
            row.controls[0].color = ft.Colors.WHITE if is_active else colors["sidebar_sub"]
            row.controls[1].color = ft.Colors.WHITE if is_active else colors["sidebar_sub"]
            row.controls[1].weight = ft.FontWeight.BOLD if is_active else ft.FontWeight.NORMAL
            btn.bgcolor = colors["sidebar_active"] if is_active else ft.Colors.TRANSPARENT
        self.app_page.update()

    # ── View Routing ──────────────────────────────────────────────────────────
    def load_view(self, view_name: str):
        self.current_menu = view_name
        self._update_sidebar_active_state()
        self.update_sidebar_badges()

        if view_name == "Dashboard":
            if self.user.get("role") == "student":
                from flet_views.student_dashboard_view import StudentDashboardSubView
                self.content_area.content = StudentDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme)
            elif self.user.get("role") == "owner":
                from flet_views.owner_dashboard_view import OwnerDashboardSubView
                self.content_area.content = OwnerDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme, mode="dashboard")
            elif self.user.get("role") == "accountant":
                from flet_views.accountant_dashboard_view import AccountantDashboardSubView
                self.content_area.content = AccountantDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme)
            elif self.user.get("role") == "parent":
                from flet_views.parent_dashboard_view import ParentDashboardSubView
                self.content_area.content = ParentDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme)
            elif self.user.get("role") == "guard":
                from flet_views.guard_dashboard_view import GuardDashboardSubView
                self.content_area.content = GuardDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme, initial_tab=0)
            elif self.user.get("role") == "mess":
                from flet_views.mess_dashboard_view import MessDashboardSubView
                self.content_area.content = MessDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme)
            elif self.user.get("role") == "receptionist":
                from flet_views.receptionist_dashboard_view import ReceptionistDashboardSubView
                self.content_area.content = ReceptionistDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme, initial_tab=0)
            elif self.user.get("role") == "maintenance_supervisor":
                from flet_views.maintenance_dashboard_view import MaintenanceDashboardSubView
                self.content_area.content = MaintenanceDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme, initial_tab=0)
            elif self.user.get("role") == "housekeeping_manager":
                from flet_views.housekeeping_dashboard_view import HousekeepingDashboardSubView
                self.content_area.content = HousekeepingDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme, initial_tab=0)
            elif self.user.get("role") == "hr_manager":
                from flet_views.hr_dashboard_view import HRDashboardSubView
                self.content_area.content = HRDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme, initial_tab=0)
            elif self.user.get("role") == "inventory_manager":
                from flet_views.inventory_dashboard_view import InventoryDashboardSubView
                self.content_area.content = InventoryDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme, initial_tab=0)
            elif self.user.get("role") == "admin":
                from flet_views.warden_dashboard_view import WardenDashboardSubView
                self.content_area.content = WardenDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme, mode="dashboard")
            else:
                self.content_area.content = self._build_stakeholder_view(self.user.get("role"))
        elif view_name == "Active Outpass":
            from flet_views.guard_dashboard_view import GuardDashboardSubView
            self.content_area.content = GuardDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme, initial_tab=0)
        elif view_name == "Gatepass & Logs":
            from flet_views.guard_dashboard_view import GuardDashboardSubView
            self.content_area.content = GuardDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme, initial_tab=1)
        elif view_name == "Visitor Log":
            from flet_views.guard_dashboard_view import GuardDashboardSubView
            self.content_area.content = GuardDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme, initial_tab=2)
        elif view_name == "Staff Management":
            from flet_views.owner_dashboard_view import OwnerDashboardSubView
            self.content_area.content = OwnerDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme, mode="staff", initial_tab=0)
        elif view_name == "Financial Management":
            from flet_views.owner_dashboard_view import OwnerDashboardSubView
            self.content_area.content = OwnerDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme, mode="financial", initial_tab=1)
        elif view_name == "Maintenance":
            from flet_views.owner_dashboard_view import OwnerDashboardSubView
            self.content_area.content = OwnerDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme, mode="maintenance", initial_tab=2)
        elif view_name == "Activity Logs":
            from flet_views.owner_dashboard_view import OwnerDashboardSubView
            self.content_area.content = OwnerDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme, mode="audit", initial_tab=3)
        elif view_name == "Mess & Dining":
            from flet_views.mess_dashboard_view import MessDashboardSubView
            self.content_area.content = MessDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme)
        elif view_name == "Mess Menu":
            from flet_views.mess_menu_view import MessMenuSubView
            self.content_area.content = MessMenuSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme)
        elif view_name == "Grocery & Pantry Stock":
            from flet_views.mess_dashboard_view import MessDashboardSubView
            self.content_area.content = MessDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme, initial_tab=2, show_tab_bar=False)
        elif view_name == "Meal Headcount & Diets":
            from flet_views.mess_dashboard_view import MessDashboardSubView
            self.content_area.content = MessDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme, initial_tab=3, show_tab_bar=False)
        elif view_name == "Dining Reviews & Quality":
            from flet_views.mess_dashboard_view import MessDashboardSubView
            self.content_area.content = MessDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme, initial_tab=4, show_tab_bar=False)
        elif view_name == "Kitchen Staff Shifts":
            from flet_views.mess_dashboard_view import MessDashboardSubView
            self.content_area.content = MessDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme, initial_tab=5, show_tab_bar=False)
        elif view_name == "Students":
            from flet_views.students_view import StudentsSubView
            self.content_area.content = StudentsSubView(self.app_page, self.user)
        elif view_name == "Rooms":
            from flet_views.rooms_view import RoomsSubView
            self.content_area.content = RoomsSubView(self.app_page, self.user)
        elif view_name == "Fees":
            from flet_views.fees_view import FeesSubView
            self.content_area.content = FeesSubView(self.app_page, self.user)
        elif view_name == "Complaints":
            from flet_views.complaints_view import ComplaintsSubView
            self.content_area.content = ComplaintsSubView(self.app_page, self.user)
        elif view_name == "Attendance":
            from flet_views.attendance_view import AttendanceSubView
            self.content_area.content = AttendanceSubView(self.app_page, self.user)
        elif view_name == "Feedback":
            from flet_views.feedback_view import FeedbackSubView
            self.content_area.content = FeedbackSubView(self.app_page, self.user)
        elif view_name == "Reports":
            from flet_views.reports_view import ReportsSubView
            self.content_area.content = ReportsSubView(self.app_page, self.user)
        elif view_name == "Notifications":
            from flet_views.notifications_view import NotificationsSubView
            self.content_area.content = NotificationsSubView(self.app_page, self.user)
        elif view_name == "Approvals Centre":
            from flet_views.owner_dashboard_view import OwnerDashboardSubView
            self.content_area.content = OwnerDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme, mode="approvals")
        elif view_name == "Department Scorecards":
            from flet_views.owner_dashboard_view import OwnerDashboardSubView
            self.content_area.content = OwnerDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme, mode="scorecards")
        elif view_name == "Operations Checklist":
            self.content_area.content = self._build_operations_checklist_view()
        elif view_name == "Department Tasks":
            self.content_area.content = self._build_department_tasks_view()
        elif view_name == "Quality Dashboard":
            from flet_views.quality_dashboard_view import QualityDashboardSubView
            self.content_area.content = QualityDashboardSubView(self.app_page, self.user)
        # ── Receptionist Subviews ──
        elif view_name == "Enquiries":
            from flet_views.receptionist_dashboard_view import ReceptionistDashboardSubView
            self.content_area.content = ReceptionistDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme, initial_tab=0)
        elif view_name == "Visitor Appointments":
            from flet_views.receptionist_dashboard_view import ReceptionistDashboardSubView
            self.content_area.content = ReceptionistDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme, initial_tab=1)
        elif view_name == "Parcel Desk":
            from flet_views.receptionist_dashboard_view import ReceptionistDashboardSubView
            self.content_area.content = ReceptionistDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme, initial_tab=2)
        elif view_name == "Room Availability":
            from flet_views.receptionist_dashboard_view import ReceptionistDashboardSubView
            self.content_area.content = ReceptionistDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme, initial_tab=3)
        elif view_name == "Emergency Directory":
            from flet_views.receptionist_dashboard_view import ReceptionistDashboardSubView
            self.content_area.content = ReceptionistDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme, initial_tab=4)
        # ── Maintenance Subviews ──
        elif view_name == "Work Orders":
            from flet_views.maintenance_dashboard_view import MaintenanceDashboardSubView
            self.content_area.content = MaintenanceDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme, initial_tab=0)
        elif view_name == "Technicians":
            from flet_views.maintenance_dashboard_view import MaintenanceDashboardSubView
            self.content_area.content = MaintenanceDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme, initial_tab=1)
        elif view_name == "Preventive Schedules":
            from flet_views.maintenance_dashboard_view import MaintenanceDashboardSubView
            self.content_area.content = MaintenanceDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme, initial_tab=2)
        elif view_name == "Maintenance Costs":
            from flet_views.maintenance_dashboard_view import MaintenanceDashboardSubView
            self.content_area.content = MaintenanceDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme, initial_tab=3)
        # ── Housekeeping Subviews ──
        elif view_name == "Cleaning Schedules":
            from flet_views.housekeeping_dashboard_view import HousekeepingDashboardSubView
            self.content_area.content = HousekeepingDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme, initial_tab=0)
        elif view_name == "Task Checklists":
            from flet_views.housekeeping_dashboard_view import HousekeepingDashboardSubView
            self.content_area.content = HousekeepingDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme, initial_tab=1)
        elif view_name == "Cleanliness Complaints":
            from flet_views.housekeeping_dashboard_view import HousekeepingDashboardSubView
            self.content_area.content = HousekeepingDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme, initial_tab=2)
        elif view_name == "Inspection Reports":
            from flet_views.housekeeping_dashboard_view import HousekeepingDashboardSubView
            self.content_area.content = HousekeepingDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme, initial_tab=3)
        # ── HR Subviews ──
        elif view_name == "Employee Directory":
            from flet_views.hr_dashboard_view import HRDashboardSubView
            self.content_area.content = HRDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme, initial_tab=0)
        elif view_name == "Staff Attendance":
            from flet_views.hr_dashboard_view import HRDashboardSubView
            self.content_area.content = HRDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme, initial_tab=1)
        elif view_name == "Leave Requests":
            from flet_views.hr_dashboard_view import HRDashboardSubView
            self.content_area.content = HRDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme, initial_tab=2)
        elif view_name == "Payroll & Wages":
            from flet_views.hr_dashboard_view import HRDashboardSubView
            self.content_area.content = HRDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme, initial_tab=3)
        # ── Inventory Subviews ──
        elif view_name == "Store Inventory":
            from flet_views.inventory_dashboard_view import InventoryDashboardSubView
            self.content_area.content = InventoryDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme, initial_tab=0)
        elif view_name == "Purchase Orders":
            from flet_views.inventory_dashboard_view import InventoryDashboardSubView
            self.content_area.content = InventoryDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme, initial_tab=1)
        elif view_name == "Vendor Directory":
            from flet_views.inventory_dashboard_view import InventoryDashboardSubView
            self.content_area.content = InventoryDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme, initial_tab=2)
        elif view_name == "Stock Movement":
            from flet_views.inventory_dashboard_view import InventoryDashboardSubView
            self.content_area.content = InventoryDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme, initial_tab=3)
        elif view_name == "Low Stock Alerts":
            from flet_views.inventory_dashboard_view import InventoryDashboardSubView
            self.content_area.content = InventoryDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme, initial_tab=4)
        elif view_name in ("Audit Trail", "System Audit"):
            from flet_views.audit_view import AuditSubView
            self.content_area.content = AuditSubView(self.app_page, self.user)
        # ── Owner Central Control Centre Department Desks ──
        elif view_name in ("Department Hub", "Departments", "All Departments", "Operations Hub", "Operations Command"):
            if self.user.get("role") == "admin":
                from flet_views.warden_dashboard_view import WardenDashboardSubView
                self.content_area.content = WardenDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme, mode="departments")
            else:
                from flet_views.owner_dashboard_view import OwnerDashboardSubView
                self.content_area.content = OwnerDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme, mode="departments")
        elif view_name in ("User Management", "Staff Management"):
            from flet_views.owner_dashboard_view import OwnerDashboardSubView
            self.content_area.content = OwnerDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme, mode="users")
        elif view_name in ("Emergency Command", "Emergency Management"):
            from flet_views.owner_dashboard_view import OwnerDashboardSubView
            self.content_area.content = OwnerDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme, mode="emergency")
        elif view_name in ("Global Search", "Universal Search"):
            from flet_views.owner_dashboard_view import OwnerDashboardSubView
            self.content_area.content = OwnerDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme, mode="search")
        elif view_name in ("Accountant Desk", "Accounting Desk", "Finance Desk"):
            from flet_views.accountant_dashboard_view import AccountantDashboardSubView
            self.content_area.content = AccountantDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme)
        elif view_name in ("Reception Desk", "Receptionist Desk"):
            from flet_views.receptionist_dashboard_view import ReceptionistDashboardSubView
            self.content_area.content = ReceptionistDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme, initial_tab=0)
        elif view_name in ("Security Desk", "Security Operations", "Gate Desk"):
            from flet_views.guard_dashboard_view import GuardDashboardSubView
            self.content_area.content = GuardDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme, initial_tab=0)
        elif view_name in ("Maintenance Desk", "Facility Desk"):
            from flet_views.maintenance_dashboard_view import MaintenanceDashboardSubView
            self.content_area.content = MaintenanceDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme, initial_tab=0)
        elif view_name in ("Housekeeping Desk", "Hygiene Desk"):
            from flet_views.housekeeping_dashboard_view import HousekeepingDashboardSubView
            self.content_area.content = HousekeepingDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme, initial_tab=0)
        elif view_name in ("HR Desk", "HR & Payroll", "Workforce Operations"):
            from flet_views.hr_dashboard_view import HRDashboardSubView
            self.content_area.content = HRDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme, initial_tab=0)
        elif view_name in ("Inventory Desk", "Inventory & Store", "Central Store"):
            from flet_views.inventory_dashboard_view import InventoryDashboardSubView
            self.content_area.content = InventoryDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme, initial_tab=0)
        elif view_name in ("Parent Portal", "Guardian Portal"):
            from flet_views.parent_dashboard_view import ParentDashboardSubView
            self.content_area.content = ParentDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme)
        elif view_name in ("Student Portal", "Resident Portal"):
            from flet_views.student_dashboard_view import StudentDashboardSubView
            self.content_area.content = StudentDashboardSubView(self.app_page, self.user, on_navigate=self.load_view, toggle_theme_fn=self.toggle_theme)
        elif view_name in ("Backup & Recovery", "Database Backup", "Backup Center"):
            from flet_views.backup_view import BackupSubView
            self.content_area.content = BackupSubView(self.app_page, self.user)
        elif view_name in ("Profile", "Settings"):
            from flet_views.settings_view import SettingsSubView
            self.content_area.content = SettingsSubView(self.app_page, self.user, self.toggle_theme, on_logout=self.on_logout)
        else:
            self.content_area.content = ft.Text(f"{view_name} page under active development.")

        self.app_page.update()

    def _build_stakeholder_view(self, role: str) -> ft.Container:
        is_dark = self.app_page.theme_mode == ft.ThemeMode.DARK
        colors = get_colors(is_dark)
        role_titles = {
            "receptionist": "Receptionist Desk",
            "maintenance_supervisor": "Maintenance Supervisor Portal",
            "housekeeping_manager": "Housekeeping Management",
            "hr_manager": "HR Management Portal",
            "inventory_manager": "Inventory & Stock Control",
            "medical_officer": "Medical & Health Assistance",
            "transport_manager": "Transport Management",
            "counselor": "Student Counseling Desk",
            "vendor": "Vendor & Supplier Portal",
            "authority": "Regulatory & Safety Inspection",
        }
        title = role_titles.get(role, f"{str(role).replace('_', ' ').title()} Portal")
        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Text(title, size=24, weight=ft.FontWeight.BOLD, color=colors["text"]),
                    ft.Text(f"Logged in as {self.user.get('full_name') or self.user.get('username')}", size=14, color=colors["text_muted"]),
                    ft.Divider(height=20, color=colors["border"]),
                    ft.Container(
                        content=ft.Column(
                            controls=[
                                ft.Icon(ft.Icons.DASHBOARD_CUSTOMIZE_ROUNDED, size=48, color=colors["accent"]),
                                ft.Text(f"{title} module is active in system.", size=16, weight=ft.FontWeight.W_600, color=colors["text"]),
                                ft.Text("Stakeholder account verified with authorized role permissions.", size=13, color=colors["text_muted"]),
                            ],
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                            spacing=12,
                        ),
                        padding=40,
                        alignment=ft.Alignment.CENTER,
                        bgcolor=colors["surface"],
                        border_radius=16,
                        border=ft.Border.all(1, colors["border"]),
                    ),
                ],
                spacing=16,
            ),
            padding=20,
            expand=True,
        )

    def update_sidebar_badges(self):
        btn = self.sidebar_buttons.get("Notifications")
        if not btn:
            return
        is_dark = self.app_page.theme_mode == ft.ThemeMode.DARK
        colors = get_colors(is_dark)
        is_active = (self.current_menu == "Notifications")
        try:
            unread = get_unread_count(self.user["id"], actor=self.user)
        except Exception:
            unread = 0

        item_controls = [
            ft.Icon(
                MENU_ICONS.get("Notifications", ft.Icons.NOTIFICATIONS_ROUNDED),
                size=18,
                color=ft.Colors.WHITE if is_active else colors["sidebar_sub"],
            ),
            ft.Text(
                "Notifications",
                size=13,
                weight=ft.FontWeight.BOLD if is_active else ft.FontWeight.NORMAL,
                color=ft.Colors.WHITE if is_active else colors["sidebar_sub"],
                expand=True,
            ),
        ]
        if unread > 0:
            item_controls.append(
                ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Container(
                                width=7,
                                height=7,
                                border_radius=4,
                                bgcolor=ft.Colors.WHITE,
                            ),
                            ft.Text(
                                str(unread) if unread < 100 else "99+",
                                size=10,
                                weight=ft.FontWeight.BOLD,
                                color=ft.Colors.WHITE,
                            ),
                        ],
                        spacing=3,
                        alignment=ft.MainAxisAlignment.CENTER,
                    ),
                    bgcolor=ft.Colors.RED_500,
                    border_radius=10,
                    padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                    alignment=ft.Alignment.CENTER,
                )
            )

        btn.content = ft.Row(
            controls=item_controls,
            spacing=12,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )
        self.app_page.update()

    def update_user_badge(self):
        if not hasattr(self, "user_badge") or not self.user_badge:
            return
        is_dark = self.app_page.theme_mode == ft.ThemeMode.DARK
        colors = get_colors(is_dark)
        display_name = self.user.get("full_name") or self.user.get("username", "")
        words = [w for w in display_name.split() if w]
        if len(words) >= 2:
            initials = (words[0][0] + words[1][0]).upper()
        elif len(words) == 1:
            initials = words[0][:2].upper()
        else:
            initials = (self.user.get("username") or "?")[:2].upper()

        self.user_badge.content = ft.Row(
            controls=[
                ft.Container(
                    content=ft.Text(initials, size=9.5, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                    width=24,
                        height=24,
                        border_radius=12,
                    bgcolor=ft.Colors.INDIGO_500,
                    alignment=ft.Alignment.CENTER,
                ),
                ft.Column(
                    controls=[
                        ft.Text(display_name, size=10, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE, no_wrap=True),
                        ft.Text(self.user["role"].title(), size=8.5, color=colors["sidebar_sub"]),
                    ],
                    spacing=0,
                    expand=True,
                ),
            ],
            spacing=8,
        )
        self.app_page.update()

        # ── Top Header ────────────────────────────────────────────────────────────
    def _build_header(self, colors: dict) -> ft.Container:
        hour = datetime.now().hour
        greeting = "Good morning" if hour < 12 else "Good afternoon" if hour < 17 else "Good evening"

        is_dark = self.app_page.theme_mode == ft.ThemeMode.DARK
        theme_icon = ft.Icons.LIGHT_MODE_ROUNDED if is_dark else ft.Icons.DARK_MODE_ROUNDED
        theme_label = "Light" if is_dark else "Dark"

        try:
            unread = get_unread_count(self.user["id"], actor=self.user)
        except Exception:
            unread = 0

        notif_row_controls = [ft.Icon(ft.Icons.NOTIFICATIONS_ROUNDED, size=16)]
        if unread > 0:
            notif_row_controls.append(
                ft.Container(
                    content=ft.Text(str(unread) if unread < 100 else "99+", size=10, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                    bgcolor=ft.Colors.RED_500,
                    border_radius=8,
                    padding=ft.Padding.symmetric(horizontal=5, vertical=1),
                )
            )

        header = ft.Container(
            content=ft.Row(
                controls=[
                    ft.Column(
                        controls=[
                            ft.Text(f"{greeting}, {self.user['username']} 👋", size=16, weight=ft.FontWeight.BOLD),
                            ft.Text("Overview and operational command center for your hostel", size=12, color=colors["text_muted"]),
                        ],
                        spacing=2,
                        expand=True,
                    ),
                    ft.Row(
                        controls=[
                            ft.OutlinedButton(
                                content=ft.Row([
                                    ft.Icon(ft.Icons.SEARCH_ROUNDED, size=15),
                                    ft.Text("Search ERP... (Ctrl+K)", size=12),
                                ], spacing=6),
                                on_click=lambda _: self._open_global_search_dialog(),
                                style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=8), padding=ft.Padding.symmetric(horizontal=12, vertical=8)),
                            ),
                            ft.OutlinedButton(
                                content=ft.Row(notif_row_controls, spacing=5),
                                on_click=lambda _: self.load_view("Notifications"),
                                tooltip="Notifications & Announcements",
                                style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=8), padding=ft.Padding.symmetric(horizontal=10, vertical=8)),
                            ),
                            ft.Container(
                                content=ft.Text(
                                    self.user["role"].replace("_", " ").upper(),
                                    size=10,
                                    weight=ft.FontWeight.BOLD,
                                    color=ft.Colors.INDIGO_600 if not is_dark else ft.Colors.INDIGO_400,
                                ),
                                padding=ft.Padding.symmetric(horizontal=10, vertical=4),
                                border_radius=20,
                                bgcolor=colors["accent_soft"],
                                border=ft.Border.all(1, colors["accent"]),
                            ),
                            ft.OutlinedButton(
                                content=ft.Row(
                                    controls=[
                                        ft.Icon(theme_icon, size=14),
                                        ft.Text(theme_label, size=12),
                                    ],
                                    spacing=6,
                                ),
                                on_click=lambda _: self.toggle_theme(),
                                style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=8), padding=ft.Padding.symmetric(horizontal=10, vertical=8)),
                            ),
                            ft.OutlinedButton(
                                content=ft.Row(
                                    controls=[
                                        ft.Icon(ft.Icons.REFRESH_ROUNDED, size=14),
                                        ft.Text("Refresh", size=12),
                                    ],
                                    spacing=6,
                                ),
                                on_click=lambda _: self.load_view(self.current_menu),
                                style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=8), padding=ft.Padding.symmetric(horizontal=10, vertical=8)),
                            ),
                        ],
                        spacing=8,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            padding=ft.Padding.symmetric(vertical=6),
        )
        return header

    def _open_global_search_dialog(self):
        from services.search_service import global_search, SEARCH_CATEGORIES
        colors = get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)

        results_col = ft.Column(scroll=ft.ScrollMode.AUTO, expand=True, spacing=6)
        results_col.controls = [
            ft.Container(
                content=ft.Text("Type 2 or more characters to search across Students, Employees, Rooms, Fees, Complaints, and Inventory...", size=12, color=colors["text_muted"]),
                padding=20,
                alignment=ft.Alignment.CENTER,
            )
        ]

        active_cat = {"val": "All"}

        def do_search(q, cat):
            q = (q or "").strip()
            if len(q) < 1:
                results_col.controls = [
                    ft.Container(
                        content=ft.Text("Type 2 or more characters to search across Students, Employees, Rooms, Fees, Complaints, and Inventory...", size=12, color=colors["text_muted"]),
                        padding=20,
                        alignment=ft.Alignment.CENTER,
                    )
                ]
                self.app_page.update()
                return

            hits = global_search(q, category=cat, actor=self.user)
            if not hits:
                results_col.controls = [
                    ft.Container(
                        content=ft.Column([
                            ft.Icon(ft.Icons.SEARCH_OFF_ROUNDED, size=32, color=colors["text_muted"]),
                            ft.Text(f"No results found for '{q}' in '{cat}' category.", size=12, color=colors["text_muted"]),
                        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=6),
                        padding=25,
                        alignment=ft.Alignment.CENTER,
                    )
                ]
                self.app_page.update()
                return

            items = []
            for h in hits:
                cat_badge = h.get("category", "")
                title = h.get("title", "")
                sub = h.get("subtitle", "")
                status = h.get("status", "")
                details = h.get("details", "")

                card = ft.Container(
                    content=ft.Row([
                        ft.Column([
                            ft.Row([
                                ft.Container(
                                    content=ft.Text(cat_badge.upper(), size=9, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                                    bgcolor=ft.Colors.INDIGO_600,
                                    border_radius=4,
                                    padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                                ),
                                ft.Text(title, size=13, weight=ft.FontWeight.BOLD),
                                ft.Container(
                                    content=ft.Text(status, size=9, weight=ft.FontWeight.W_600, color=colors["text_muted"]),
                                    bgcolor=colors["surface"],
                                    border_radius=4,
                                    border=ft.Border.all(0.8, colors["border"]),
                                    padding=ft.Padding.symmetric(horizontal=5, vertical=1),
                                    visible=bool(status),
                                ),
                            ], spacing=6, vertical_alignment=ft.CrossAxisAlignment.CENTER),
                            ft.Text(sub, size=11, color=colors["text_muted"]),
                            ft.Text(details, size=10, color=colors["text_muted"], visible=bool(details)),
                        ], spacing=3, expand=True),
                    ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN, vertical_alignment=ft.CrossAxisAlignment.CENTER),
                    padding=10,
                    border_radius=6,
                    bgcolor=colors["surface_alt"],
                    border=ft.Border.all(0.8, colors["border"]),
                )
                items.append(card)

            results_col.controls = items
            self.app_page.update()

        search_input = ft.TextField(
            hint_text="Search students, staff, rooms, receipt #, complaints...",
            prefix_icon=ft.Icons.SEARCH_ROUNDED,
            autofocus=True,
            dense=True,
            text_size=13,
            border_radius=8,
            on_change=lambda e: do_search(e.control.value, active_cat["val"]),
        )

        cat_dropdown = ft.Dropdown(
            label="Category",
            value="All",
            options=[ft.dropdown.Option(c) for c in SEARCH_CATEGORIES],
            width=150,
            dense=True,
            text_size=12,
            on_select=lambda e: (active_cat.update({"val": e.control.value}), do_search(search_input.value, active_cat["val"])),
        )

        dlg = ft.AlertDialog(
            title=ft.Row([
                ft.Icon(ft.Icons.PAGEVIEW_ROUNDED, color=ft.Colors.INDIGO_600, size=24),
                ft.Text("Global ERP Quick Search", weight=ft.FontWeight.BOLD, size=16),
            ], spacing=8),
            content=ft.Container(
                content=ft.Column([
                    ft.Row([search_input, cat_dropdown], spacing=10, vertical_alignment=ft.CrossAxisAlignment.CENTER),
                    ft.Container(
                        content=results_col,
                        height=360,
                        border_radius=8,
                        bgcolor=colors["surface"],
                        border=ft.Border.all(1, colors["border"]),
                        padding=6,
                    ),
                ], spacing=10),
                width=620,
                height=440,
            ),
            actions=[
                ft.TextButton("Close", on_click=lambda _: self._close_dialog(dlg)),
            ],
        )
        self.app_page.overlay.append(dlg)
        dlg.open = True
        self.app_page.update()

    def _close_dialog(self, dlg):
        dlg.open = False
        self.app_page.update()

    # ── Dashboard Content ─────────────────────────────────────────────────────
    def _build_dashboard_content(self) -> ft.Control:
        is_dark = self.app_page.theme_mode == ft.ThemeMode.DARK
        colors = get_colors(is_dark)

        stats = get_dashboard_statistics(actor=self.user)

        header = self._build_header(colors)
        stat_cards = self._build_stat_cards(stats, colors)
        operations = self._build_operations_meters(stats, colors)
        activity = self._build_recent_activity(stats, colors)

        scroll_items = [
            header,
            ft.Container(height=8),
            stat_cards,
            ft.Container(height=10),
            operations,
        ]
        if self.user.get("role") == "admin":
            checklist_card = self._build_warden_checklist_section(colors, is_dark)
            dept_tasks_card = self._build_warden_department_tasks_section(colors, is_dark)
            att_section = self._build_warden_attendance_movement_section(colors, is_dark)
            maint_section = self._build_warden_maintenance_financial_section(colors, is_dark)
            tqm_banner = self._build_tqm_banner(stats, colors)
            mess_banner = self._build_mess_preview_banner(colors)
            announcements_card = self._build_announcements_card(colors)
            scroll_items.extend([
                ft.Container(height=14),
                checklist_card,
                ft.Container(height=14),
                dept_tasks_card,
                ft.Container(height=16),
                att_section,
                ft.Container(height=16),
                maint_section,
                ft.Container(height=16),
                tqm_banner,
                ft.Container(height=14),
                mess_banner,
            ])
        scroll_items.extend([
            ft.Container(height=10),
            activity,
        ])
        if self.user.get("role") == "admin":
            scroll_items.extend([
                ft.Container(height=10),
                announcements_card,
            ])
        scroll_items.append(ft.Container(height=30))

        scrollable_content = ft.Column(
            controls=scroll_items,
            scroll=ft.ScrollMode.AUTO,
            expand=True,
            spacing=0,
        )
        return scrollable_content

    # ── Warden Student Attendance & Movement Section ──────────────────────
    def _build_warden_attendance_movement_section(self, colors: dict, is_dark: bool) -> ft.Control:
        from services.attendance_service import get_all_attendance
        from flet_views.attendance_view import _extract_remark_keyword

        try:
            records = get_all_attendance(actor=self.user)
        except Exception:
            records = []

        total_logs = len(records)

        # Map latest status per student
        latest_by_stu = {}
        for r in records:
            stu_id = r[1]
            if stu_id not in latest_by_stu:
                latest_by_stu[stu_id] = r

        outside_count = 0
        inside_count = 0
        for r in latest_by_stu.values():
            entry_t = r[3]
            exit_t = r[4]
            if exit_t and exit_t != "—" and (not entry_t or entry_t == "—" or exit_t > entry_t):
                outside_count += 1
            else:
                inside_count += 1

        action_buttons = ft.Row(
            controls=[
                ft.FilledButton(
                    content=ft.Row([ft.Icon(ft.Icons.LOGIN_ROUNDED, size=15), ft.Text("Mark Entry", size=12, weight=ft.FontWeight.BOLD)], spacing=5),
                    style=ft.ButtonStyle(
                        bgcolor=ft.Colors.GREEN_600,
                        color=ft.Colors.WHITE,
                        shape=ft.RoundedRectangleBorder(radius=8),
                        padding=ft.Padding.symmetric(horizontal=12, vertical=8),
                    ),
                    on_click=lambda _: self._open_attendance_log_dialog("Entry"),
                ),
                ft.FilledButton(
                    content=ft.Row([ft.Icon(ft.Icons.LOGOUT_ROUNDED, size=15), ft.Text("Mark Exit", size=12, weight=ft.FontWeight.BOLD)], spacing=5),
                    style=ft.ButtonStyle(
                        bgcolor=ft.Colors.AMBER_600,
                        color=ft.Colors.WHITE,
                        shape=ft.RoundedRectangleBorder(radius=8),
                        padding=ft.Padding.symmetric(horizontal=12, vertical=8),
                    ),
                    on_click=lambda _: self._open_attendance_log_dialog("Exit"),
                ),
                ft.OutlinedButton(
                    content=ft.Row([ft.Icon(ft.Icons.OPEN_IN_NEW_ROUNDED, size=13), ft.Text("View Full Log", size=12)], spacing=4),
                    style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=8)),
                    on_click=lambda _: self.load_view("Attendance"),
                ),
            ],
            spacing=8,
        )

        header_row = ft.Row(
            controls=[
                ft.Row(
                    controls=[
                        ft.Container(
                            content=ft.Icon(ft.Icons.HOW_TO_REG_ROUNDED, size=18, color=ft.Colors.TEAL_600),
                            width=34,
                            height=34,
                            border_radius=8,
                            bgcolor=ft.Colors.with_opacity(0.12, ft.Colors.TEAL_600),
                            alignment=ft.Alignment.CENTER,
                        ),
                        ft.Column(
                            controls=[
                                ft.Text("Student Attendance & Gate Movement Log", size=16, weight=ft.FontWeight.BOLD, color=colors["text"]),
                                ft.Text("Track daily hostel entries, exits, timestamps, and log student movements", size=11, color=colors["text_muted"]),
                            ],
                            spacing=1,
                        ),
                    ],
                    spacing=8,
                ),
                action_buttons,
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

        telemetry_row = ft.Row(
            controls=[
                ft.Container(
                    content=ft.Row([
                        ft.Icon(ft.Icons.SYNC_ALT_ROUNDED, size=13, color=ft.Colors.INDIGO_500),
                        ft.Text(f"Movements Logged: {total_logs}", size=11, weight=ft.FontWeight.W_600, color=colors["text"]),
                    ], spacing=5),
                    padding=ft.Padding.symmetric(horizontal=8, vertical=2.5),
                    border_radius=6,
                    bgcolor=colors["surface_alt"],
                    border=ft.Border.all(1, colors["border"]),
                ),
                ft.Container(
                    content=ft.Row([
                        ft.Icon(ft.Icons.HOME_ROUNDED, size=13, color=ft.Colors.GREEN_500),
                        ft.Text(f"Inside Campus: {inside_count}", size=11, weight=ft.FontWeight.W_600, color=ft.Colors.GREEN_600),
                    ], spacing=5),
                    padding=ft.Padding.symmetric(horizontal=8, vertical=2.5),
                    border_radius=6,
                    bgcolor=ft.Colors.with_opacity(0.10, ft.Colors.GREEN_500),
                    border=ft.Border.all(1, ft.Colors.with_opacity(0.25, ft.Colors.GREEN_500)),
                ),
                ft.Container(
                    content=ft.Row([
                        ft.Icon(ft.Icons.DIRECTIONS_WALK_ROUNDED, size=13, color=ft.Colors.AMBER_600),
                        ft.Text(f"Currently Outside: {outside_count}", size=11, weight=ft.FontWeight.W_600, color=ft.Colors.AMBER_600),
                    ], spacing=5),
                    padding=ft.Padding.symmetric(horizontal=8, vertical=2.5),
                    border_radius=6,
                    bgcolor=ft.Colors.with_opacity(0.10, ft.Colors.AMBER_600),
                    border=ft.Border.all(1, ft.Colors.with_opacity(0.25, ft.Colors.AMBER_600)),
                ),
                ft.Container(
                    content=ft.Row([
                        ft.Icon(ft.Icons.LOCK_CLOCK_ROUNDED, size=13, color=ft.Colors.PURPLE_500),
                        ft.Text("Gate Curfew: 10:00 PM Active", size=11, weight=ft.FontWeight.W_600, color=ft.Colors.PURPLE_600),
                    ], spacing=5),
                    padding=ft.Padding.symmetric(horizontal=8, vertical=2.5),
                    border_radius=6,
                    bgcolor=ft.Colors.with_opacity(0.10, ft.Colors.PURPLE_500),
                    border=ft.Border.all(1, ft.Colors.with_opacity(0.25, ft.Colors.PURPLE_500)),
                ),
            ],
            spacing=8,
            scroll=ft.ScrollMode.ADAPTIVE,
        )

        table_rows = []
        for rec in records[:6]:
            rec_id = rec[0]
            stu_code = rec[1]
            stu_name = rec[2]
            entry = rec[3]
            exit_val = rec[4]
            date_val = rec[5]
            remarks = rec[6] if len(rec) > 6 else ""

            status = "Present"
            status_color = ft.Colors.GREEN_400
            if exit_val and exit_val != "—":
                if not entry or entry == "—" or exit_val > entry:
                    status = "Outside"
                    status_color = ft.Colors.AMBER_400

            if remarks and remarks != "—" and remarks.strip():
                chip_label = _extract_remark_keyword(remarks) or "Remark"
                remark_cell = ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Icon(ft.Icons.PLACE_ROUNDED, size=12, color=ft.Colors.INDIGO_400),
                            ft.Text(chip_label, size=11, weight=ft.FontWeight.W_600, color=ft.Colors.INDIGO_300 if is_dark else ft.Colors.INDIGO_700),
                            ft.Icon(ft.Icons.OPEN_IN_NEW_ROUNDED, size=10, color=ft.Colors.INDIGO_400),
                        ],
                        spacing=2,
                        alignment=ft.MainAxisAlignment.CENTER,
                    ),
                    padding=ft.Padding.symmetric(horizontal=8, vertical=3),
                    border_radius=6,
                    bgcolor=ft.Colors.with_opacity(0.12, ft.Colors.INDIGO_400),
                    border=ft.Border.all(1, ft.Colors.with_opacity(0.28, ft.Colors.INDIGO_400)),
                    on_click=lambda e, r=remarks: self._show_remark_detail_dialog(r),
                )
            else:
                remark_cell = ft.Text("—", color=colors["text_muted"], size=12)

            if status in ("Outside", "Exited") and self.user.get("role") in ("admin", "owner"):
                status_widget = ft.Row(
                    controls=[
                        ft.Container(
                            content=ft.Text("Exited", size=10, weight=ft.FontWeight.BOLD, color=ft.Colors.AMBER_600),
                            padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                            border_radius=6,
                            bgcolor=ft.Colors.with_opacity(0.12, ft.Colors.AMBER_600),
                        ),
                        ft.Container(
                            content=ft.Row(
                                controls=[
                                    ft.Icon(ft.Icons.LOGIN_ROUNDED, size=11, color=ft.Colors.WHITE),
                                    ft.Text("Mark In", size=10, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                                ],
                                spacing=2,
                                tight=True,
                            ),
                            padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                            border_radius=6,
                            bgcolor=ft.Colors.GREEN_600,
                            on_click=lambda e, sid=stu_code, sname=stu_name: self._confirm_quick_entry(sid, sname),
                        ),
                    ],
                    spacing=4,
                    tight=True,
                )
            else:
                status_widget = ft.Container(
                    content=ft.Text(status, size=10, weight=ft.FontWeight.BOLD, color=status_color),
                    padding=ft.Padding.symmetric(horizontal=8, vertical=2),
                    border_radius=8,
                    bgcolor=ft.Colors.with_opacity(0.12, status_color),
                )

            table_rows.append([
                ft.Text(f"{stu_name} ({stu_code})", weight=ft.FontWeight.W_500, size=12, no_wrap=True, overflow=ft.TextOverflow.ELLIPSIS),
                ft.Text(date_val or "—", size=12, no_wrap=True),
                ft.Text(entry or "—", color=ft.Colors.GREEN_600, size=12, no_wrap=True),
                ft.Text(exit_val or "—", color=ft.Colors.AMBER_600, size=12, no_wrap=True),
                status_widget,
                remark_cell,
            ])

        columns = [
            {"title": "STUDENT", "weight": 22},
            {"title": "DATE", "weight": 13},
            {"title": "ENTRY TIME", "weight": 17},
            {"title": "EXIT TIME", "weight": 17},
            {"title": "STATUS", "weight": 17},
            {"title": "REMARKS", "weight": 14},
        ]

        table_widget = build_responsive_table(
            columns=columns,
            rows=table_rows,
            colors=colors,
            empty_message="No attendance or gate movement logs found.",
        )

        return ft.Container(
            content=ft.Column(
                controls=[
                    header_row,
                    ft.Container(height=4),
                    telemetry_row,
                    ft.Container(height=8),
                    table_widget,
                ],
                spacing=8,
            ),
            padding=18,
            border_radius=14,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, colors["border"]),
        )

    def _open_attendance_log_dialog(self, movement_type: str):
        from services.attendance_service import mark_entry, mark_exit

        sid_field = ft.TextField(
            label="Student ID (e.g. STU006)",
            hint_text="Enter STU ID",
            border_radius=8,
        )

        dlg_controls = [sid_field]
        dlg_height = 90
        remarks_field = None

        if movement_type == "Exit":
            remarks_field = ft.TextField(
                label="Where is the student going? (Required) *",
                hint_text="e.g. Market, Hospital, Home Visit, Coaching",
                border_radius=8,
                multiline=True,
                min_lines=2,
                max_lines=3,
            )
            dlg_controls.append(remarks_field)
            dlg_height = 190

        def do_record(_):
            sid_clean = (sid_field.value or "").strip()
            if not sid_clean:
                self.app_page.snack_bar = ft.SnackBar(ft.Text("Please enter a valid Student ID."), bgcolor=ft.Colors.RED_600)
                self.app_page.snack_bar.open = True
                self.app_page.update()
                return

            if movement_type == "Exit":
                rem_clean = (remarks_field.value or "").strip()
                if not rem_clean:
                    self.app_page.snack_bar = ft.SnackBar(ft.Text("Destination/Remark is required when marking exit!"), bgcolor=ft.Colors.RED_600)
                    self.app_page.snack_bar.open = True
                    self.app_page.update()
                    return
                rem_val = rem_clean
            else:
                rem_val = None

            fn = mark_entry if movement_type == "Entry" else mark_exit
            try:
                ok, msg = fn(student_id=sid_clean, actor=self.user, remarks=rem_val)
            except Exception as err:
                ok, msg = False, str(err)

            if ok:
                dlg.open = False
                self.load_view("Dashboard")
                self.app_page.snack_bar = ft.SnackBar(ft.Text(f"Student {movement_type} recorded successfully!"), bgcolor=ft.Colors.GREEN_600)
                self.app_page.snack_bar.open = True
            else:
                self.app_page.snack_bar = ft.SnackBar(ft.Text(f"Failed to record {movement_type}: {msg}"), bgcolor=ft.Colors.RED_600)
                self.app_page.snack_bar.open = True
            self.app_page.update()

        dlg = ft.AlertDialog(
            title=ft.Row(
                controls=[
                    ft.Icon(
                        ft.Icons.LOGOUT_ROUNDED if movement_type == "Exit" else ft.Icons.LOGIN_ROUNDED,
                        color=ft.Colors.AMBER_600 if movement_type == "Exit" else ft.Colors.GREEN_600,
                        size=22,
                    ),
                    ft.Text(f"Mark Student {movement_type}", weight=ft.FontWeight.BOLD),
                ],
                spacing=8,
            ),
            content=ft.Container(
                content=ft.Column(dlg_controls, spacing=8),
                width=380,
                height=dlg_height,
            ),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: setattr(dlg, "open", False) or self.app_page.update()),
                ft.FilledButton(
                    f"Record {movement_type}",
                    bgcolor=ft.Colors.AMBER_600 if movement_type == "Exit" else ft.Colors.GREEN_600,
                    color=ft.Colors.WHITE,
                    on_click=do_record,
                ),
            ],
        )
        self.app_page.overlay.append(dlg)
        dlg.open = True
        self.app_page.update()

    def _confirm_quick_entry(self, student_id: str, student_name: str):
        from datetime import datetime
        from services.attendance_service import mark_entry
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        def do_entry(_):
            dlg.open = False
            self.app_page.update()
            success, msg = mark_entry(student_id=student_id, actor=self.user)
            if success:
                self.load_view("Dashboard")
                self.app_page.snack_bar = ft.SnackBar(ft.Text(f"Entry recorded for {student_name} ({student_id}) successfully!"), bgcolor=ft.Colors.GREEN_600)
                self.app_page.snack_bar.open = True
            else:
                self.app_page.snack_bar = ft.SnackBar(ft.Text(f"Failed to record entry: {msg}"), bgcolor=ft.Colors.RED_600)
                self.app_page.snack_bar.open = True
            self.app_page.update()

        dlg = ft.AlertDialog(
            title=ft.Row(
                controls=[
                    ft.Icon(ft.Icons.LOGIN_ROUNDED, color=ft.Colors.GREEN_600, size=22),
                    ft.Text(f"Mark Gate Entry: {student_name}", weight=ft.FontWeight.BOLD, size=16),
                ],
                spacing=8,
            ),
            content=ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Text(f"Record hostel gate entry for student {student_name} ({student_id})?", size=13),
                        ft.Container(
                            content=ft.Row([
                                ft.Icon(ft.Icons.ACCESS_TIME_ROUNDED, size=14, color=ft.Colors.GREEN_600),
                                ft.Text(f"Entry Timestamp: {now_str}", size=12, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_600),
                            ], spacing=6),
                            padding=10,
                            border_radius=6,
                            bgcolor=ft.Colors.with_opacity(0.08, ft.Colors.GREEN_600),
                        ),
                        ft.Text("This will mark the student as present inside the hostel premises.", size=11, color=ft.Colors.GREY_500),
                    ],
                    spacing=8,
                    tight=True,
                ),
                width=380,
            ),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: setattr(dlg, "open", False) or self.app_page.update()),
                ft.FilledButton(
                    content=ft.Row([
                        ft.Icon(ft.Icons.CHECK_ROUNDED, size=14, color=ft.Colors.WHITE),
                        ft.Text("Confirm Mark Entry", color=ft.Colors.WHITE, weight=ft.FontWeight.BOLD),
                    ], spacing=4, tight=True),
                    bgcolor=ft.Colors.GREEN_600,
                    on_click=do_entry,
                ),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        self.app_page.overlay.append(dlg)
        dlg.open = True
        self.app_page.update()

    def _show_remark_detail_dialog(self, remark_text: str):
        dlg = ft.AlertDialog(
            title=ft.Row(
                controls=[
                    ft.Icon(ft.Icons.PLACE_ROUNDED, color=ft.Colors.INDIGO_500, size=22),
                    ft.Text("Movement Destination / Remark", weight=ft.FontWeight.BOLD, size=16),
                ],
                spacing=8,
            ),
            content=ft.Container(
                content=ft.Text(remark_text or "No remarks provided.", size=13),
                width=380,
                padding=10,
            ),
            actions=[
                ft.FilledButton("Close", on_click=lambda _: setattr(dlg, "open", False) or self.app_page.update()),
            ],
        )
        self.app_page.overlay.append(dlg)
        dlg.open = True
        self.app_page.update()


    # ── Warden Facility Maintenance Operations Section ───────────────────────
    def _build_warden_maintenance_financial_section(self, colors: dict, is_dark: bool) -> ft.Control:
        from services.owner_service import get_facility_maintenance_tasks

        try:
            maint_tasks = get_facility_maintenance_tasks(actor=self.user, status_filter="All")
        except Exception:
            maint_tasks = []

        tot_maint = len(maint_tasks)
        active_maint = sum(1 for t in maint_tasks if t.get("status") in ("In Progress", "Scheduled"))
        comp_maint = sum(1 for t in maint_tasks if t.get("status") == "Completed")

        # Warden Maintenance Console
        maint_items = []
        for t in maint_tasks[:4]:
            t_loc = t.get("facility_name") or "Campus Asset"
            t_cat = t.get("category") or "General"
            t_vendor = t.get("assigned_vendor") or "Technician"
            t_status = t.get("status") or "Scheduled"
            t_prio = t.get("priority") or "Medium"

            prio_color = ft.Colors.RED_500 if t_prio == "Urgent" else ft.Colors.AMBER_600 if t_prio == "High" else ft.Colors.INDIGO_600
            st_color = ft.Colors.GREEN_600 if t_status == "Completed" else ft.Colors.AMBER_600 if t_status == "In Progress" else ft.Colors.PURPLE_600

            maint_items.append(
                ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Container(
                                content=ft.Icon(ft.Icons.BUILD_ROUNDED, size=15, color=ft.Colors.PURPLE_600),
                                width=28,
                                height=28,
                                border_radius=6,
                                bgcolor=ft.Colors.with_opacity(0.12, ft.Colors.PURPLE_600),
                                alignment=ft.Alignment.CENTER,
                            ),
                            ft.Column(
                                controls=[
                                    ft.Row(
                                        controls=[
                                            ft.Text(t_loc, size=11, weight=ft.FontWeight.BOLD, color=colors["text"], no_wrap=True, overflow=ft.TextOverflow.ELLIPSIS),
                                            ft.Container(
                                                content=ft.Text(t_prio.upper(), size=8, weight=ft.FontWeight.BOLD, color=prio_color),
                                                padding=ft.Padding.symmetric(horizontal=4, vertical=1),
                                                border_radius=4,
                                                bgcolor=ft.Colors.with_opacity(0.12, prio_color),
                                            ),
                                        ],
                                        spacing=6,
                                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                    ),
                                    ft.Text(f"{t_cat} • {t_vendor}", size=9.5, color=colors["text_muted"], no_wrap=True),
                                ],
                                spacing=1,
                                expand=True,
                            ),
                            ft.Container(
                                content=ft.Text(t_status, size=9, weight=ft.FontWeight.BOLD, color=st_color),
                                padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                                border_radius=6,
                                bgcolor=ft.Colors.with_opacity(0.12, st_color),
                            ),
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

        if not maint_items:
            maint_items.append(ft.Text("No active maintenance work orders.", size=11, color=colors["text_muted"]))

        maint_card_content = ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Icon(ft.Icons.BUILD_CIRCLE_ROUNDED, size=18, color=ft.Colors.PURPLE_600),
                        ft.Column(
                            controls=[
                                ft.Text("Facility Maintenance & Work Orders", size=13, weight=ft.FontWeight.BOLD, color=colors["text"]),
                                ft.Text("Infrastructure upkeep, repair schedules & vendor tracking", size=9.5, color=colors["text_muted"]),
                            ],
                            spacing=1,
                        ),
                    ],
                    spacing=8,
                ),
                ft.Divider(height=1, color=colors["border"]),
                ft.Row(
                    controls=[
                        ft.Container(
                            content=ft.Column(
                                controls=[
                                    ft.Text("TOTAL ORDERS", size=8.5, weight=ft.FontWeight.BOLD, color=colors["text_muted"]),
                                    ft.Text(f"{tot_maint}", size=15, weight=ft.FontWeight.BOLD, color=colors["text"]),
                                ],
                                spacing=1,
                            ),
                            padding=8,
                            border_radius=8,
                            bgcolor=colors["surface_alt"],
                            border=ft.Border.all(1, colors["border"]),
                            expand=True,
                        ),
                        ft.Container(
                            content=ft.Column(
                                controls=[
                                    ft.Text("ACTIVE / ON-SITE", size=8.5, weight=ft.FontWeight.BOLD, color=colors["text_muted"]),
                                    ft.Text(f"{active_maint}", size=15, weight=ft.FontWeight.BOLD, color=ft.Colors.PURPLE_600),
                                ],
                                spacing=1,
                            ),
                            padding=8,
                            border_radius=8,
                            bgcolor=colors["surface_alt"],
                            border=ft.Border.all(1, colors["border"]),
                            expand=True,
                        ),
                        ft.Container(
                            content=ft.Column(
                                controls=[
                                    ft.Text("RESOLVED", size=8.5, weight=ft.FontWeight.BOLD, color=colors["text_muted"]),
                                    ft.Text(f"{comp_maint}", size=15, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_600),
                                ],
                                spacing=1,
                            ),
                            padding=8,
                            border_radius=8,
                            bgcolor=colors["surface_alt"],
                            border=ft.Border.all(1, colors["border"]),
                            expand=True,
                        ),
                    ],
                    spacing=8,
                ),
                ft.Column(controls=maint_items, spacing=6),
                ft.Container(height=2),
                ft.OutlinedButton(
                    content=ft.Row(
                        controls=[
                            ft.Icon(ft.Icons.ARROW_FORWARD_ROUNDED, size=13, color=ft.Colors.PURPLE_600),
                            ft.Text("Open Maintenance Hub & Work Orders", size=11, weight=ft.FontWeight.BOLD),
                        ],
                        spacing=6,
                        tight=True,
                    ),
                    on_click=lambda _: self.load_view("Maintenance"),
                    style=ft.ButtonStyle(
                        shape=ft.RoundedRectangleBorder(radius=8),
                        padding=ft.Padding.symmetric(horizontal=12, vertical=8),
                    ),
                ),
            ],
            spacing=8,
        )

        maint_card = ft.Container(
            content=maint_card_content,
            padding=16,
            border_radius=12,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, colors["border"]),
            col={"xs": 12, "md": 12},
        )

        return ft.ResponsiveRow(
            controls=[maint_card],
            spacing=14,
            run_spacing=14,
        )

    # ── TQM Banner ────────────────────────────────────────────────────────────
    def _build_tqm_banner(self, stats: dict, colors: dict) -> ft.Control:
        if self.user.get("role") != "admin":
            return ft.Container()

        csat = stats.get("average_satisfaction")
        csat_str = f"{csat:.1f} / 5.0" if csat is not None else "4.5 / 5.0"
        stars = "⭐⭐⭐⭐⭐" if csat and csat >= 4.5 else ("⭐⭐⭐⭐" if csat and csat >= 3.5 else "⭐⭐⭐")

        return ft.Container(
            content=ft.Row(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Container(
                                content=ft.Icon(ft.Icons.AUTO_AWESOME_ROUNDED, size=24, color=ft.Colors.INDIGO_400),
                                width=44,
                                height=44,
                                border_radius=12,
                                bgcolor=ft.Colors.with_opacity(0.12, ft.Colors.INDIGO_400),
                                alignment=ft.Alignment.CENTER,
                            ),
                            ft.Column(
                                controls=[
                                    ft.Row(
                                        controls=[
                                            ft.Text("TQM Q08 · User Satisfaction & Quality Engine", size=13, weight=ft.FontWeight.BOLD),
                                            ft.Container(
                                                content=ft.Text("ACTIVE", size=9, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_400),
                                                padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                                                border_radius=8,
                                                bgcolor=ft.Colors.with_opacity(0.12, ft.Colors.GREEN_400),
                                            ),
                                        ],
                                        spacing=6,
                                    ),
                                    ft.Text(f"CSAT Rating: {csat_str} {stars} · Continuous feedback loops and service quality audits", size=11, color=colors["text_muted"]),
                                ],
                                spacing=2,
                            ),
                        ],
                        spacing=12,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        expand=True,
                    ),
                    ft.OutlinedButton(
                        content=ft.Row(
                            controls=[
                                ft.Text("View Quality Dashboard", size=12, weight=ft.FontWeight.BOLD),
                                ft.Icon(ft.Icons.ARROW_FORWARD_ROUNDED, size=14),
                            ],
                            spacing=4,
                        ),
                        style=ft.ButtonStyle(
                            shape=ft.RoundedRectangleBorder(radius=8),
                            side=ft.BorderSide(1, colors["accent"]),
                        ),
                        on_click=lambda _: self.load_view("Quality Dashboard"),
                    ),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            padding=16,
            border_radius=14,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, colors["border"]),
        )

    # ── Mess Menu Preview Banner ──────────────────────────────────────────────
    def _build_mess_preview_banner(self, colors: dict) -> ft.Control:
        from datetime import datetime
        from services.mess_service import get_mess_menu_by_day
        today_name = datetime.now().strftime("%A")
        try:
            today_item = get_mess_menu_by_day(today_name, actor=self.user)
        except Exception:
            today_item = None

        if not today_item:
            b_desc = "Standard breakfast menu"
            l_desc = "Standard lunch menu"
        else:
            b_desc = today_item.get("breakfast", "") or "Standard breakfast menu"
            l_desc = today_item.get("lunch", "") or "Standard lunch menu"

        return ft.Container(
            content=ft.Row(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Container(
                                content=ft.Icon(ft.Icons.RESTAURANT_MENU_ROUNDED, size=22, color=ft.Colors.AMBER_600),
                                width=42,
                                height=42,
                                border_radius=12,
                                bgcolor=ft.Colors.with_opacity(0.12, ft.Colors.AMBER_600),
                                alignment=ft.Alignment.CENTER,
                            ),
                            ft.Column(
                                controls=[
                                    ft.Row(
                                        controls=[
                                            ft.Text(f"Today's Mess Schedule • {today_name}", size=13, weight=ft.FontWeight.BOLD),
                                            ft.Container(
                                                content=ft.Text("MESS", size=9, weight=ft.FontWeight.BOLD, color=ft.Colors.AMBER_600),
                                                padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                                                border_radius=8,
                                                bgcolor=ft.Colors.with_opacity(0.12, ft.Colors.AMBER_600),
                                            ),
                                        ],
                                        spacing=6,
                                    ),
                                    ft.Text(f"Breakfast: {b_desc[:40]}...  |  Lunch: {l_desc[:40]}...", size=11, color=colors["text_muted"]),
                                ],
                                spacing=2,
                            ),
                        ],
                        spacing=12,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        expand=True,
                    ),
                    ft.OutlinedButton(
                        content=ft.Row(
                            controls=[
                                ft.Text("Manage Mess Menu", size=12, weight=ft.FontWeight.BOLD),
                                ft.Icon(ft.Icons.ARROW_FORWARD_ROUNDED, size=14),
                            ],
                            spacing=4,
                        ),
                        style=ft.ButtonStyle(
                            shape=ft.RoundedRectangleBorder(radius=8),
                            side=ft.BorderSide(1, ft.Colors.AMBER_600),
                        ),
                        on_click=lambda _: self.load_view("Mess Menu"),
                    ),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            padding=16,
            border_radius=14,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, colors["border"]),
        )

    # ── Live Broadcast Announcements Card ─────────────────────────────────────
    def _build_announcements_card(self, colors: dict) -> ft.Control:
        conn = get_connection()
        try:
            rows = conn.execute(
                "SELECT title, message, created_at FROM announcements ORDER BY id DESC LIMIT 3"
            ).fetchall()
        except Exception:
            rows = []
        finally:
            conn.close()

        item_controls = []
        if rows:
            for title, msg, dt_str in rows:
                item_controls.append(
                    ft.Container(
                        content=ft.Row(
                            controls=[
                                ft.Container(
                                    content=ft.Icon(ft.Icons.CAMPAIGN_ROUNDED, size=18, color=ft.Colors.INDIGO_400),
                                    width=36,
                                    height=36,
                                    border_radius=8,
                                    bgcolor=colors["surface_alt"],
                                    alignment=ft.Alignment.CENTER,
                                ),
                                ft.Column(
                                    controls=[
                                        ft.Text(title, size=12, weight=ft.FontWeight.BOLD),
                                        ft.Text(msg, size=11, color=colors["text_muted"], max_lines=2, overflow=ft.TextOverflow.ELLIPSIS),
                                        ft.Text(str(dt_str or "—")[:16], size=10, color=colors["text_muted"]),
                                    ],
                                    spacing=2,
                                    expand=True,
                                ),
                            ],
                            spacing=8,
                            vertical_alignment=ft.CrossAxisAlignment.START,
                        ),
                        padding=ft.Padding.symmetric(vertical=8, horizontal=10),
                        border_radius=8,
                        bgcolor=colors["surface_alt"],
                    )
                )
        else:
            item_controls.append(
                ft.Container(
                    content=ft.Text("No broadcast announcements posted yet.", size=12, color=colors["text_muted"]),
                    padding=10,
                )
            )

        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Row(
                                controls=[
                                    ft.Icon(ft.Icons.CAMPAIGN_ROUNDED, size=18, color=ft.Colors.AMBER_500),
                                    ft.Text("Campus Broadcast & Notice Board", size=14, weight=ft.FontWeight.BOLD),
                                ],
                                spacing=8,
                            ),
                            ft.TextButton(
                                content=ft.Row([ft.Text("Open Notifications", size=11), ft.Icon(ft.Icons.ARROW_FORWARD_ROUNDED, size=12)], spacing=2),
                                on_click=lambda _: self.load_view("Notifications"),
                            ),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    ft.Divider(height=1, color=colors["border"]),
                    ft.Column(controls=item_controls, spacing=8),
                ],
                spacing=8,
            ),
            padding=16,
            border_radius=14,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, colors["border"]),
        )

    def _open_quick_announcement_dialog(self):
        title_f = ft.TextField(label="Announcement Title", hint_text="e.g. Hostel Gate Timings Reminder", border_radius=8)
        msg_f = ft.TextField(label="Message / Notice Content", multiline=True, min_lines=3, max_lines=5, border_radius=8)

        def save_announcement(_):
            t = (title_f.value or "").strip()
            m = (msg_f.value or "").strip()
            if not t or not m:
                self.app_page.snack_bar = ft.SnackBar(ft.Text("Title and message are required."), bgcolor=ft.Colors.RED_600)
                self.app_page.snack_bar.open = True
                self.app_page.update()
                return

            from services.notification_service import create_announcement
            ok, msg = create_announcement(t, m, actor=self.user)
            if ok:
                dlg.open = False
                self.load_view("Dashboard")
                self.app_page.snack_bar = ft.SnackBar(ft.Text("Announcement broadcasted successfully!"), bgcolor=ft.Colors.GREEN_600)
                self.app_page.snack_bar.open = True
            else:
                self.app_page.snack_bar = ft.SnackBar(ft.Text(f"Failed: {msg}"), bgcolor=ft.Colors.RED_600)
                self.app_page.snack_bar.open = True
            self.app_page.update()

        dlg = ft.AlertDialog(
            title=ft.Row([ft.Icon(ft.Icons.CAMPAIGN_ROUNDED, color=ft.Colors.INDIGO_600), ft.Text("Broadcast New Announcement", weight=ft.FontWeight.BOLD)]),
            content=ft.Container(
                content=ft.Column([title_f, msg_f], spacing=12),
                width=420,
                height=220,
            ),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: setattr(dlg, "open", False) or self.app_page.update()),
                ft.FilledButton("Send Broadcast", bgcolor=ft.Colors.INDIGO_600, color=ft.Colors.WHITE, on_click=save_announcement),
            ],
        )
        self.app_page.overlay.append(dlg)
        dlg.open = True
        self.app_page.update()

    # ── Stat Cards ────────────────────────────────────────────────────────────
    def _build_stat_cards(self, stats: dict, colors: dict) -> ft.Control:
        if self.user["role"] == "admin":
            sat = f"{stats['average_satisfaction']:.1f}/5" if stats["average_satisfaction"] is not None else "—"
            items = [
                ("Total Students", str(stats["total_students"]), ft.Icons.PEOPLE_ALT_ROUNDED, ft.Colors.INDIGO_500, "Students"),
                ("Total Rooms", str(stats["total_rooms"]), ft.Icons.MEETING_ROOM_ROUNDED, ft.Colors.PURPLE_500, "Rooms"),
                ("Available Beds", str(stats["available_beds"]), ft.Icons.HOTEL_ROUNDED, ft.Colors.GREEN_500, "Rooms"),
                ("Occupancy Rate", f"{stats['occupancy_rate']:.0f}%", ft.Icons.DONUT_LARGE_ROUNDED, ft.Colors.BLUE_500, "Rooms"),
                ("Fees Collected", f"₹{stats['collected_fees']:,.0f}", ft.Icons.ACCOUNT_BALANCE_WALLET_ROUNDED, ft.Colors.GREEN_600, "Fees"),
                ("Fees Pending", f"₹{stats['pending_fees']:,.0f}", ft.Icons.PENDING_ACTIONS_ROUNDED, ft.Colors.RED_500, "Fees"),
                ("Open Complaints", str(stats["pending_complaints"]), ft.Icons.REPORT_PROBLEM_ROUNDED, ft.Colors.AMBER_500, "Complaints"),
                ("User Satisfaction", sat, ft.Icons.STAR_ROUNDED, ft.Colors.INDIGO_500, "Quality Dashboard"),
            ]
        else:
            room = stats["student_room_number"] or "Not assigned"
            bed = str(stats["student_bed_number"]) if stats["student_bed_number"] is not None else "—"
            items = [
                ("Assigned Room", f"Room {room}", ft.Icons.MEETING_ROOM_ROUNDED, ft.Colors.INDIGO_500, "Rooms"),
                ("Assigned Bed", f"Bed #{bed}", ft.Icons.HOTEL_ROUNDED, ft.Colors.PURPLE_500, "Rooms"),
                ("Fees Paid", f"₹{stats['collected_fees']:,.0f}", ft.Icons.ACCOUNT_BALANCE_WALLET_ROUNDED, ft.Colors.GREEN_500, "Fees"),
                ("Fees Outstanding", f"₹{stats['pending_fees']:,.0f}", ft.Icons.PENDING_ACTIONS_ROUNDED, ft.Colors.RED_500, "Fees"),
                ("Your Complaints", str(stats["total_complaints"]), ft.Icons.CHAT_BUBBLE_ROUNDED, ft.Colors.AMBER_500, "Complaints"),
                ("Open Complaints", str(stats["pending_complaints"]), ft.Icons.REPORT_PROBLEM_ROUNDED, ft.Colors.RED_500, "Complaints"),
            ]

        # Render responsive grid of cards
        row1_cards = []
        row2_cards = []
        for idx, item in enumerate(items):
            title, value, icon, accent, target_view = item
            card = self._create_card(title, value, icon, accent, colors, target_view=target_view)
            if idx < 4:
                row1_cards.append(card)
            else:
                row2_cards.append(card)

        controls = [ft.Row(controls=row1_cards, spacing=8)]
        if row2_cards:
            controls.append(ft.Container(height=8))
            controls.append(ft.Row(controls=row2_cards, spacing=8))

        return ft.Column(controls=controls, spacing=0)

    def _create_card(self, title: str, value: str, icon: str, accent: str, colors: dict, target_view: str = None) -> ft.Control:
        card = ft.Container(
            content=ft.Row(
                controls=[
                    # Left accent bar
                    ft.Container(width=2.5, height=26, border_radius=1.5, bgcolor=accent),
                    ft.Column(
                        controls=[
                            ft.Row(
                                controls=[
                                    ft.Text(title.upper(), size=8.5, weight=ft.FontWeight.BOLD, color=colors["text_muted"]),
                                    ft.Icon(ft.Icons.ARROW_FORWARD_ROUNDED, size=11, color=colors["text_muted"]) if target_view else ft.Container(),
                                ],
                                spacing=4,
                            ),
                            ft.Text(value, size=13 if len(value) > 7 else 15, weight=ft.FontWeight.BOLD, color=colors["text"], no_wrap=True),
                        ],
                        spacing=2,
                        expand=True,
                    ),
                    ft.Container(
                        content=ft.Icon(icon, size=14, color=accent),
                        width=26,
                        height=26,
                        border_radius=6,
                        bgcolor=ft.Colors.with_opacity(0.12, accent),
                        alignment=ft.Alignment.CENTER,
                    ),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=12,
            ),
            expand=True,
            padding=ft.Padding.symmetric(horizontal=10, vertical=8),
            border_radius=12,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, colors["border"]),
            ink=True if target_view else False,
            on_click=(lambda _: self.load_view(target_view)) if target_view else None,
        )
        return card

    # ── Operations Visual Meters ──────────────────────────────────────────────
    def _build_operations_meters(self, stats: dict, colors: dict) -> ft.Control:
        if self.user["role"] != "admin":
            return ft.Container()

        # Occupancy meter
        total_beds = stats["total_beds"] or 1
        occ_ratio = min(1.0, max(0.0, (stats["occupied_beds"] or 0) / total_beds))

        # Fee collection meter
        total_fee = stats["total_fees_amount"] or 1
        fee_ratio = min(1.0, max(0.0, (stats["collected_fees"] or 0) / total_fee))

        # Complaint resolution meter
        total_comp = stats["total_complaints"] or 1
        comp_ratio = min(1.0, max(0.0, (stats["resolved_complaints"] or 0) / total_comp))

        card1 = self._meter_card(
            title="Bed Occupancy",
            subtitle=f"{stats['occupied_beds']} occupied of {stats['total_beds']} beds",
            ratio=occ_ratio,
            color=ft.Colors.INDIGO_500,
            colors=colors,
            target_view="Rooms",
        )
        card2 = self._meter_card(
            title="Fee Collection Rate",
            subtitle=f"₹{stats['collected_fees']:,.0f} of ₹{stats['total_fees_amount']:,.0f}",
            ratio=fee_ratio,
            color=ft.Colors.GREEN_500,
            colors=colors,
            target_view="Fees",
        )
        card3 = self._meter_card(
            title="Complaint Resolution",
            subtitle=f"{stats['resolved_complaints']} resolved of {stats['total_complaints']} complaints",
            ratio=comp_ratio,
            color=ft.Colors.AMBER_500,
            colors=colors,
            target_view="Complaints",
        )

        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Text("Operations Health", size=12.5, weight=ft.FontWeight.BOLD),
                    ft.Container(height=8),
                    ft.Row(controls=[card1, card2, card3], spacing=8),
                ],
            ),
        )

    def _meter_card(self, title: str, subtitle: str, ratio: float, color: str, colors: dict, target_view: str = None) -> ft.Control:
        percentage = int(ratio * 100)
        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Row(
                                controls=[
                                    ft.Text(title, size=10, weight=ft.FontWeight.BOLD),
                                    ft.Icon(ft.Icons.ARROW_FORWARD_ROUNDED, size=12, color=colors["text_muted"]) if target_view else ft.Container(),
                                ],
                                spacing=4,
                            ),
                            ft.Text(f"{percentage}%", size=10, weight=ft.FontWeight.BOLD, color=color),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                    ft.Container(height=4),
                    ft.ProgressBar(value=ratio, color=color, bgcolor=colors["border"], height=4, border_radius=2),
                    ft.Container(height=4),
                    ft.Text(subtitle, size=8.5, color=colors["text_muted"]),
                ],
                spacing=2,
            ),
            expand=True,
            padding=ft.Padding.symmetric(horizontal=9, vertical=7),
            border_radius=8,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, colors["border"]),
            ink=True if target_view else False,
            on_click=(lambda _: self.load_view(target_view)) if target_view else None,
        )

    # ── Recent Activity ───────────────────────────────────────────────────────
    def _build_recent_activity(self, stats: dict, colors: dict) -> ft.Control:
        cols = []

        # Complaints list
        comp_items = []
        for r in stats.get("recent_complaints", [])[:5]:
            comp_items.append(
                ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Icon(ft.Icons.REPORT_ROUNDED, size=14, color=ft.Colors.AMBER_500),
                            ft.Column(
                                controls=[
                                    ft.Text(f"{r[1]} · {r[3]}", size=12, weight=ft.FontWeight.BOLD),
                                    ft.Text(f"{r[4]} · {r[6] or 'Pending'}", size=10, color=colors["text_muted"]),
                                ],
                                spacing=1,
                                expand=True,
                            ),
                        ],
                        spacing=8,
                    ),
                    padding=ft.Padding.symmetric(vertical=3, horizontal=6),
                    border_radius=8,
                    bgcolor=colors["surface_alt"],
                    ink=True,
                    on_click=lambda _: self.load_view("Complaints"),
                )
            )
        cols.append(self._activity_box("Recent Complaints", comp_items or [ft.Text("No complaints logged", size=11, color=colors["text_muted"])], colors, target_view="Complaints"))

        # Payments list
        pay_items = []
        for r in stats.get("recent_payments", [])[:5]:
            pay_items.append(
                ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Icon(ft.Icons.PAYMENTS_ROUNDED, size=14, color=ft.Colors.GREEN_500),
                            ft.Column(
                                controls=[
                                    ft.Text(f"{r[1]} · ₹{float(r[4]):,.2f}", size=12, weight=ft.FontWeight.BOLD),
                                    ft.Text(f"{r[5] or 'Payment'} · {r[6] or '—'}", size=10, color=colors["text_muted"]),
                                ],
                                spacing=1,
                                expand=True,
                            ),
                        ],
                        spacing=8,
                    ),
                    padding=ft.Padding.symmetric(vertical=3, horizontal=6),
                    border_radius=8,
                    bgcolor=colors["surface_alt"],
                    ink=True,
                    on_click=lambda _: self.load_view("Fees"),
                )
            )
        cols.append(self._activity_box("Recent Payments", pay_items or [ft.Text("No payments recorded", size=11, color=colors["text_muted"])], colors, target_view="Fees"))

        if self.user["role"] == "admin":
            stu_items = []
            for r in stats.get("recent_students", [])[:5]:
                stu_items.append(
                    ft.Container(
                        content=ft.Row(
                            controls=[
                                ft.Icon(ft.Icons.PERSON_ADD_ROUNDED, size=14, color=ft.Colors.INDIGO_500),
                                ft.Column(
                                    controls=[
                                        ft.Text(f"{r[1]} · {r[0]}", size=12, weight=ft.FontWeight.BOLD),
                                        ft.Text(f"Registered {r[2] or '—'}", size=10, color=colors["text_muted"]),
                                    ],
                                    spacing=1,
                                    expand=True,
                                ),
                            ],
                            spacing=8,
                        ),
                        padding=ft.Padding.symmetric(vertical=3, horizontal=6),
                        border_radius=8,
                        bgcolor=colors["surface_alt"],
                        ink=True,
                        on_click=lambda _: self.load_view("Students"),
                    )
                )
            cols.append(self._activity_box("Recent Registrations", stu_items or [ft.Text("No new registrations", size=11, color=colors["text_muted"])], colors, target_view="Students"))

        return ft.Row(controls=cols, spacing=14)

    def _activity_box(self, title: str, items: list, colors: dict, target_view: str = None) -> ft.Control:
        header_row = ft.Row(
            controls=[
                ft.Text(title, size=11, weight=ft.FontWeight.BOLD),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        )
        if target_view:
            header_row.controls.append(
                ft.TextButton(
                    content=ft.Row([ft.Text("View All", size=9), ft.Icon(ft.Icons.ARROW_FORWARD_ROUNDED, size=12)], spacing=2),
                    on_click=lambda _: self.load_view(target_view),
                )
            )
        return ft.Container(
            content=ft.Column(
                controls=[
                    header_row,
                    ft.Divider(height=1, color=colors["border"]),
                    ft.Column(controls=items, spacing=6),
                ],
                spacing=8,
            ),
            expand=True,
            padding=ft.Padding.symmetric(horizontal=9, vertical=7),
            border_radius=8,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, colors["border"]),
        )

    # ── Theme Toggle ──────────────────────────────────────────────────────────
    def toggle_theme(self):
        new_mode = ft.ThemeMode.LIGHT if self.app_page.theme_mode == ft.ThemeMode.DARK else ft.ThemeMode.DARK
        self.app_page.theme_mode = new_mode
        colors = get_colors(new_mode == ft.ThemeMode.DARK)
        self.app_page.bgcolor = colors["page"]

        # Rebuild sidebar & active view
        self.sidebar = self._build_sidebar()
        self.controls[0] = self.sidebar
        self.load_view(self.current_menu)
        self.app_page.update()


    # ── Phase 9: Warden Operations Checklist Section ──────────────────────────
    def _build_warden_checklist_section(self, colors: dict, is_dark: bool) -> ft.Control:
        from services.erp_integration_service import get_daily_checklist, toggle_daily_checklist_item

        try:
            items = get_daily_checklist(actor=self.user)
        except Exception:
            items = []

        total_cnt = len(items)
        done_cnt = sum(1 for it in items if it.get("is_completed"))
        pct = int((done_cnt / total_cnt * 100)) if total_cnt > 0 else 0

        chk_controls = []
        for it in items:
            key = it.get("item_key")
            title = it.get("title")
            cat = it.get("category")
            is_done = it.get("is_completed")

            def _on_change(e, item_k=key):
                toggle_daily_checklist_item(item_k, e.control.value, actor=self.user)
                self.load_view("Dashboard")

            chk_controls.append(
                ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Checkbox(
                                value=is_done,
                                on_change=_on_change,
                                active_color=ft.Colors.GREEN_600,
                            ),
                            ft.Column([
                                ft.Text(
                                    title,
                                    size=12,
                                    weight=ft.FontWeight.W_500,
                                    color=colors["text_muted"] if is_done else colors["text"],
                                    style=ft.TextStyle(decoration=ft.TextDecoration.LINE_THROUGH if is_done else None),
                                ),
                                ft.Text(cat, size=9.5, color=colors["text_muted"]),
                            ], spacing=1, expand=True),
                        ],
                        spacing=8,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    padding=ft.Padding.symmetric(horizontal=8, vertical=4),
                    border_radius=6,
                    bgcolor=ft.Colors.with_opacity(0.04, ft.Colors.BLACK) if not is_done else ft.Colors.with_opacity(0.05, ft.Colors.GREEN_500),
                )
            )

        header_row = ft.Row(
            controls=[
                ft.Row([
                    ft.Icon(ft.Icons.CHECKLIST_RTL_ROUNDED, color=ft.Colors.INDIGO_600 if not is_dark else ft.Colors.INDIGO_400, size=20),
                    ft.Text("Daily Operational Inspection Checklist", size=14, weight=ft.FontWeight.BOLD, color=colors["text"]),
                ], spacing=8),
                ft.Container(
                    content=ft.Text(f"{done_cnt}/{total_cnt} Completed ({pct}%)", size=10.5, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                    padding=ft.Padding.symmetric(horizontal=8, vertical=3),
                    border_radius=6,
                    bgcolor=ft.Colors.GREEN_600 if pct == 100 else ft.Colors.INDIGO_600,
                ),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        )

        return ft.Container(
            content=ft.Column(
                controls=[
                    header_row,
                    ft.ProgressBar(value=pct / 100.0, color=ft.Colors.GREEN_500, bgcolor=colors["border"]),
                    ft.ResponsiveRow(
                        controls=[
                            ft.Container(content=c, col={"xs": 12, "md": 6}) for c in chk_controls
                        ],
                        spacing=6,
                    ),
                ],
                spacing=10,
            ),
            padding=16,
            border_radius=12,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, colors["border"]),
        )

    # ── Phase 9: Warden Department Tasks & Pending Escalations Section ────────
    def _build_warden_department_tasks_section(self, colors: dict, is_dark: bool) -> ft.Control:
        from services.erp_integration_service import get_department_scorecards, get_critical_alerts

        try:
            alerts = get_critical_alerts(actor=self.user)
            sc = get_department_scorecards(actor=self.user)
        except Exception:
            alerts = []
            sc = {}

        task_tiles = [
            ("Unresolved Complaints", f"{sc.get('maintenance', {}).get('total_tickets', 0) - sc.get('maintenance', {}).get('resolved_tickets', 0)} Active", ft.Icons.HANDYMAN_ROUNDED, ft.Colors.ORANGE_600, "Complaints"),
            ("Housekeeping Inspections", f"{sc.get('housekeeping', {}).get('total_tasks', 0) - sc.get('housekeeping', {}).get('completed_tasks', 0)} Pending", ft.Icons.CLEANING_SERVICES_ROUNDED, ft.Colors.CYAN_600, "Quality Dashboard"),
            ("Active Gate Visitors", f"{sc.get('security', {}).get('active_visitors_inside', 0)} Inside", ft.Icons.DOOR_SLIDING_ROUNDED, ft.Colors.PURPLE_600, "Attendance"),
            ("Dining Reviews & Diets", f"{sc.get('mess', {}).get('active_special_diets', 0)} Diets", ft.Icons.RESTAURANT_ROUNDED, ft.Colors.AMBER_600, "Mess Menu"),
        ]

        cards = []
        for label, val_str, icon, col, nav_tgt in task_tiles:
            cards.append(
                ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Icon(icon, size=20, color=col),
                            ft.Column([
                                ft.Text(label, size=11, color=colors["text_muted"]),
                                ft.Text(val_str, size=13, weight=ft.FontWeight.BOLD, color=colors["text"]),
                            ], spacing=1, expand=True),
                            ft.Icon(ft.Icons.ARROW_FORWARD_IOS_ROUNDED, size=12, color=colors["text_muted"]),
                        ],
                        spacing=8,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    padding=10,
                    border_radius=8,
                    bgcolor=colors["surface_alt"],
                    border=ft.Border.all(1, colors["border"]),
                    col={"xs": 12, "sm": 6, "md": 3},
                    ink=True,
                    on_click=lambda _, t=nav_tgt: self.load_view(t),
                )
            )

        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row([
                        ft.Icon(ft.Icons.TASK_ALT_ROUNDED, color=ft.Colors.INDIGO_600 if not is_dark else ft.Colors.INDIGO_400, size=18),
                        ft.Text("Departmental Operations & Task Telemetry", size=13.5, weight=ft.FontWeight.BOLD, color=colors["text"]),
                    ], spacing=6),
                    ft.ResponsiveRow(controls=cards, spacing=8),
                ],
                spacing=10,
            ),
            padding=14,
            border_radius=12,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, colors["border"]),
        )

    def _build_operations_checklist_view(self) -> ft.Control:
        is_dark = self.app_page.theme_mode == ft.ThemeMode.DARK
        colors = get_colors(is_dark)
        checklist = self._build_warden_checklist_section(colors, is_dark)
        return ft.Column([
            ft.Text("Hostel Daily Operations & Inspection Checklist", size=18, weight=ft.FontWeight.BOLD, color=colors["text"]),
            ft.Text("Systematic daily verification roster across dining, sanitation, security, and attendance.", size=12, color=colors["text_muted"]),
            ft.Container(height=10),
            checklist,
        ], spacing=8, expand=True, scroll=ft.ScrollMode.AUTO)

    def _build_department_tasks_view(self) -> ft.Control:
        is_dark = self.app_page.theme_mode == ft.ThemeMode.DARK
        colors = get_colors(is_dark)
        tasks = self._build_warden_department_tasks_section(colors, is_dark)
        return ft.Column([
            ft.Text("Cross-Departmental Tasks & Escalations", size=18, weight=ft.FontWeight.BOLD, color=colors["text"]),
            ft.Text("Central monitoring of open work orders, security desk entries, and meal dietary needs.", size=12, color=colors["text_muted"]),
            ft.Container(height=10),
            tasks,
        ], spacing=8, expand=True, scroll=ft.ScrollMode.AUTO)
