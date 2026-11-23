# ============================================================
# ROLE BASED ACCESS CONTROL
# ============================================================


# ------------------------------------------------------------
# Admin Menu
# ------------------------------------------------------------

ADMIN_MENU = [
    "Dashboard",
    "Financial Management",
    "Maintenance",
    "Students",
    "Rooms",
    "Fees",
    "Complaints",
    "Attendance",
    "Feedback",
    "Mess Menu",
    "Notifications",
    "Quality Dashboard",
    "Reports",
    "Settings"
]


# ------------------------------------------------------------
# Owner Menu (Main Admin / Executive Command)
# ------------------------------------------------------------

OWNER_MENU = [
    "Dashboard",
    "Staff Management",
    "Financial Management",
    "Maintenance",
    "Activity Logs",
    "Students",
    "Rooms",
    "Fees",
    "Complaints",
    "Mess Menu",
    "Notifications",
    "Reports",
    "Settings",
]


# ------------------------------------------------------------
# Student Menu
# ------------------------------------------------------------

STUDENT_MENU = [
    "Dashboard",
    "Rooms",
    "Fees",
    "Complaints",
    "Attendance",
    "Feedback",
    "Mess Menu",
    "Notifications",
    "Settings"
]


# ------------------------------------------------------------
# Accountant Menu (Fee Collection & Financial Management)
# ------------------------------------------------------------

ACCOUNTANT_MENU = [
    "Dashboard",
    "Fees",
    "Students",
    "Reports",
    "Notifications",
    "Settings",
]


# ------------------------------------------------------------
# Parent Menu (Child Safety, Attendance, Movement & Fees)
# ------------------------------------------------------------

PARENT_MENU = [
    "Dashboard",
    "Attendance",
    "Fees",
    "Mess Menu",
    "Notifications",
    "Settings",
]


# ------------------------------------------------------------
# Guard Menu (Gatepass, Outpass Watchlist, Visitors, Security)
# ------------------------------------------------------------

GUARD_MENU = [
    "Dashboard",
    "Gatepass & Logs",
    "Active Outpass",
    "Visitor Log",
    "Notifications",
    "Settings",
]


# ------------------------------------------------------------
# Mess Manager Menu (Dining Desk, Weekly Menu, Grocery & Feedback)
# ------------------------------------------------------------

MESS_MENU = [
    "Dashboard",
    "Mess Menu",
    "Grocery & Pantry Stock",
    "Meal Headcount & Diets",
    "Dining Reviews & Quality",
    "Kitchen Staff Shifts",
    "Notifications",
    "Settings",
]


# ------------------------------------------------------------
# Get Menu According to Role
# ------------------------------------------------------------

def get_menu_for_role(role):
    """
    Return sidebar menu according to user's role.
    """

    if not role:
        return []

    role = role.lower().strip()

    if role == "owner":
        return OWNER_MENU.copy()

    elif role == "admin":
        return ADMIN_MENU.copy()

    elif role == "student":
        return STUDENT_MENU.copy()

    elif role == "accountant":
        return ACCOUNTANT_MENU.copy()

    elif role == "parent":
        return PARENT_MENU.copy()

    elif role == "guard":
        return GUARD_MENU.copy()

    elif role == "mess":
        return MESS_MENU.copy()

    return []


# ------------------------------------------------------------
# Check Owner Access (Main Admin)
# ------------------------------------------------------------

def is_owner(role):
    """
    Check whether user is the hostel owner (Main Admin).
    """

    if not role:
        return False

    return role.lower().strip() == "owner"


# ------------------------------------------------------------
# Check Admin Access (Includes Owner / Main Admin)
# ------------------------------------------------------------

def is_admin(role):
    """
    Check whether user has administrative privileges (admin or owner).
    """

    if not role:
        return False

    return role.lower().strip() in ("admin", "owner")


# ------------------------------------------------------------
# Check Student Access
# ------------------------------------------------------------

def is_student(role):
    """
    Check whether user is a student.
    """

    if not role:
        return False

    return role.lower().strip() == "student"


# ------------------------------------------------------------
# Check Accountant Access
# ------------------------------------------------------------

def is_accountant(role):
    """
    Check whether user is an accountant.
    """

    if not role:
        return False

    return role.lower().strip() == "accountant"


# ------------------------------------------------------------
# Check Parent Access
# ------------------------------------------------------------

def is_parent(role):
    """
    Check whether user is a parent.
    """

    if not role:
        return False

    return role.lower().strip() == "parent"


# ------------------------------------------------------------
# Check Guard Access
# ------------------------------------------------------------

def is_guard(role):
    """
    Check whether user is a security guard.
    """

    if not role:
        return False

    return role.lower().strip() == "guard"


# ------------------------------------------------------------
# Check Specific Menu Access
# ------------------------------------------------------------

def has_menu_access(role, menu_name):
    """
    Check whether a role has access to a specific menu.
    """

    allowed_menu = get_menu_for_role(role)

    return menu_name in allowed_menu


# ------------------------------------------------------------
# Direct Test
# ------------------------------------------------------------

if __name__ == "__main__":

    print("ADMIN MENU")
    print(get_menu_for_role("admin"))

    print("\nSTUDENT MENU")
    print(get_menu_for_role("student"))

    print("\nUNKNOWN ROLE")
    print(get_menu_for_role("unknown"))

    print("\nACCESS TESTS")

    print(
        "Admin -> Reports:",
        has_menu_access("admin", "Reports")
    )

    print(
        "Student -> Reports:",
        has_menu_access("student", "Reports")
    )

    print(
        "Student -> Feedback:",
        has_menu_access("student", "Feedback")
    )

    print(
        "Admin is admin:",
        is_admin("admin")
    )

    print(
        "Student is admin:",
        is_admin("student")
    )
