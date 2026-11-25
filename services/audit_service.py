"""Centralized Enterprise Audit Trail Service.
Records create, update, delete, and security events across all modules.
Guarantees immutability: ordinary users cannot modify or purge audit records.
"""

from datetime import datetime
from database import get_connection
from utils.authorization import require_role, AuthorizationError


def log_audit_event(
    actor: dict,
    action: str,
    module: str = "General",
    record_id: int = None,
    details: str = "",
    ip_address: str = "127.0.0.1",
) -> tuple[bool, str]:
    """Record an authoritative audit entry in the database.
    Actor must be authenticated; if actor is None, fallback to system.
    """
    conn = get_connection()
    try:
        cur = conn.cursor()
        user_id = actor.get("id") if isinstance(actor, dict) else None
        role = actor.get("role") if isinstance(actor, dict) else "system"
        username = actor.get("username") if isinstance(actor, dict) else "system"

        formatted_details = f"[{role.upper()}:{username}] {details}".strip() if details else f"[{role.upper()}:{username}]"

        cur.execute(
            """INSERT INTO audit_log (user_id, action, module, record_id, details, ip_address, timestamp)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (
                user_id,
                action.strip()[:200],
                module.strip()[:100],
                record_id,
                formatted_details[:500],
                ip_address[:45],
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            ),
        )
        conn.commit()
        return True, "Audit entry recorded."
    except Exception as e:
        conn.rollback()
        return False, str(e)
    finally:
        conn.close()


def get_audit_logs(
    actor: dict,
    module_filter: str = "All",
    search_query: str = "",
    limit: int = 100,
) -> list[dict]:
    """Retrieve audit logs with role-based restriction.
    Only authorized administrators (admin, owner) may view the central audit log.
    """
    require_role(actor, "admin", "owner")

    conn = get_connection()
    conn.row_factory = lambda c, r: dict(zip([col[0] for col in c.description], r))
    try:
        cur = conn.cursor()
        query = """
            SELECT a.id, a.user_id, a.action, a.module, a.record_id, a.timestamp,
                   a.details, a.ip_address,
                   COALESCE(u.username, 'System') as username,
                   COALESCE(u.role, 'system') as user_role,
                   COALESCE(u.full_name, 'System Operation') as full_name
            FROM audit_log a
            LEFT JOIN users u ON a.user_id = u.id
            WHERE 1=1
        """
        params = []
        if module_filter and module_filter != "All":
            query += " AND lower(a.module) = lower(?)"
            params.append(module_filter)

        if search_query:
            query += " AND (a.action LIKE ? OR a.details LIKE ? OR u.username LIKE ? OR a.module LIKE ?)"
            s = f"%{search_query.strip()}%"
            params.extend([s, s, s, s])

        query += " ORDER BY a.id DESC LIMIT ?"
        params.append(min(max(10, limit), 500))

        rows = cur.execute(query, params).fetchall()
        return rows
    finally:
        conn.close()


def get_audit_summary_stats(actor: dict) -> dict:
    """Retrieve high-level audit summary metrics for executive oversight."""
    require_role(actor, "admin", "owner")
    conn = get_connection()
    try:
        cur = conn.cursor()
        total_events = cur.execute("SELECT count(*) FROM audit_log").fetchone()[0]
        today_str = datetime.now().strftime("%Y-%m-%d")
        today_events = cur.execute("SELECT count(*) FROM audit_log WHERE timestamp LIKE ?", (f"{today_str}%",)).fetchone()[0]

        fin_events = cur.execute(
            "SELECT count(*) FROM audit_log WHERE lower(module) IN ('expenses', 'fees', 'payments', 'financial management')"
        ).fetchone()[0]

        sec_events = cur.execute(
            "SELECT count(*) FROM audit_log WHERE lower(module) IN ('security', 'gate control', 'users', 'auth', 'roles')"
        ).fetchone()[0]

        module_rows = cur.execute(
            "SELECT COALESCE(module, 'General'), count(*) FROM audit_log GROUP BY module"
        ).fetchall()
        module_breakdown = {r[0]: r[1] for r in module_rows}

        return {
            "total_events": total_events,
            "today_events": today_events,
            "recent_24h": today_events,
            "financial_events": fin_events,
            "security_events": sec_events,
            "module_breakdown": module_breakdown,
        }
    finally:
        conn.close()
