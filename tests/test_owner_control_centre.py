import pytest
from services.auth_service import login_user
from services.owner_service import (
    get_owner_financial_metrics,
    get_owner_pending_approvals,
    get_owner_department_scorecards,
    get_owner_critical_alerts,
    get_all_system_users,
    create_staff_account,
    toggle_user_active_status,
    admin_reset_user_password,
    execute_global_erp_search,
    get_active_emergency_alerts,
)
from services.erp_integration_service import trigger_emergency_broadcast


@pytest.fixture(scope="module")
def owner_actor():
    success, user = login_user("owner", "owner123")
    assert success is True, "Owner login failed"
    assert user["role"] == "owner"
    assert "session_token" in user
    return user


def test_owner_financial_metrics(owner_actor):
    metrics = get_owner_financial_metrics(actor=owner_actor)
    assert isinstance(metrics, dict)
    assert "total_revenue" in metrics
    assert "total_expenses" in metrics
    assert "net_profit" in metrics
    assert "occupancy_rate" in metrics


def test_owner_pending_approvals(owner_actor):
    approvals = get_owner_pending_approvals(actor=owner_actor)
    assert isinstance(approvals, list)


def test_owner_department_scorecards(owner_actor):
    scorecards = get_owner_department_scorecards(actor=owner_actor)
    assert isinstance(scorecards, dict)
    for dept in ["reception", "security", "maintenance", "housekeeping", "mess", "hr", "inventory"]:
        assert dept in scorecards, f"Missing scorecard domain: {dept}"


def test_owner_critical_alerts(owner_actor):
    alerts = get_owner_critical_alerts(actor=owner_actor)
    assert isinstance(alerts, list)


def test_owner_user_management(owner_actor):
    users = get_all_system_users(actor=owner_actor)
    assert isinstance(users, list)
    assert len(users) >= 12

    # Test filtering by role
    admins = get_all_system_users(role_filter="admin", actor=owner_actor)
    assert all(u["role"] == "admin" for u in admins)

    # Test creating staff account with unique username
    import time
    uname = f"test_staff_{int(time.time())}"
    ok, msg = create_staff_account(
        username=uname,
        full_name="Automated Test Staff",
        role="guard",
        phone="9876543299",
        email="test_staff@hostel.local",
        password="StaffPassword123!",
        actor=owner_actor,
    )
    assert ok is True, f"Failed to create staff account: {msg}"

    # Search for newly created staff
    created_list = get_all_system_users(search_term=uname, actor=owner_actor)
    assert len(created_list) >= 1
    created_id = created_list[0]["id"]

    # Toggle active status
    ok_toggle, _ = toggle_user_active_status(user_id=created_id, actor=owner_actor)
    assert ok_toggle is True

    # Reset password
    ok_reset, _ = admin_reset_user_password(user_id=created_id, new_password="NewStaffPass123!", actor=owner_actor)
    assert ok_reset is True


def test_owner_global_erp_search(owner_actor):
    res = execute_global_erp_search(search_query="admin", actor=owner_actor)
    assert isinstance(res, dict)
    assert "total_matches" in res
    assert res["total_matches"] > 0
    assert "students" in res
    assert "staff" in res
    assert "rooms" in res


def test_owner_emergency_broadcast_and_alerts(owner_actor):
    ok, msg = trigger_emergency_broadcast(
        incident_type="Test Drill",
        location="Block A Courtyard",
        description="Routine test evacuation drill.",
        severity="High",
        actor=owner_actor,
    )
    assert ok is True

    alerts = get_active_emergency_alerts(limit=5, actor=owner_actor)
    assert isinstance(alerts, list)
    assert len(alerts) > 0
    assert any("Test Drill" in a.get("incident_type", "") for a in alerts)
