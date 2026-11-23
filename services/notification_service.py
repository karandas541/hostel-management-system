"""Notification operations with explicit role and record ownership checks."""

import sqlite3

from database import get_connection
from utils.authorization import AuthorizationError, require_role, resolve_student


def _validated_user_id(user_id):
    try:
        user_id = int(user_id)
    except (TypeError, ValueError) as error:
        raise ValueError("A valid user ID is required.") from error
    if user_id <= 0:
        raise ValueError("A valid user ID is required.")
    return user_id


def _authorize_user_target(actor, user_id):
    verified = require_role(actor, "admin", "student", "owner", "accountant", "parent", "guard", "mess")
    user_id = _validated_user_id(user_id)
    if verified["role"] in ("student", "parent", "guard", "mess") and user_id != int(verified["id"]):
        raise AuthorizationError("Users may access only their own notifications.")
    return verified, user_id


def create_notification(user_id, title, message, actor=None):
    """Create a notification for an active account; admins and accountants."""
    require_role(actor, "admin", "accountant")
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

    return _save_notification(user_id, title, message)


def _save_notification(user_id, title, message, connection=None):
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


def get_user_notifications(user_id, actor=None):
    """Get notifications for the requested user, scoped for student accounts."""
    verified, user_id = _authorize_user_target(actor, user_id)
    connection = get_connection()
    try:
        if verified.get("role") == "owner":
            return connection.execute(
                """SELECT id, title, message, is_read, created_at
                   FROM notifications 
                   WHERE user_id = ? 
                      OR title LIKE 'Announcement:%'
                      OR title LIKE '%Owner Notice%'
                      OR title LIKE 'New Complaint:%'
                   GROUP BY title, message
                   ORDER BY created_at DESC, id DESC""",
                (user_id,),
            ).fetchall()
        return connection.execute(
            """SELECT id, title, message, is_read, created_at
               FROM notifications WHERE user_id = ? AND lower(title) != 'complaint received'
               ORDER BY created_at DESC, id DESC""",
            (user_id,),
        ).fetchall()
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
    """Mark a notification read; student, parent, guard, and mess updates are constrained to their own row."""
    verified = require_role(actor, "admin", "student", "owner", "accountant", "parent", "guard", "mess")
    try:
        notification_id = _validated_user_id(notification_id)
    except ValueError as error:
        return False, str(error)
    connection = get_connection()
    try:
        if verified["role"] in ("student", "parent", "guard", "mess"):
            cursor = connection.execute(
                "UPDATE notifications SET is_read = 1 WHERE id = ? AND user_id = ?",
                (notification_id, verified["id"]),
            )
        else:
            cursor = connection.execute(
                "UPDATE notifications SET is_read = 1 WHERE id = ?",
                (notification_id,),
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
