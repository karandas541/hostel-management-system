"""Notification operations with explicit role and record ownership checks."""

import sqlite3

from database import get_connection
from utils.authorization import AuthorizationError, require_role, resolve_student


ALL_NOTIFICATION_ROLES = (
    "admin", "owner", "student", "parent", "accountant", "guard", "mess",
    "receptionist", "maintenance_supervisor", "housekeeping_manager", "hr_manager", "inventory_manager"
)


def _validated_user_id(user_id):
    try:
        user_id = int(user_id)
    except (TypeError, ValueError) as error:
        raise ValueError("A valid user ID is required.") from error
    if user_id <= 0:
        raise ValueError("A valid user ID is required.")
    return user_id


def _authorize_user_target(actor, user_id):
    verified = require_role(actor, *ALL_NOTIFICATION_ROLES)
    user_id = _validated_user_id(user_id)
    if verified["role"] not in ("admin", "owner") and user_id != int(verified["id"]):
        raise AuthorizationError("Users may access only their own notifications.")
    return verified, user_id


def create_notification(user_id, title, message, category="General", priority="Normal", actor=None):
    """Create a notification for an active account with category and priority."""
    require_role(actor, "admin", "owner", "accountant", "hr_manager", "receptionist", "maintenance_supervisor", "housekeeping_manager", "inventory_manager", "guard", "mess")
    try:
        user_id = _validated_user_id(user_id)
    except ValueError as error:
        return False, str(error)
    title = str(title or "").strip()
    message = str(message or "").strip()
    if not title:
        return False, "Notification title is required."
    if len(title) > 150:
        return False, "Notification title must be 150 characters or fewer."
    if not message:
        return False, "Notification message is required."
    if len(message) > 2000:
        return False, "Notification message must be 2000 characters or fewer."

    return _save_notification(user_id, title, message, category=category, priority=priority)


def _save_notification(user_id, title, message, category="General", priority="Normal", connection=None):
    owns_connection = connection is None
    connection = connection or get_connection()
    try:
        active_user = connection.execute(
            """SELECT users.id, COALESCE(user_settings.notifications_enabled, 1)
               FROM users LEFT JOIN user_settings ON user_settings.user_id = users.id
               WHERE users.id = ? AND users.is_active = 1""",
            (user_id,),
        ).fetchone()
        if active_user is None:
            return False, "The selected account is unavailable."
        if not active_user[1]:
            return False, "Notifications are disabled for this account."

        notif_cols = {col[1] for col in connection.execute("PRAGMA table_info(notifications)").fetchall()}
        if "category" in notif_cols and "priority" in notif_cols:
            connection.execute(
                "INSERT INTO notifications (user_id, title, message, category, priority) VALUES (?, ?, ?, ?, ?)",
                (user_id, title, message, category, priority),
            )
        else:
            connection.execute(
                "INSERT INTO notifications (user_id, title, message) VALUES (?, ?, ?)",
                (user_id, title, message),
            )
        if owns_connection:
            connection.commit()
        return True, "Notification created successfully."
    except sqlite3.Error:
        if owns_connection:
            connection.rollback()
        return False, "A database error prevented the notification from being created."
    finally:
        if owns_connection:
            connection.close()


def notify_student_record(student_db_id, title, message, actor=None, parent_title=None, parent_message=None):
    """Send an automatic notification to the student account and all linked parent accounts."""
    verified = require_role(actor, "admin", "student", "accountant", "owner", "parent", "guard", "mess")
    if verified["role"] == "student":
        own_student_id, _ = resolve_student(verified)
        if int(student_db_id) != int(own_student_id):
            raise AuthorizationError("Students may create notifications only for their own account.")
    connection = get_connection()
    try:
        stu_row = connection.execute(
            "SELECT id, student_id, name, email FROM students WHERE id = ?",
            (student_db_id,),
        ).fetchone()
        if not stu_row:
            return False, "Student not found"

        sid_str = (stu_row[1] or "").strip()
        sname = stu_row[2] or "Student"
        semail = (stu_row[3] or "").strip().lower()

        query = """
            SELECT id, role, student_id FROM users
            WHERE is_active = 1 AND (
                (role = 'student' AND (
                    student_id = ?
                    OR lower(trim(username)) = lower(trim(?))
                    OR (email IS NOT NULL AND lower(trim(email)) = ?)
                ))
                OR (role = 'parent' AND (
                    student_id = ?
                    OR lower(trim(student_id)) = lower(trim(?))
                ))
            )
        """
        users = connection.execute(query, (sid_str, sid_str, semail, sid_str, sid_str)).fetchall()
    finally:
        connection.close()

    outcomes = []
    p_title = parent_title or f"Child Safety Alert: {title}"
    p_msg = parent_message or f"Update for {sname} ({sid_str}): {message}"

    for (u_id, u_role, _) in users:
        if u_role == "parent":
            outcomes.append(_save_notification(u_id, p_title, p_msg))
        else:
            outcomes.append(_save_notification(u_id, title, message))

    return bool(users) and all(success for success, _ in outcomes)


def create_announcement(title, message, actor=None):
    """Create an announcement record and notify all opted-in active accounts."""
    verified = require_role(actor, "admin")
    title = str(title or "").strip()
    message = str(message or "").strip()
    if not title:
        return False, "Announcement title is required."
    if len(title) > 150:
        return False, "Announcement title must be 150 characters or fewer."
    if not message:
        return False, "Announcement message is required."
    if len(message) > 2000:
        return False, "Announcement message must be 2000 characters or fewer."
    connection = get_connection()
    try:
        connection.execute("BEGIN IMMEDIATE")
        announcement = connection.execute(
            "INSERT INTO announcements (title, message, created_by) VALUES (?, ?, ?)",
            (title, message, verified["id"]),
        )
        user_ids = connection.execute(
            """SELECT users.id FROM users
               LEFT JOIN user_settings ON user_settings.user_id = users.id
               WHERE users.is_active = 1
                 AND users.id != ?
                 AND COALESCE(user_settings.notifications_enabled, 1) = 1""",
            (verified["id"],),
        ).fetchall()
        for (user_id,) in user_ids:
            connection.execute(
                "INSERT INTO notifications (user_id, title, message, is_read) VALUES (?, ?, ?, 0)",
                (user_id, f"Announcement: {title}", message),
            )
        # Also record for the admin sender as already seen (is_read = 1) so it shows in their history without triggering unread badge
        connection.execute(
            "INSERT INTO notifications (user_id, title, message, is_read) VALUES (?, ?, ?, 1)",
            (verified["id"], f"Announcement: {title}", message),
        )
        connection.commit()
        return True, f"Announcement saved and sent to {len(user_ids)} opted-in account(s)."
    except sqlite3.Error:
        connection.rollback()
        return False, "A database error prevented the announcement from being sent."
    finally:
        connection.close()


def broadcast_role_notification(target_role, title, message, category="General", priority="Normal", actor=None):
    """Send targeted notification to all active accounts with a specific role or all roles."""
    verified = require_role(actor, *ALL_NOTIFICATION_ROLES)
    if verified["role"] not in ("admin", "owner", "accountant", "hr_manager", "receptionist", "maintenance_supervisor", "housekeeping_manager", "inventory_manager"):
        raise AuthorizationError("You do not have permission to broadcast notifications.")

    title = str(title or "").strip()
    message = str(message or "").strip()
    if not title:
        return False, "Notification title is required."
    if len(title) > 150:
        return False, "Notification title must be 150 characters or fewer."
    if not message:
        return False, "Notification message is required."
    if len(message) > 2000:
        return False, "Notification message must be 2000 characters or fewer."

    connection = get_connection()
    try:
        connection.execute("BEGIN IMMEDIATE")
        if not target_role or target_role.lower() == "all":
            users = connection.execute(
                """SELECT users.id FROM users
                   LEFT JOIN user_settings ON user_settings.user_id = users.id
                   WHERE users.is_active = 1
                     AND users.id != ?
                     AND COALESCE(user_settings.notifications_enabled, 1) = 1""",
                (verified["id"],),
            ).fetchall()
        else:
            if isinstance(target_role, (list, tuple)):
                placeholders = ",".join("?" for _ in target_role)
                query = f"""SELECT users.id FROM users
                           LEFT JOIN user_settings ON user_settings.user_id = users.id
                           WHERE users.is_active = 1
                             AND users.role IN ({placeholders})
                             AND COALESCE(user_settings.notifications_enabled, 1) = 1"""
                params = list(target_role)
            else:
                query = """SELECT users.id FROM users
                           LEFT JOIN user_settings ON user_settings.user_id = users.id
                           WHERE users.is_active = 1
                             AND users.role = ?
                             AND COALESCE(user_settings.notifications_enabled, 1) = 1"""
                params = [target_role]
            users = connection.execute(query, params).fetchall()

        notif_cols = {col[1] for col in connection.execute("PRAGMA table_info(notifications)").fetchall()}
        count = 0
        for (u_id,) in users:
            if "category" in notif_cols and "priority" in notif_cols:
                connection.execute(
                    "INSERT INTO notifications (user_id, title, message, is_read, category, priority) VALUES (?, ?, ?, 0, ?, ?)",
                    (u_id, title, message, category, priority),
                )
            else:
                connection.execute(
                    "INSERT INTO notifications (user_id, title, message, is_read) VALUES (?, ?, ?, 0)",
                    (u_id, title, message),
                )
            count += 1

        connection.commit()
        return True, f"Notification successfully delivered to {count} recipient(s)."
    except sqlite3.Error:
        connection.rollback()
        return False, "A database error prevented the broadcast notification from being sent."
    finally:
        connection.close()


def get_user_notifications(user_id, actor=None, category=None, priority=None, unread_only=False):
    """Get notifications for the requested user with optional category, priority, and unread filters."""
    verified, user_id = _authorize_user_target(actor, user_id)
    connection = get_connection()
    try:
        notif_cols = {col[1] for col in connection.execute("PRAGMA table_info(notifications)").fetchall()}
        cat_expr = "COALESCE(category, 'General')" if "category" in notif_cols else "'General'"
        prio_expr = "COALESCE(priority, 'Normal')" if "priority" in notif_cols else "'Normal'"

        conditions = []
        params = []

        if verified.get("role") == "owner":
            conditions.append("(user_id = ? OR title LIKE 'Announcement:%' OR title LIKE '%Owner Notice%' OR title LIKE 'New Complaint:%')")
            params.append(user_id)
        else:
            conditions.append("user_id = ?")
            params.append(user_id)
            conditions.append("lower(title) != 'complaint received'")

        if unread_only:
            conditions.append("is_read = 0")

        if category and str(category).lower() != "all":
            if "category" in notif_cols:
                conditions.append("lower(COALESCE(category, 'General')) = lower(?)")
                params.append(category)

        if priority and str(priority).lower() != "all":
            if "priority" in notif_cols:
                conditions.append("lower(COALESCE(priority, 'Normal')) = lower(?)")
                params.append(priority)

        where_clause = " AND ".join(conditions)

        if verified.get("role") == "owner":
            sql = f"""SELECT id, title, message, is_read, created_at, {cat_expr} as category, {prio_expr} as priority
                      FROM notifications 
                      WHERE {where_clause}
                      GROUP BY title, message
                      ORDER BY created_at DESC, id DESC"""
        else:
            sql = f"""SELECT id, title, message, is_read, created_at, {cat_expr} as category, {prio_expr} as priority
                      FROM notifications
                      WHERE {where_clause}
                      ORDER BY created_at DESC, id DESC"""

        return connection.execute(sql, params).fetchall()
    finally:
        connection.close()


def get_unread_count(user_id, actor=None):
    """Return unread notification count for the requested user."""
    verified, user_id = _authorize_user_target(actor, user_id)
    connection = get_connection()
    try:
        if verified.get("role") == "owner":
            row = connection.execute(
                """SELECT COUNT(DISTINCT id) FROM (
                       SELECT id FROM notifications 
                       WHERE (user_id = ? OR title LIKE 'Announcement:%' OR title LIKE '%Owner Notice%')
                         AND is_read = 0
                   )""",
                (user_id,),
            ).fetchone()
            return row[0] if row else 0
        row = connection.execute(
            """SELECT COUNT(*) FROM notifications
               LEFT JOIN user_settings ON user_settings.user_id = notifications.user_id
               WHERE notifications.user_id = ? AND notifications.is_read = 0 AND lower(notifications.title) != 'complaint received'
                 AND COALESCE(user_settings.notifications_enabled, 1) = 1""",
            (user_id,),
        ).fetchone()
        return row[0] if row else 0
    finally:
        connection.close()


def mark_notification_as_read(notification_id, actor=None):
    """Mark a notification read; non-admin/owner roles update their own row."""
    verified = require_role(actor, *ALL_NOTIFICATION_ROLES)
    try:
        notification_id = _validated_user_id(notification_id)
    except ValueError as error:
        return False, str(error)
    connection = get_connection()
    try:
        if verified["role"] in ("admin", "owner"):
            cursor = connection.execute(
                "UPDATE notifications SET is_read = 1 WHERE id = ?",
                (notification_id,),
            )
        else:
            cursor = connection.execute(
                "UPDATE notifications SET is_read = 1 WHERE id = ? AND user_id = ?",
                (notification_id, verified["id"]),
            )
        if cursor.rowcount == 0:
            connection.rollback()
            return False, "Notification was not found or cannot be accessed."
        connection.commit()
        return True, "Notification marked as read."
    except sqlite3.Error:
        connection.rollback()
        return False, "A database error prevented the notification from being updated."
    finally:
        connection.close()


def mark_all_as_read(user_id, actor=None):
    """Mark all unread notifications for one authorized account as read."""
    verified, user_id = _authorize_user_target(actor, user_id)
    connection = get_connection()
    try:
        if verified.get("role") == "owner":
            connection.execute(
                """UPDATE notifications SET is_read = 1 
                   WHERE user_id = ? OR title LIKE 'Announcement:%' OR title LIKE '%Owner Notice%'""",
                (user_id,),
            )
        else:
            connection.execute(
                "UPDATE notifications SET is_read = 1 WHERE user_id = ? AND is_read = 0",
                (user_id,),
            )
        connection.commit()
        return True, "All notifications marked as read."
    except sqlite3.Error:
        connection.rollback()
        return False, "A database error prevented notifications from being updated."
    finally:
        connection.close()


def delete_notification(notification_id, actor=None):
    """Delete one notification; deletion is restricted to administrators."""
    require_role(actor, "admin")
    try:
        notification_id = _validated_user_id(notification_id)
    except ValueError as error:
        return False, str(error)
    connection = get_connection()
    try:
        cursor = connection.execute("DELETE FROM notifications WHERE id = ?", (notification_id,))
        if cursor.rowcount == 0:
            return False, "Notification not found."
        connection.commit()
        return True, "Notification deleted successfully."
    except sqlite3.Error:
        connection.rollback()
        return False, "A database error prevented the notification from being deleted."
    finally:
        connection.close()


def get_all_users(actor=None):
    """Return active user accounts for the admin/accountant notification recipient list."""
    require_role(actor, "admin", "accountant")
    connection = get_connection()
    try:
        return connection.execute(
            "SELECT id, username, role FROM users WHERE is_active = 1 ORDER BY username COLLATE NOCASE"
        ).fetchall()
    finally:
        connection.close()
