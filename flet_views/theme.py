"""Modern SaaS visual styling & theme tokens for Flet application."""

import flet as ft

# ── Global Typography Tokens ────────────────────────────────────────────────
TEXT_XS = 11       # Badges, timestamps, small tags
TEXT_SM = 12       # Subtitles, table headers, secondary notes
TEXT_MD = 13.5     # Standard body text, table cells, form labels
TEXT_LG = 15       # Card sub-headers, primary buttons
TEXT_XL = 18       # Section headings, modal titles
TEXT_2XL = 22      # Main page titles, dashboard greetings
TEXT_KPI = 26      # Primary numerical metrics on KPI cards

FONT_FAMILY = "Segoe UI, -apple-system, BlinkMacSystemFont, 'Inter', Roboto, sans-serif"

# ── Color Palettes ──────────────────────────────────────────────────────────
LIGHT_COLORS = {
    "page": "#F8FAFC",          # Slate 50
    "surface": "#FFFFFF",       # Pure white
    "surface_alt": "#F1F5F9",   # Slate 100
    "border": "#E2E8F0",        # Slate 200
    "sidebar": "#0F172A",       # Slate 950 deep sidebar
    "sidebar_active": "#1E293B",# Slate 800
    "sidebar_text": "#F8FAFC",  # White
    "sidebar_sub": "#94A3B8",   # Slate 400
    "text": "#0F172A",          # Slate 950
    "text_muted": "#64748B",    # Slate 500
    "accent": "#6366F1",        # Indigo 500
    "accent_hover": "#4F46E5",  # Indigo 600
    "accent_soft": "#EEF2FF",   # Indigo 50
    "success": "#10B981",       # Emerald 500
    "success_soft": "#ECFDF5",  # Emerald 50
    "warning": "#F59E0B",       # Amber 500
    "warning_soft": "#FFFBEB",  # Amber 50
    "danger": "#EF4444",        # Red 500
    "danger_soft": "#FEF2F2",   # Red 50
    "info": "#3B82F6",          # Blue 500
    "info_soft": "#EFF6FF",     # Blue 50
}

DARK_COLORS = {
    "page": "#09090B",          # Zinc 950 true dark
    "surface": "#18181B",       # Zinc 900
    "surface_alt": "#27272A",   # Zinc 800
    "border": "#3F3F46",        # Zinc 700
    "sidebar": "#09090B",       # Zinc 950
    "sidebar_active": "#27272A",# Zinc 800
    "sidebar_text": "#FAFAFA",  # Zinc 50
    "sidebar_sub": "#A1A1AA",   # Zinc 400
    "text": "#FAFAFA",          # Zinc 50
    "text_muted": "#A1A1AA",    # Zinc 400
    "accent": "#818CF8",        # Indigo 400
    "accent_hover": "#6366F1",  # Indigo 500
    "accent_soft": "#1E1B4B",   # Indigo 950
    "success": "#34D399",       # Emerald 400
    "success_soft": "#064E3B",
    "warning": "#FBBF24",       # Amber 400
    "warning_soft": "#451A03",
    "danger": "#F87171",        # Red 400
    "danger_soft": "#450A0A",
    "info": "#60A5FA",          # Blue 400
    "info_soft": "#1E3A5F",
}


def get_colors(is_dark: bool = False) -> dict:
    return DARK_COLORS if is_dark else LIGHT_COLORS


def build_theme(is_dark: bool = False) -> ft.Theme:
    colors = get_colors(is_dark)
    return ft.Theme(
        color_scheme_seed=colors["accent"],
        font_family=FONT_FAMILY,
    )


def attach_date_picker(textfield: ft.TextField, page: ft.Page, first_date=None, last_date=None):
    from datetime import datetime

    def handle_change(e):
        selected = dp.value or getattr(e, "data", None)
        if selected:
            if isinstance(selected, str):
                try:
                    selected = datetime.fromisoformat(selected.replace("Z", "+00:00"))
                except Exception:
                    pass
            if hasattr(selected, "astimezone") and getattr(selected, "tzinfo", None) is not None:
                try:
                    selected = selected.astimezone()
                except Exception:
                    pass
            if hasattr(selected, "strftime"):
                textfield.value = selected.strftime("%Y-%m-%d")
            else:
                textfield.value = str(selected)[:10]
            dp.open = False
            page.update()

    def open_picker(_):
        initial = None
        if textfield.value:
            try:
                initial = datetime.strptime(textfield.value.strip(), "%Y-%m-%d")
            except Exception:
                initial = None
        dp.value = initial or datetime.now()
        dp.open = True
        page.update()

    dp = ft.DatePicker(
        first_date=first_date or datetime(1960, 1, 1),
        last_date=last_date or datetime(2040, 12, 31),
        on_change=handle_change,
    )
    page.overlay.append(dp)
    textfield.suffix = ft.IconButton(
        icon=ft.Icons.CALENDAR_MONTH_ROUNDED,
        icon_size=18,
        tooltip="Select date from calendar",
        on_click=open_picker,
    )


def build_empty_state(
    icon=ft.Icons.INBOX_ROUNDED,
    title: str = "No records found",
    message: str = "There are currently no items matching your criteria.",
    action_btn: ft.Control = None,
    colors: dict = None,
) -> ft.Control:
    """Standardized modern empty state presentation."""
    c = colors or LIGHT_COLORS
    controls = [
        ft.Container(
            content=ft.Icon(icon, size=40, color=c["text_muted"]),
            width=68,
            height=68,
            border_radius=34,
            bgcolor=c["surface_alt"],
            alignment=ft.Alignment.CENTER,
        ),
        ft.Text(title, size=TEXT_LG, weight=ft.FontWeight.BOLD, color=c["text"]),
        ft.Text(message, size=TEXT_SM, color=c["text_muted"], text_align=ft.TextAlign.CENTER),
    ]
    if action_btn:
        controls.append(ft.Container(height=6))
        controls.append(action_btn)

    return ft.Container(
        content=ft.Column(
            controls=controls,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=8,
        ),
        padding=ft.Padding.symmetric(vertical=32, horizontal=20),
        alignment=ft.Alignment.CENTER,
    )


def build_status_badge(text: str, status_type: str = "neutral", colors: dict = None) -> ft.Container:
    """Standardized pill badge with professional contrast and typography."""
    c = colors or LIGHT_COLORS
    type_map = {
        "success": (c["success"], c["success_soft"]),
        "danger": (c["danger"], c["danger_soft"]),
        "warning": (c["warning"], c["warning_soft"]),
        "info": (c["info"], c["info_soft"]),
        "accent": (c["accent"], c["accent_soft"]),
        "neutral": (c["text_muted"], c["surface_alt"]),
    }
    fg, bg = type_map.get(status_type.lower(), type_map["neutral"])
    return ft.Container(
        content=ft.Text(text, size=TEXT_XS, weight=ft.FontWeight.BOLD, color=fg),
        padding=ft.Padding.symmetric(horizontal=8, vertical=3),
        border_radius=6,
        bgcolor=bg,
        border=ft.Border.all(1, ft.Colors.with_opacity(0.25, fg)),
    )


def build_responsive_table(
    columns: list[dict],
    rows: list[list],
    colors: dict,
    empty_message: str = "No records found.",
    empty_icon=ft.Icons.SEARCH_OFF_ROUNDED,
    empty_action: ft.Control = None,
    min_width: int = 760,
) -> ft.Control:
    """Builds a full-width responsive table with elevated desktop typography and horizontal scroll protection."""
    header_cells = []
    for col in columns:
        title = col.get("title", "")
        weight = col.get("weight", 1)
        align = col.get("alignment", ft.Alignment.CENTER_LEFT)
        header_cells.append(
            ft.Container(
                content=ft.Text(title, size=TEXT_SM, weight=ft.FontWeight.BOLD, color=colors["text_muted"], no_wrap=True),
                expand=weight,
                alignment=align,
                padding=ft.Padding.symmetric(horizontal=6, vertical=2),
            )
        )

    header_row = ft.Container(
        content=ft.Row(controls=header_cells, spacing=0),
        bgcolor=colors["surface_alt"],
        border_radius=8,
        padding=ft.Padding.symmetric(horizontal=8, vertical=8),
        border=ft.Border.all(1, colors["border"]),
    )

    if not rows:
        return ft.Column(
            controls=[
                header_row,
                build_empty_state(
                    icon=empty_icon,
                    title="No Records Available",
                    message=empty_message,
                    action_btn=empty_action,
                    colors=colors,
                ),
            ],
            spacing=4,
            expand=True,
        )

    row_controls = []
    for idx, row in enumerate(rows):
        cells = []
        for c_idx, cell in enumerate(row):
            col = columns[c_idx] if c_idx < len(columns) else {"weight": 1, "alignment": ft.Alignment.CENTER_LEFT}
            weight = col.get("weight", 1)
            align = col.get("alignment", ft.Alignment.CENTER_LEFT)
            cells.append(
                ft.Container(
                    content=cell if isinstance(cell, ft.Control) else ft.Text(str(cell or "—"), size=TEXT_MD, no_wrap=True, overflow=ft.TextOverflow.ELLIPSIS),
                    expand=weight,
                    alignment=align,
                    padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                )
            )
        row_bg = colors["surface"] if idx % 2 == 0 else colors["surface_alt"]
        row_container = ft.Container(
            content=ft.Row(controls=cells, spacing=0, vertical_alignment=ft.CrossAxisAlignment.CENTER),
            padding=ft.Padding.symmetric(horizontal=8, vertical=7),
            border=ft.Border(bottom=ft.BorderSide(1, colors["border"])),
            bgcolor=row_bg,
        )
        row_controls.append(row_container)

    return ft.Column(
        controls=[
            header_row,
            ft.Column(controls=row_controls, spacing=0, scroll=ft.ScrollMode.AUTO, expand=True),
        ],
        spacing=0,
        expand=True,
    )
