"""Owner / Executive Director API router."""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field

from api.dependencies import require_roles
from services import owner_service

router = APIRouter(prefix="/api/owner", tags=["Owner / Executive Director"])


class AddExpenseRequest(BaseModel):
    category: str = Field(..., description="Expense head category (e.g. Mess, Utilities, Staff Salaries)")
    title: str = Field(..., description="Short title of the expenditure")
    amount: float = Field(..., gt=0, description="Expense amount")
    expense_date: str = Field(..., description="YYYY-MM-DD format")
    paid_to: Optional[str] = Field("", description="Recipient / Vendor name")
    payment_mode: Optional[str] = Field("Bank Transfer", description="Payment mode")
    notes: Optional[str] = Field("", description="Additional remarks")


class ToggleStaffStatusRequest(BaseModel):
    is_active: bool = Field(..., description="Active status true/false")


class AddMaintenanceTaskRequest(BaseModel):
    facility_name: str
    issue_description: str
    category: str
    priority: Optional[str] = "Medium"
    assigned_vendor: Optional[str] = ""
    estimated_cost: Optional[float] = 0.0
    target_date: Optional[str] = None


class UpdateMaintenanceStatusRequest(BaseModel):
    status: str = Field(..., description="New status (Pending, In Progress, Completed, Cancelled)")


class BroadcastNoticeRequest(BaseModel):
    title: str = Field(..., min_length=2)
    message: str = Field(..., min_length=2)


@router.get("/financial-metrics")
def get_financial_metrics(actor: dict = Depends(require_roles("owner"))):
    """Retrieve owner executive financial and occupancy KPIs."""
    metrics = owner_service.get_owner_financial_metrics(actor=actor)
    return {"status": "success", "data": metrics}


@router.get("/expenses")
def get_expenses(actor: dict = Depends(require_roles("owner"))):
    """Retrieve operational expenses ledger."""
    expenses = owner_service.get_hostel_expenses(actor=actor)
    return {"status": "success", "data": expenses}


@router.post("/expenses")
def add_expense(
    payload: AddExpenseRequest,
    actor: dict = Depends(require_roles("owner")),
):
    """Record an operational hostel expense."""
    success, message = owner_service.add_hostel_expense(
        category=payload.category,
        title=payload.title,
        amount=payload.amount,
        expense_date=payload.expense_date,
        paid_to=payload.paid_to or "",
        payment_mode=payload.payment_mode or "Bank Transfer",
        notes=payload.notes or "",
        actor=actor,
    )
    if not success:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=message)
    return {"status": "success", "message": message}


@router.delete("/expenses/{expense_id}")
def delete_expense(
    expense_id: int,
    actor: dict = Depends(require_roles("owner")),
):
    """Delete an operational expense record."""
    success, message = owner_service.delete_hostel_expense(expense_id, actor=actor)
    if not success:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=message)
    return {"status": "success", "message": message}


@router.get("/transactions")
def get_transactions(
    limit: int = Query(10, ge=1, le=100),
    actor: dict = Depends(require_roles("owner")),
):
    """Retrieve recent executive revenue and expense transactions."""
    transactions = owner_service.get_recent_executive_transactions(actor=actor, limit=limit)
    return {"status": "success", "data": transactions}


@router.get("/wardens")
def get_wardens(actor: dict = Depends(require_roles("owner"))):
    """Retrieve warden staff accounts."""
    wardens = owner_service.get_wardens_staff_list(actor=actor)
    return {"status": "success", "data": wardens}


@router.post("/wardens/{warden_id}/toggle-status")
def toggle_warden(
    warden_id: int,
    payload: ToggleStaffStatusRequest,
    actor: dict = Depends(require_roles("owner")),
):
    """Activate or deactivate warden account."""
    success, message = owner_service.toggle_warden_status(warden_id, payload.is_active, actor=actor)
    if not success:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=message)
    return {"status": "success", "message": message}


@router.get("/guards")
def get_guards(actor: dict = Depends(require_roles("owner"))):
    """Retrieve security guard staff accounts."""
    guards = owner_service.get_guards_staff_list(actor=actor)
    return {"status": "success", "data": guards}


@router.post("/guards/{guard_id}/toggle-status")
def toggle_guard(
    guard_id: int,
    payload: ToggleStaffStatusRequest,
    actor: dict = Depends(require_roles("owner")),
):
    """Activate or deactivate security guard account."""
    success, message = owner_service.toggle_guard_status(guard_id, payload.is_active, actor=actor)
    if not success:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=message)
    return {"status": "success", "message": message}


@router.get("/maintenance-tasks")
def get_maintenance_tasks(actor: dict = Depends(require_roles("owner"))):
    """Retrieve facility maintenance work orders."""
    tasks = owner_service.get_facility_maintenance_tasks(actor=actor)
    return {"status": "success", "data": tasks}


@router.post("/maintenance-tasks")
def add_maintenance_task(
    payload: AddMaintenanceTaskRequest,
    actor: dict = Depends(require_roles("owner")),
):
    """Create a new facility maintenance task."""
    success, message = owner_service.add_facility_maintenance_task(
        facility_name=payload.facility_name,
        issue_description=payload.issue_description,
        category=payload.category,
        priority=payload.priority or "Medium",
        assigned_vendor=payload.assigned_vendor or "",
        estimated_cost=payload.estimated_cost or 0.0,
        target_date=payload.target_date,
        actor=actor,
    )
    if not success:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=message)
    return {"status": "success", "message": message}


@router.patch("/maintenance-tasks/{task_id}/status")
def update_maintenance_status(
    task_id: int,
    payload: UpdateMaintenanceStatusRequest,
    actor: dict = Depends(require_roles("owner")),
):
    """Update status of a maintenance task."""
    success, message = owner_service.update_facility_maintenance_status(
        task_id=task_id,
        new_status=payload.status,
        actor=actor,
    )
    if not success:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=message)
    return {"status": "success", "message": message}


@router.get("/audit-logs")
def get_audit_logs(
    limit: int = Query(50, ge=1, le=200),
    actor: dict = Depends(require_roles("owner")),
):
    """Retrieve system administrative audit logs."""
    logs = owner_service.get_system_audit_logs(actor=actor, limit=limit)
    return {"status": "success", "data": logs}


@router.post("/broadcast-notice")
def broadcast_notice(
    payload: BroadcastNoticeRequest,
    actor: dict = Depends(require_roles("owner")),
):
    """Broadcast an executive announcement to all users."""
    success, message = owner_service.broadcast_owner_notice(
        title=payload.title,
        message=payload.message,
        actor=actor,
    )
    if not success:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=message)
    return {"status": "success", "message": message}
