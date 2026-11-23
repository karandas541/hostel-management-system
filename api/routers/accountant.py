"""Accountant Dashboard API router."""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field

from api.dependencies import require_roles
from services import fee_service

router = APIRouter(prefix="/api/accountant", tags=["Accountant"])


class AssignFeeRequest(BaseModel):
    student_id: str
    amount: float = Field(..., gt=0, description="Fee amount")
    due_date: str = Field(..., description="YYYY-MM-DD due date")


class CollectPaymentRequest(BaseModel):
    fee_id: int
    amount: float = Field(..., gt=0, description="Payment amount")
    payment_mode: str = Field("Cash", description="Payment mode: Cash, UPI, Bank Transfer, Cheque, Card")
    receipt_number: Optional[str] = None


@router.get("/summary")
def get_fee_summary(actor: dict = Depends(require_roles("accountant", "admin", "owner"))):
    """Retrieve fee collections, dues, and payment metrics."""
    summary = fee_service.get_accountant_fee_summary(actor=actor)
    return {"status": "success", "data": summary}


@router.get("/defaulters")
def get_defaulters(actor: dict = Depends(require_roles("accountant", "admin", "owner"))):
    """Retrieve list of students with outstanding dues."""
    defaulters = fee_service.get_defaulters_list(actor=actor)
    return {"status": "success", "data": defaulters}


@router.get("/fees")
def get_all_fees(actor: dict = Depends(require_roles("accountant", "admin", "owner"))):
    """List all student fee records."""
    fees = fee_service.get_all_fees(actor=actor)
    return {"status": "success", "data": fees}


@router.post("/assign-fee")
def assign_fee(
    payload: AssignFeeRequest,
    actor: dict = Depends(require_roles("accountant", "admin", "owner")),
):
    """Assign a new fee invoice to a student."""
    success, message = fee_service.add_fee(
        student_id=payload.student_id,
        amount=payload.amount,
        due_date=payload.due_date,
        actor=actor,
    )
    if not success:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=message)
    return {"status": "success", "message": message}


@router.post("/collect-payment")
def collect_payment(
    payload: CollectPaymentRequest,
    actor: dict = Depends(require_roles("accountant", "admin", "owner")),
):
    """Process a fee payment and generate receipt."""
    success, message = fee_service.make_payment(
        fee_id=payload.fee_id,
        amount=payload.amount,
        payment_mode=payload.payment_mode,
        receipt_number=payload.receipt_number,
        actor=actor,
    )
    if not success:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=message)
    return {"status": "success", "message": message}


@router.get("/receipts")
def get_payment_receipts(actor: dict = Depends(require_roles("accountant", "admin", "owner"))):
    """List all payment collection receipts."""
    receipts = fee_service.get_all_payment_receipts(actor=actor)
    return {"status": "success", "data": receipts}


@router.post("/send-reminders")
def send_bulk_reminders(actor: dict = Depends(require_roles("accountant", "admin", "owner"))):
    """Send payment reminder notices to all fee defaulters."""
    count, message = fee_service.send_bulk_defaulter_reminders(actor=actor)
    return {"status": "success", "count": count, "message": message}
