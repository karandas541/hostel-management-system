"""Modern SaaS Rooms & Allocations View built with Flet.
Hierarchical Floor -> Corridor/Block -> Room -> Resident Bed breakdown.
"""

import re
import flet as ft
from services.room_service import (
    get_all_rooms,
    add_room,
    allocate_room,
    get_allocations,
    deallocate_room,
    delete_room,
    get_room_occupants,
)
from services.student_service import get_all_students
from flet_views.theme import get_colors, build_responsive_table


# Pre-defined wing labels for common block codes
BLOCK_WING_LABELS = {
    "Block A": "East Wing",
    "Block B": "West Wing",
    "Block C": "North Wing",
    "Block D": "South Wing",
    "Block E": "East Wing (Upper)",
    "Block F": "West Wing (Upper)",
}

FLOOR_LABELS = {
    0: "Ground Floor",
    1: "Floor 1 (Ground / Lower)",
    2: "Floor 2 (1st Floor)",
    3: "Floor 3 (2nd Floor)",
    4: "Floor 4 (3rd Floor)",
}


def _safe_student_id(item) -> str:
    """Safely extract student ID from either dict or tuple/list record."""
    if isinstance(item, dict):
        return str(item.get("student_id") or item.get("id") or "").strip()
    if isinstance(item, (list, tuple)):
        return str(item[1] if len(item) > 1 else item[0]).strip()
    return str(item or "").strip()


def _safe_student_name(item) -> str:
    """Safely extract student name from either dict or tuple/list record."""
    if isinstance(item, dict):
        return str(item.get("name") or "Student").strip()
    if isinstance(item, (list, tuple)):
        return str(item[2] if len(item) > 2 else "Student").strip()
    return "Student"


def _safe_student_course(item) -> str:
    """Safely extract student course from either dict or tuple/list record."""
    if isinstance(item, dict):
        return str(item.get("course") or "General").strip()
    if isinstance(item, (list, tuple)):
        return str(item[3] if len(item) > 3 else "General").strip()
    return "General"


class RoomsSubView(ft.Column):
    def __init__(self, page: ft.Page, user: dict):
        super().__init__()
        self.app_page = page
        self.user = user
        self.expand = True
        self.spacing = 14

        self.selected_floor = "All"  # "All", or int string "1", "2", "3"

        self.kpi_container = ft.Row(wrap=True, spacing=10)
        self.filter_bar_container = ft.Row(wrap=True, spacing=10, vertical_alignment=ft.CrossAxisAlignment.CENTER)
        self.hierarchy_container = ft.Column(spacing=18)
        self.allocations_container = ft.Column(spacing=10)

        self.controls = [
            self._build_header(),
            ft.Container(
                content=ft.Column(
                    controls=[
                        self.kpi_container,
                        self.filter_bar_container,
                        self.hierarchy_container,
                        ft.Container(height=8),
                        ft.Divider(height=1),
                        ft.Container(height=4),
                        ft.Row(
                            controls=[
                                ft.Row(
                                    controls=[
                                        ft.Icon(ft.Icons.TABLE_CHART_ROUNDED, size=15, color=ft.Colors.INDIGO_500),
                                        ft.Text(
                                            "My Room Allocations & Roommates" if self.user.get("role") == "student" else "Hostel Bed Allocations Ledger",
                                            size=13,
                                            weight=ft.FontWeight.BOLD,
                                        ),
                                    ],
                                    spacing=6,
                                ),
                                ft.Text(
                                    "Real-time list of students and their assigned bed numbers" if self.user.get("role") != "student" else "Your active room and roommate details",
                                    size=10,
                                    color=get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)["text_muted"],
                                ),
                            ],
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                            vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        ),
                        self.allocations_container,
                    ],
                    scroll=ft.ScrollMode.AUTO,
                    expand=True,
                    spacing=12,
                ),
                expand=True,
                padding=14,
            ),
        ]
        self.load_data()

    def _build_header(self) -> ft.Control:
        is_admin = self.user.get("role") in ("admin", "owner")
        colors = get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)

        buttons = []
        if is_admin:
            buttons.extend([
                ft.FilledButton(
                    content=ft.Row(
                        controls=[
                            ft.Icon(ft.Icons.BED_ROUNDED, size=13, color=ft.Colors.WHITE),
                            ft.Text("Assign Room & Bed", size=11, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                        ],
                        spacing=6,
                    ),
                    style=ft.ButtonStyle(
                        bgcolor=ft.Colors.INDIGO_600,
                        shape=ft.RoundedRectangleBorder(radius=10),
                        padding=ft.Padding.symmetric(horizontal=12, vertical=7),
                    ),
                    on_click=lambda _: self._open_allocate_dialog(),
                ),
                ft.OutlinedButton(
                    content=ft.Row(
                        controls=[
                            ft.Icon(ft.Icons.ADD_HOME_ROUNDED, size=13),
                            ft.Text("Add Room", size=11, weight=ft.FontWeight.BOLD),
                        ],
                        spacing=6,
                    ),
                    style=ft.ButtonStyle(
                        shape=ft.RoundedRectangleBorder(radius=10),
                        padding=ft.Padding.symmetric(horizontal=12, vertical=7),
                    ),
                    on_click=self._open_add_room_dialog,
                ),
            ])

        return ft.Row(
            controls=[
                ft.Column(
                    controls=[
                        ft.Text(
                            "Rooms & Bed Allocations" if self.user.get("role") != "student" else "My Room & Bed Details",
                            size=16,
                            weight=ft.FontWeight.BOLD,
                        ),
                        ft.Text(
                            "Hierarchical floor, corridor block, room capacity, and resident bed allocations" if self.user.get("role") != "student" else "Real-time details of your room and roommates",
                            size=10.5,
                            color=colors["text_muted"],
                        ),
                    ],
                    spacing=2,
                    expand=True,
                ),
                ft.Row(controls=buttons, spacing=8),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

    def load_data(self):
        colors = get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)
        is_admin = self.user.get("role") in ("admin", "owner")
        is_student = self.user.get("role") == "student"

        try:
            raw_rooms = get_all_rooms(actor=self.user)
            allocations = get_allocations(actor=self.user, include_roommates=True)
        except Exception as err:
            self.hierarchy_container.controls = [ft.Text(f"Error loading room data: {err}", color=ft.Colors.RED_400)]
            self.app_page.update()
            return

        # Sort rooms numerically/alphabetically
        def _room_sort_key(r):
            parts = re.split(r"(\d+)", str(r[1] or ""))
            parsed = []
            for p in parts:
                if p.isdigit():
                    parsed.append((0, int(p)))
                elif p:
                    parsed.append((1, p.lower()))
            return parsed

        raw_rooms.sort(key=_room_sort_key)

        # Build allocations lookup map by room number string:
        # alloc: (alloc_id, student_id, student_name, room_number, floor, bed_number, allocated_at)
        allocations_by_room = {}
        for alloc in allocations:
            rnum_str = str(alloc[3])
            allocations_by_room.setdefault(rnum_str, []).append(alloc)

        # For student role: only display student's own room
        if is_student:
            student_room_num = str(allocations[0][3]) if allocations else None
            if student_room_num:
                rooms = [r for r in raw_rooms if str(r[1]) == student_room_num]
            else:
                rooms = []
        else:
            rooms = raw_rooms

        # ── 1. KPI Metrics Cards ──────────────────────────────────────────
        total_rooms = len(rooms)
        total_cap = sum(r[3] or 0 for r in rooms)
        total_occ = sum(r[4] or 0 for r in rooms)
        total_avail = max(total_cap - total_occ, 0)
        occ_rate = round((total_occ / total_cap * 100), 1) if total_cap > 0 else 0.0

        if not is_student:
            self.kpi_container.controls = [
                self._build_kpi_card("Total Rooms", str(total_rooms), ft.Icons.MEETING_ROOM_ROUNDED, ft.Colors.BLUE_600, colors),
                self._build_kpi_card("Total Capacity", f"{total_cap} Beds", ft.Icons.HOTEL_ROUNDED, ft.Colors.INDIGO_600, colors),
                self._build_kpi_card("Occupied Beds", str(total_occ), ft.Icons.PEOPLE_ALT_ROUNDED, ft.Colors.AMBER_600, colors),
                self._build_kpi_card("Available Beds", str(total_avail), ft.Icons.CHECK_CIRCLE_OUTLINE_ROUNDED, ft.Colors.GREEN_600, colors),
                self._build_kpi_card("Occupancy Rate", f"{occ_rate}%", ft.Icons.PIE_CHART_OUTLINE_ROUNDED, ft.Colors.TEAL_600, colors),
            ]
        else:
            self.kpi_container.controls = []

        # ── 2. Floor Filter Bar ───────────────────────────────────────────
        unique_floors = sorted(list({int(r[2] or 1) for r in rooms})) if rooms else [1]

        if not is_student and len(unique_floors) > 1:
            floor_tabs = []

            # "All Floors" tab
            is_active_all = self.selected_floor == "All"
            floor_tabs.append(
                ft.Container(
                    content=ft.Text(
                        "All Floors",
                        size=10.5,
                        weight=ft.FontWeight.BOLD if is_active_all else ft.FontWeight.NORMAL,
                        color=ft.Colors.WHITE if is_active_all else colors["text"],
                    ),
                    bgcolor=ft.Colors.INDIGO_600 if is_active_all else colors["surface"],
                    padding=ft.Padding.symmetric(horizontal=12, vertical=6),
                    border_radius=8,
                    border=ft.Border.all(1, ft.Colors.INDIGO_600 if is_active_all else colors["border"]),
                    ink=True,
                    on_click=lambda e: self._set_floor_filter("All"),
                )
            )

            for fl in unique_floors:
                is_active = str(self.selected_floor) == str(fl)
                fl_title = FLOOR_LABELS.get(fl, f"Floor {fl}")
                floor_tabs.append(
                    ft.Container(
                        content=ft.Text(
                            fl_title,
                            size=10.5,
                            weight=ft.FontWeight.BOLD if is_active else ft.FontWeight.NORMAL,
                            color=ft.Colors.WHITE if is_active else colors["text"],
                        ),
                        bgcolor=ft.Colors.INDIGO_600 if is_active else colors["surface"],
                        padding=ft.Padding.symmetric(horizontal=12, vertical=6),
                        border_radius=8,
                        border=ft.Border.all(1, ft.Colors.INDIGO_600 if is_active else colors["border"]),
                        ink=True,
                        on_click=lambda e, f=str(fl): self._set_floor_filter(f),
                    )
                )

            self.filter_bar_container.controls = [
                ft.Row(
                    controls=[
                        ft.Icon(ft.Icons.APARTMENT_ROUNDED, size=15, color=colors["text_muted"]),
                        ft.Text("Floor Filter:", size=11, weight=ft.FontWeight.BOLD, color=colors["text_muted"]),
                    ],
                    spacing=6,
                ),
                ft.Row(controls=floor_tabs, spacing=6, wrap=True),
            ]
        else:
            self.filter_bar_container.controls = []

        # ── 3. Build Hierarchical Sections (Floor -> Corridor/Block -> Rooms -> Beds) ────
        if not rooms:
            empty_msg = "You have not been allocated a room yet. Please contact hostel administration." if is_student else "No rooms configured yet. Click 'Add Room' above to create rooms."
            self.hierarchy_container.controls = [
                ft.Container(
                    content=ft.Column(
                        controls=[
                            ft.Icon(ft.Icons.BED_ROUNDED, size=38, color=colors["text_muted"]),
                            ft.Text(empty_msg, size=12, color=colors["text_muted"], text_align=ft.TextAlign.CENTER),
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=6,
                    ),
                    padding=24,
                    alignment=ft.Alignment(0, 0),
                )
            ]
        else:
            floors_map = {}
            for r in rooms:
                fl = int(r[2] or 1)
                floors_map.setdefault(fl, []).append(r)

            target_floors = sorted(floors_map.keys())
            if self.selected_floor != "All":
                try:
                    target_floor_int = int(self.selected_floor)
                    target_floors = [f for f in target_floors if f == target_floor_int]
                except ValueError:
                    pass

            hierarchy_controls = []

            for fl in target_floors:
                floor_rooms = floors_map.get(fl, [])
                fl_title = FLOOR_LABELS.get(fl, f"Floor {fl}")

                fl_cap = sum(r[3] or 0 for r in floor_rooms)
                fl_occ = sum(r[4] or 0 for r in floor_rooms)
                fl_avail = max(fl_cap - fl_occ, 0)

                # Floor Header Card
                floor_header = ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Row(
                                controls=[
                                    ft.Container(
                                        content=ft.Icon(ft.Icons.APARTMENT_ROUNDED, size=16, color=ft.Colors.INDIGO_600),
                                        padding=6,
                                        border_radius=8,
                                        bgcolor=ft.Colors.with_opacity(0.12, ft.Colors.INDIGO_600),
                                    ),
                                    ft.Column(
                                        controls=[
                                            ft.Text(f"{fl_title}", size=13, weight=ft.FontWeight.BOLD),
                                            ft.Text(f"{len(floor_rooms)} Rooms • {fl_cap} Total Beds Capacity", size=9.5, color=colors["text_muted"]),
                                        ],
                                        spacing=1,
                                    ),
                                ],
                                spacing=8,
                            ),
                            ft.Row(
                                controls=[
                                    ft.Container(
                                        content=ft.Text(f"{fl_occ} Occupied", size=9, weight=ft.FontWeight.BOLD, color=ft.Colors.AMBER_700),
                                        padding=ft.Padding.symmetric(horizontal=7, vertical=2),
                                        border_radius=6,
                                        bgcolor=ft.Colors.with_opacity(0.12, ft.Colors.AMBER_500),
                                    ),
                                    ft.Container(
                                        content=ft.Text(f"{fl_avail} Available", size=9, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_700),
                                        padding=ft.Padding.symmetric(horizontal=7, vertical=2),
                                        border_radius=6,
                                        bgcolor=ft.Colors.with_opacity(0.12, ft.Colors.GREEN_500),
                                    ),
                                ],
                                spacing=6,
                            ),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    padding=ft.Padding.symmetric(horizontal=12, vertical=8),
                    border_radius=10,
                    bgcolor=colors["surface_alt"],
                    border=ft.Border.all(1, colors["border"]),
                )

                # Group rooms within this floor by corridor / block
                blocks_map = {}
                for r in floor_rooms:
                    blk = r[8] if len(r) > 8 and r[8] else f"Block {'A' if fl <= 1 else ('C' if fl == 2 else 'E')}"
                    blocks_map.setdefault(blk, []).append(r)

                corridor_controls = []
                for blk_name in sorted(blocks_map.keys()):
                    blk_rooms = blocks_map[blk_name]
                    wing_label = BLOCK_WING_LABELS.get(blk_name, "Hostel Corridor")
                    blk_occ = sum(r[4] or 0 for r in blk_rooms)
                    blk_cap = sum(r[3] or 0 for r in blk_rooms)
                    blk_avail = max(blk_cap - blk_occ, 0)

                    # Corridor Section Header with clear structured labeling
                    corridor_header = ft.Container(
                        content=ft.Row(
                            controls=[
                                ft.Row(
                                    controls=[
                                        ft.Icon(ft.Icons.LOCATION_ON_ROUNDED, size=14, color=ft.Colors.INDIGO_600),
                                        ft.Text(f"Corridor: {blk_name}", size=11.5, weight=ft.FontWeight.BOLD),
                                        ft.Container(
                                            content=ft.Text(wing_label, size=8.5, color=colors["text_muted"], weight=ft.FontWeight.BOLD),
                                            padding=ft.Padding.symmetric(horizontal=6, vertical=1.5),
                                            border_radius=4,
                                            bgcolor=ft.Colors.with_opacity(0.08, ft.Colors.INDIGO_500),
                                        ),
                                    ],
                                    spacing=6,
                                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                ),
                                ft.Row(
                                    controls=[
                                        ft.Container(
                                            content=ft.Text(f"{len(blk_rooms)} Rooms", size=8.5, weight=ft.FontWeight.BOLD, color=ft.Colors.INDIGO_600),
                                            padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                                            border_radius=4,
                                            bgcolor=ft.Colors.with_opacity(0.10, ft.Colors.INDIGO_600),
                                        ),
                                        ft.Container(
                                            content=ft.Text(f"{blk_occ}/{blk_cap} Beds Assigned", size=8.5, weight=ft.FontWeight.BOLD, color=ft.Colors.AMBER_800),
                                            padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                                            border_radius=4,
                                            bgcolor=ft.Colors.with_opacity(0.10, ft.Colors.AMBER_600),
                                        ),
                                        ft.Container(
                                            content=ft.Text(f"{blk_avail} Available", size=8.5, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_800),
                                            padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                                            border_radius=4,
                                            bgcolor=ft.Colors.with_opacity(0.10, ft.Colors.GREEN_600),
                                        ),
                                    ],
                                    spacing=5,
                                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                ),
                            ],
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                            vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        ),
                        padding=ft.Padding.symmetric(horizontal=10, vertical=6),
                        border_radius=6,
                        bgcolor=colors["surface_alt"],
                        border=ft.Border.all(1, colors["border"]),
                    )

                    # Room cards grid: Responsive 3-column row with identical uniform cards
                    room_cards_row = ft.ResponsiveRow(spacing=10, run_spacing=10)
                    for r in blk_rooms:
                        room_id, r_num, floor_val, cap, occ, avail, status, room_type = r[:8]
                        blk_tag = r[8] if len(r) > 8 else blk_name
                        card = self._build_room_card(
                            room_id=room_id,
                            r_num=r_num,
                            floor=floor_val,
                            cap=cap,
                            occ=occ,
                            avail=avail,
                            status=status,
                            block=blk_tag,
                            allocations=allocations_by_room.get(str(r_num), []),
                            colors=colors,
                            is_admin=is_admin,
                        )
                        room_cards_row.controls.append(card)

                    corridor_controls.extend([
                        corridor_header,
                        room_cards_row,
                        ft.Container(height=4),
                    ])

                floor_section = ft.Column(
                    controls=[
                        floor_header,
                        ft.Container(
                            content=ft.Column(controls=corridor_controls, spacing=8),
                            padding=ft.Padding.only(left=4, right=4),
                        ),
                    ],
                    spacing=8,
                )
                hierarchy_controls.append(floor_section)

            self.hierarchy_container.controls = hierarchy_controls

        # ── 4. Render Active Allocations Ledger Table ───────────────────────
        try:
            if not allocations:
                self.allocations_container.controls = [
                    ft.Container(
                        content=ft.Text("No active room allocations currently.", color=colors["text_muted"], size=11),
                        padding=12,
                    )
                ]
            else:
                rows = []
                for alloc in allocations:
                    alloc_id, sid, sname, rnum, flr, bed_num, alloc_date = alloc

                    actions = []
                    if is_admin:
                        actions.append(
                            ft.IconButton(
                                icon=ft.Icons.LOGOUT_ROUNDED,
                                icon_size=13,
                                icon_color=ft.Colors.AMBER_700,
                                tooltip=f"Vacate Bed #{bed_num} for {sname}",
                                on_click=lambda e, st_id=sid, st_name=sname: self._confirm_vacate(st_id, st_name),
                            )
                        )

                    bed_badge = ft.Container(
                        content=ft.Text(f"Bed #{bed_num}", size=8.5, weight=ft.FontWeight.BOLD, color=ft.Colors.INDIGO_500),
                        padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                        border_radius=6,
                        bgcolor=ft.Colors.with_opacity(0.12, ft.Colors.INDIGO_500),
                    )

                    row_cells = [
                        ft.Text(str(sid), size=10, weight=ft.FontWeight.BOLD, no_wrap=True),
                        ft.Text(str(sname), size=10, weight=ft.FontWeight.W_500, no_wrap=True, overflow=ft.TextOverflow.ELLIPSIS),
                        ft.Text(f"Room {rnum} (Floor {flr})", size=9.5, no_wrap=True, overflow=ft.TextOverflow.ELLIPSIS),
                        bed_badge,
                        ft.Text(str(alloc_date or "—")[:16], size=9, no_wrap=True),
                    ]
                    if is_admin:
                        row_cells.append(ft.Row(actions) if actions else ft.Text("—", size=9.5))

                    rows.append(row_cells)

                if is_admin:
                    columns = [
                        {"title": "STUDENT ID", "weight": 14},
                        {"title": "STUDENT NAME", "weight": 24},
                        {"title": "ROOM & FLOOR", "weight": 20},
                        {"title": "BED NUMBER", "weight": 14},
                        {"title": "ALLOCATED ON", "weight": 18},
                        {"title": "ACTIONS", "weight": 10},
                    ]
                else:
                    columns = [
                        {"title": "STUDENT ID", "weight": 16},
                        {"title": "STUDENT NAME", "weight": 28},
                        {"title": "ROOM & FLOOR", "weight": 24},
                        {"title": "BED NUMBER", "weight": 16},
                        {"title": "ALLOCATED ON", "weight": 16},
                    ]

                table = build_responsive_table(
                    columns=columns,
                    rows=rows,
                    colors=colors,
                    empty_message="No active room allocations currently.",
                )
                self.allocations_container.controls = [
                    ft.Container(
                        content=table,
                        padding=10,
                        border_radius=10,
                        bgcolor=colors["surface"],
                        border=ft.Border.all(1, colors["border"]),
                    )
                ]
        except Exception as err:
            self.allocations_container.controls = [ft.Text(f"Error loading allocations ledger: {err}", color=ft.Colors.RED_400)]

        self.app_page.update()

    def _build_kpi_card(self, title: str, value: str, icon: str, color_val: str, colors: dict) -> ft.Control:
        return ft.Container(
            content=ft.Row(
                controls=[
                    ft.Container(
                        content=ft.Icon(icon, size=15, color=color_val),
                        padding=7,
                        border_radius=8,
                        bgcolor=ft.Colors.with_opacity(0.12, color_val),
                    ),
                    ft.Column(
                        controls=[
                            ft.Text(title, size=9, color=colors["text_muted"], weight=ft.FontWeight.W_500),
                            ft.Text(value, size=13, weight=ft.FontWeight.BOLD),
                        ],
                        spacing=1,
                    ),
                ],
                spacing=8,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            width=155,
            padding=ft.Padding.symmetric(horizontal=9, vertical=7),
            border_radius=10,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, colors["border"]),
        )

    def _build_room_card(
        self,
        room_id,
        r_num,
        floor,
        cap,
        occ,
        avail,
        status,
        block,
        allocations: list,
        colors: dict,
        is_admin: bool,
    ) -> ft.Control:
        """Builds a clean, compact room card featuring streamlined resident beds."""
        ratio = occ / cap if cap else 0
        status_color = ft.Colors.GREEN_600 if status == "Available" else (ft.Colors.AMBER_600 if status == "Partially Occupied" else ft.Colors.RED_500)

        # Header actions
        header_actions = [
            ft.Container(
                content=ft.Text(status, size=7.5, weight=ft.FontWeight.BOLD, color=status_color),
                padding=ft.Padding.symmetric(horizontal=5, vertical=1.5),
                border_radius=6,
                bgcolor=ft.Colors.with_opacity(0.12, status_color),
            ),
        ]
        if is_admin and occ == 0:
            header_actions.append(
                ft.IconButton(
                    icon=ft.Icons.DELETE_OUTLINE_ROUNDED,
                    icon_size=13,
                    icon_color=ft.Colors.RED_400,
                    tooltip=f"Delete Room {r_num}",
                    padding=2,
                    on_click=lambda e, rn=r_num, o=occ: self._confirm_delete_room(rn, o),
                )
            )

        # Map bed number -> allocation record
        bed_map = {alloc[5]: alloc for alloc in allocations}

        # Build sleek 1-line bed items
        bed_rows = []
        for b_num in range(1, (cap or 0) + 1):
            if b_num in bed_map:
                # Bed is occupied
                alloc_item = bed_map[b_num]
                sid = str(alloc_item[1])
                sname = str(alloc_item[2])

                action_btn = ft.Container()
                if is_admin:
                    action_btn = ft.Container(
                        content=ft.Row(
                            controls=[
                                ft.Icon(ft.Icons.DOOR_BACK_DOOR_OUTLINED, size=9, color=ft.Colors.RED_500),
                                ft.Text("Vacate", size=7.5, color=ft.Colors.RED_500, weight=ft.FontWeight.BOLD),
                            ],
                            spacing=1,
                        ),
                        padding=ft.Padding.symmetric(horizontal=4, vertical=1),
                        border_radius=4,
                        bgcolor=ft.Colors.with_opacity(0.10, ft.Colors.RED_500),
                        ink=True,
                        tooltip=f"Vacate Bed #{b_num} for {sname}",
                        on_click=lambda e, s_id=sid, s_name=sname: self._confirm_vacate(s_id, s_name),
                    )

                bed_entry = ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Row(
                                controls=[
                                    ft.Text(f"Bed {b_num}:", size=8.5, weight=ft.FontWeight.BOLD, color=ft.Colors.INDIGO_600),
                                    ft.Text(sname, size=8.5, weight=ft.FontWeight.W_500, no_wrap=True, overflow=ft.TextOverflow.ELLIPSIS),
                                    ft.Text(f"({sid})", size=7.5, color=colors["text_muted"], no_wrap=True),
                                ],
                                spacing=3,
                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                expand=True,
                            ),
                            action_btn,
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    height=23,
                    padding=ft.Padding.symmetric(horizontal=6, vertical=1),
                    border_radius=4,
                    bgcolor=ft.Colors.with_opacity(0.04, ft.Colors.INDIGO_600),
                )
            else:
                # Bed is vacant
                assign_btn = ft.Container()
                if is_admin:
                    assign_btn = ft.Container(
                        content=ft.Row(
                            controls=[
                                ft.Icon(ft.Icons.ADD_ROUNDED, size=9, color=ft.Colors.GREEN_700),
                                ft.Text("Assign", size=7.5, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_700),
                            ],
                            spacing=1,
                        ),
                        padding=ft.Padding.symmetric(horizontal=4, vertical=1),
                        border_radius=4,
                        bgcolor=ft.Colors.with_opacity(0.12, ft.Colors.GREEN_600),
                        ink=True,
                        tooltip=f"Assign student to Bed #{b_num}",
                        on_click=lambda e, rn=r_num, bn=b_num: self._open_allocate_dialog(default_room_number=rn, default_bed_number=bn),
                    )

                bed_entry = ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Row(
                                controls=[
                                    ft.Text(f"Bed {b_num}:", size=8.5, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_700),
                                    ft.Text("Vacant", size=8, color=colors["text_muted"], italic=True),
                                ],
                                spacing=3,
                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                            ),
                            assign_btn,
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    height=23,
                    padding=ft.Padding.symmetric(horizontal=6, vertical=1),
                    border_radius=4,
                    bgcolor=colors["surface_alt"],
                )

            bed_rows.append(bed_entry)

        # Room Card Structure
        card_content = ft.Column(
            controls=[
                # Top: Room Title, Block pill & Status badge
                ft.Row(
                    controls=[
                        ft.Row(
                            controls=[
                                ft.Text(f"Room {r_num}", size=12, weight=ft.FontWeight.BOLD),
                                ft.Container(
                                    content=ft.Text(block, size=7.5, weight=ft.FontWeight.BOLD, color=ft.Colors.INDIGO_500),
                                    padding=ft.Padding.symmetric(horizontal=4, vertical=1),
                                    border_radius=4,
                                    bgcolor=ft.Colors.with_opacity(0.10, ft.Colors.INDIGO_500),
                                ),
                            ],
                            spacing=4,
                            vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        ),
                        ft.Row(controls=header_actions, spacing=2, vertical_alignment=ft.CrossAxisAlignment.CENTER),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),

                # Occupancy Progress Bar
                ft.ProgressBar(value=ratio, color=status_color, bgcolor=colors["border"], height=3, border_radius=2),

                # Capacity summary counter
                ft.Row(
                    controls=[
                        ft.Text(f"Occupied: {occ}/{cap} Beds", size=8.5, weight=ft.FontWeight.BOLD),
                        ft.Text(f"{avail} Free", size=8.5, color=ft.Colors.GREEN_700 if avail > 0 else colors["text_muted"]),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),

                # Divider
                ft.Divider(height=1, color=colors["border"]),

                # Sleek Bed listing container
                ft.Column(
                    controls=bed_rows,
                    spacing=2,
                    scroll=ft.ScrollMode.AUTO,
                    expand=True,
                ),
            ],
            spacing=3,
            expand=True,
        )

        return ft.Container(
            content=card_content,
            col={"xs": 12, "sm": 6, "md": 4, "lg": 4},
            height=185,
            padding=8,
            border_radius=8,
            bgcolor=colors["surface"],
            border=ft.Border.all(1, colors["border"]),
        )

    def _set_floor_filter(self, floor_val: str):
        self.selected_floor = floor_val
        self.load_data()

    def _open_allocate_dialog(self, default_room_number=None, default_bed_number=None):
        colors = get_colors(self.app_page.theme_mode == ft.ThemeMode.DARK)

        try:
            students = get_all_students(actor=self.user)
            rooms = get_all_rooms(actor=self.user)
            allocations = get_allocations(actor=self.user)
        except Exception as e:
            self._show_toast(f"Error fetching allocation data: {e}", is_err=True)
            return

        # Lookup currently allocated students safely: sid -> (room_number, bed_number)
        allocated_map = {str(a[1]).strip(): (str(a[3]), str(a[5])) for a in allocations}

        unallocated_students = []
        allocated_students = []
        for s in students:
            sid = _safe_student_id(s)
            if not sid:
                continue
            if sid in allocated_map:
                allocated_students.append(s)
            else:
                unallocated_students.append(s)

        student_opts = []
        for s in unallocated_students:
            sid = _safe_student_id(s)
            sname = _safe_student_name(s)
            student_opts.append(
                ft.dropdown.Option(
                    key=sid,
                    text=f"🟢 {sname} ({sid}) — Available",
                )
            )

        # If all students currently have rooms, list allocated ones with their current room
        if not student_opts:
            for s in allocated_students:
                sid = _safe_student_id(s)
                sname = _safe_student_name(s)
                r_info = allocated_map.get(sid, ("?", "?"))
                student_opts.append(
                    ft.dropdown.Option(
                        key=sid,
                        text=f"🟡 {sname} ({sid}) — Occupying Room {r_info[0]} (Bed #{r_info[1]})",
                    )
                )

        if not student_opts:
            student_opts = [ft.dropdown.Option(key="", text="No students enrolled yet")]

        default_student_id = student_opts[0].key if (student_opts and student_opts[0].key) else None

        room_opts = [
            ft.dropdown.Option(
                key=str(r[1]),
                text=f"Room {r[1]} ({r[8] if len(r) > 8 else 'Block A'}, Flr {r[2]}) — {r[5]} bed(s) free"
            )
            for r in rooms if r[5] > 0
        ]

        if not room_opts:
            room_opts = [ft.dropdown.Option(key="", text="No rooms with vacant beds")]

        def _get_free_beds_for_room(room_num_str):
            target_room = next((r for r in rooms if str(r[1]) == str(room_num_str)), None)
            if not target_room:
                return []
            cap = target_room[3]
            occ_beds = {a[5] for a in allocations if str(a[3]) == str(room_num_str)}
            return [b for b in range(1, cap + 1) if b not in occ_beds]

        student_dropdown = ft.Dropdown(
            label="Select Student",
            options=student_opts,
            value=default_student_id,
            border_radius=8,
            expand=True,
        )
        student_id_input = ft.TextField(
            label="Or Enter Student ID (e.g. STU001)",
            value=default_student_id or "",
            border_radius=8,
            expand=True,
        )

        def on_student_select(e):
            if student_dropdown.value:
                student_id_input.value = student_dropdown.value
                self.app_page.update()

        student_dropdown.on_select = on_student_select
        try:
            student_dropdown.on_change = on_student_select
        except Exception:
            pass

        if default_room_number:
            # SPECIFIC ROOM MODE:
            free_beds = _get_free_beds_for_room(str(default_room_number))
            if free_beds:
                bed_opts = [
                    ft.dropdown.Option(key=str(b), text=f"Bed #{b} (Available)")
                    for b in free_beds
                ]
                initial_bed = str(default_bed_number) if default_bed_number and int(default_bed_number) in free_beds else str(free_beds[0])
            else:
                bed_opts = [ft.dropdown.Option(key="", text="No beds free in this room")]
                initial_bed = None

            bed_dropdown = ft.Dropdown(
                label="Select Bed Number",
                options=bed_opts,
                value=initial_bed,
                border_radius=8,
                expand=True,
            )

            info_box = ft.Container(
                content=ft.Row(
                    controls=[
                        ft.Icon(ft.Icons.CHECK_CIRCLE_OUTLINE_ROUNDED, size=15, color=ft.Colors.GREEN_600),
                        ft.Text(
                            f"Room {default_room_number} • {len(free_beds)} bed(s) available for allocation",
                            size=11,
                            color=colors["text_muted"],
                            expand=True,
                        ),
                    ],
                    spacing=6,
                ),
                padding=8,
                border_radius=8,
                bgcolor=colors["surface_alt"],
            )

            dlg = ft.AlertDialog(
                title=ft.Row(
                    controls=[
                        ft.Icon(ft.Icons.BED_ROUNDED, color=ft.Colors.INDIGO_600, size=20),
                        ft.Text(f"Assign Bed — Room {default_room_number}", weight=ft.FontWeight.BOLD, size=15),
                    ],
                    spacing=8,
                ),
                content=ft.Container(
                    content=ft.Column(
                        controls=[
                            student_dropdown,
                            student_id_input,
                            bed_dropdown,
                            info_box,
                        ],
                        spacing=10,
                        tight=True,
                    ),
                    width=400,
                ),
                actions=[
                    ft.TextButton(content="Cancel", on_click=lambda _: self._close_dialog(dlg)),
                    ft.FilledButton(
                        content="Assign Bed",
                        bgcolor=ft.Colors.INDIGO_600,
                        color=ft.Colors.WHITE,
                        style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=8)),
                        on_click=lambda _: self._submit_allocation(
                            dlg,
                            student_id_input.value or student_dropdown.value,
                            default_room_number,
                            bed_dropdown.value,
                        ),
                    ),
                ],
            )
        else:
            # GLOBAL ALLOCATION MODE:
            selected_room_val = room_opts[0].key if room_opts else None
            free_beds = _get_free_beds_for_room(selected_room_val) if selected_room_val else []
            bed_opts = [
                ft.dropdown.Option(key=str(b), text=f"Bed #{b} (Available)")
                for b in free_beds
            ]
            bed_dropdown = ft.Dropdown(
                label="Select Bed Number",
                options=bed_opts,
                value=str(free_beds[0]) if free_beds else None,
                border_radius=8,
                expand=True,
            )

            def on_room_change(e):
                beds = _get_free_beds_for_room(room_dropdown.value)
                bed_dropdown.options = [
                    ft.dropdown.Option(key=str(b), text=f"Bed #{b} (Available)")
                    for b in beds
                ]
                bed_dropdown.value = str(beds[0]) if beds else None
                self.app_page.update()

            room_dropdown = ft.Dropdown(
                label="Select Room (Floor & Block)",
                options=room_opts,
                value=selected_room_val,
                border_radius=8,
                expand=True,
            )
            room_dropdown.on_select = on_room_change
            try:
                room_dropdown.on_change = on_room_change
            except Exception:
                pass

            dlg = ft.AlertDialog(
                title=ft.Row(
                    controls=[
                        ft.Icon(ft.Icons.BED_ROUNDED, color=ft.Colors.INDIGO_600, size=20),
                        ft.Text("Assign Room & Bed", weight=ft.FontWeight.BOLD, size=15),
                    ],
                    spacing=8,
                ),
                content=ft.Container(
                    content=ft.Column(
                        controls=[
                            student_dropdown,
                            student_id_input,
                            room_dropdown,
                            bed_dropdown,
                        ],
                        spacing=10,
                        tight=True,
                    ),
                    width=400,
                ),
                actions=[
                    ft.TextButton(content="Cancel", on_click=lambda _: self._close_dialog(dlg)),
                    ft.FilledButton(
                        content="Assign Bed",
                        bgcolor=ft.Colors.INDIGO_600,
                        color=ft.Colors.WHITE,
                        style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=8)),
                        on_click=lambda _: self._submit_allocation(
                            dlg,
                            student_id_input.value or student_dropdown.value,
                            room_dropdown.value,
                            bed_dropdown.value,
                        ),
                    ),
                ],
            )

        self.app_page.overlay.append(dlg)
        dlg.open = True
        self.app_page.update()

    def _submit_allocation(self, dlg, sid, rnum, bed_num=None):
        sid_clean = (sid or "").strip()
        rnum_clean = (rnum or "").strip()

        if not sid_clean:
            self._show_toast("Please select or enter a valid Student ID.", is_err=True)
            return

        if not rnum_clean:
            self._show_toast("Please select a valid Room Number.", is_err=True)
            return

        bed_int = None
        if bed_num:
            try:
                bed_int = int(bed_num)
            except (ValueError, TypeError):
                bed_int = None

        try:
            success, msg = allocate_room(
                student_id=sid_clean,
                room_number=rnum_clean,
                actor=self.user,
                bed_number=bed_int,
            )
            if success:
                dlg.open = False
                self.load_data()
                self._show_toast(msg)
            else:
                self._show_toast(f"Allocation Failed: {msg}", is_err=True)
        except Exception as e:
            self._show_toast(f"Error: {e}", is_err=True)

    def _confirm_vacate(self, student_id, student_name):
        def do_vacate(_):
            dlg.open = False
            try:
                success, msg = deallocate_room(student_id=student_id, actor=self.user)
                if success:
                    self.load_data()
                    self._show_toast(f"Room vacated successfully for {student_name}.")
                else:
                    self._show_toast(f"Vacate Failed: {msg}", is_err=True)
            except Exception as e:
                self._show_toast(f"Error: {e}", is_err=True)

        dlg = ft.AlertDialog(
            title=ft.Row(
                controls=[
                    ft.Icon(ft.Icons.LOGOUT_ROUNDED, color=ft.Colors.AMBER_600, size=20),
                    ft.Text("Confirm Room Vacate", weight=ft.FontWeight.BOLD, size=15),
                ],
                spacing=8,
            ),
            content=ft.Text(f"Are you sure you want to vacate the room for {student_name} ({student_id})?", size=12),
            actions=[
                ft.OutlinedButton("Cancel", on_click=lambda _: self._close_dialog(dlg)),
                ft.FilledButton("Yes, Vacate", bgcolor=ft.Colors.AMBER_600, color=ft.Colors.WHITE, on_click=do_vacate),
            ],
        )
        self.app_page.overlay.append(dlg)
        dlg.open = True
        self.app_page.update()

    def _open_add_room_dialog(self, _):
        r_num_field = ft.TextField(label="Room Number (e.g. 107)", border_radius=8)
        cap_field = ft.TextField(label="Capacity (Beds)", value="3", border_radius=8)
        floor_field = ft.TextField(label="Floor Number (1, 2, 3...)", value="1", border_radius=8)

        block_dropdown = ft.Dropdown(
            label="Corridor / Block",
            options=[
                ft.dropdown.Option("Block A", "Block A (East Wing)"),
                ft.dropdown.Option("Block B", "Block B (West Wing)"),
                ft.dropdown.Option("Block C", "Block C (North Wing)"),
                ft.dropdown.Option("Block D", "Block D (South Wing)"),
                ft.dropdown.Option("Block E", "Block E (East Wing Upper)"),
                ft.dropdown.Option("Block F", "Block F (West Wing Upper)"),
            ],
            value="Block A",
            border_radius=8,
        )

        def on_floor_change(e):
            val = floor_field.value
            if val == "1":
                block_dropdown.value = "Block A"
            elif val == "2":
                block_dropdown.value = "Block C"
            elif val == "3":
                block_dropdown.value = "Block E"
            self.app_page.update()

        floor_field.on_change = on_floor_change

        dlg = ft.AlertDialog(
            title=ft.Row(
                controls=[
                    ft.Icon(ft.Icons.ADD_HOME_ROUNDED, color=ft.Colors.INDIGO_600, size=20),
                    ft.Text("Add Room to Floor & Corridor", weight=ft.FontWeight.BOLD, size=15),
                ],
                spacing=8,
            ),
            content=ft.Container(
                content=ft.Column(
                    controls=[r_num_field, floor_field, block_dropdown, cap_field],
                    spacing=10,
                    tight=True,
                ),
                width=360,
            ),
            actions=[
                ft.TextButton(content="Cancel", on_click=lambda _: self._close_dialog(dlg)),
                ft.FilledButton(
                    "Save Room",
                    bgcolor=ft.Colors.INDIGO_600,
                    color=ft.Colors.WHITE,
                    on_click=lambda _: self._save_room(
                        dlg,
                        r_num_field.value,
                        cap_field.value,
                        floor_field.value,
                        block_dropdown.value,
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

    def _confirm_delete_room(self, room_number: str, occupied: int):
        if occupied > 0:
            self._show_toast(f"Cannot delete Room {room_number}: It currently has {occupied} student(s) allocated. Please vacate all beds first.", is_err=True)
            return

        def do_delete(_):
            dlg.open = False
            self.app_page.update()
            try:
                success, msg = delete_room(room_number, actor=self.user)
                if success:
                    self.load_data()
                    self._show_toast(f"Room {room_number} deleted successfully!")
                else:
                    self._show_toast(f"Cannot delete: {msg}", is_err=True)
            except Exception as e:
                self._show_toast(f"Error: {e}", is_err=True)

        dlg = ft.AlertDialog(
            title=ft.Row(
                controls=[
                    ft.Icon(ft.Icons.DELETE_FOREVER_ROUNDED, color=ft.Colors.RED_500, size=20),
                    ft.Text(f"Delete Room {room_number}?", weight=ft.FontWeight.BOLD, size=15),
                ],
                spacing=8,
            ),
            content=ft.Text(
                f"Are you sure you want to delete Room {room_number}?\nThis will remove the room from the hostel directory.",
                size=12,
            ),
            actions=[
                ft.TextButton("Cancel", on_click=lambda _: self._close_dialog(dlg)),
                ft.FilledButton(
                    "Delete Room",
                    bgcolor=ft.Colors.RED_600,
                    color=ft.Colors.WHITE,
                    on_click=do_delete,
                ),
            ],
        )
        self.app_page.overlay.append(dlg)
        dlg.open = True
        self.app_page.update()

    def _save_room(self, dlg, r_num, cap, floor, block="Block A"):
        try:
            success, msg = add_room(
                room_number=r_num,
                capacity=int(cap),
                floor=int(floor),
                block=block,
                actor=self.user,
            )
            if success:
                dlg.open = False
                self.load_data()
                self._show_toast(f"Room {r_num} added to Floor {floor} ({block}) successfully!")
            else:
                self._show_toast(f"Failed: {msg}", is_err=True)
        except Exception as e:
            self._show_toast(f"Error: {e}", is_err=True)

    def _show_toast(self, message: str, is_err: bool = False):
        try:
            sb = ft.SnackBar(
                content=ft.Text(message, color=ft.Colors.WHITE, size=11),
                bgcolor=ft.Colors.RED_600 if is_err else ft.Colors.GREEN_600,
                behavior=ft.SnackBarBehavior.FLOATING,
                shape=ft.RoundedRectangleBorder(radius=10),
                duration=ft.Duration(seconds=4),
                show_close_icon=True,
            )
            self.app_page.show_dialog(sb)
        except Exception:
            pass
