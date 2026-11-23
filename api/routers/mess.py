"""Mess Manager API router."""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field

from api.dependencies import require_roles
from services import mess_service

router = APIRouter(prefix="/api/mess", tags=["Mess Manager"])


class UpdateDayMenuRequest(BaseModel):
    breakfast: str
    lunch: str
    snacks: str
    dinner: str


class BroadcastMenuRequest(BaseModel):
    day_of_week: str


class AddInventoryItemRequest(BaseModel):
    item_name: str = Field(..., min_length=2)
    category: str = Field(..., min_length=2)
    current_stock: float = Field(..., ge=0)
    unit: str = Field(..., min_length=1)
    min_threshold: float = Field(..., ge=0)
    cost_per_unit: Optional[float] = 0.0
    supplier_name: Optional[str] = "Local Mandi"
    remarks: Optional[str] = ""


class UpdateInventoryStockRequest(BaseModel):
    new_stock: float = Field(..., ge=0)


class AddSpecialDietRequest(BaseModel):
    student_id: str
    student_name: str
    room_number: str
    diet_type: str
    reason: str
    start_date: str
    end_date: str


@router.get("/stats")
def get_mess_stats(actor: dict = Depends(require_roles("mess", "admin", "owner"))):
    """Retrieve mess KPIs, daily meal headcount projection, low stock count."""
    stats = mess_service.get_mess_dashboard_stats(actor=actor)
    return {"status": "success", "data": stats}


@router.get("/menu")
def get_weekly_menu(actor: dict = Depends(require_roles("mess", "admin", "owner", "student", "parent", "guard"))):
    """Get weekly 7-day mess menu schedule."""
    menu = mess_service.get_weekly_mess_menu(actor=actor)
    return {"status": "success", "data": menu}


@router.get("/menu/{day}")
def get_day_menu(
    day: str,
    actor: dict = Depends(require_roles("mess", "admin", "owner", "student", "parent", "guard")),
):
    """Get menu for a specific day of the week."""
    day_menu = mess_service.get_mess_menu_by_day(day_of_week=day, actor=actor)
    return {"status": "success", "data": day_menu}


@router.put("/menu/{day}")
def update_day_menu(
    day: str,
    payload: UpdateDayMenuRequest,
    actor: dict = Depends(require_roles("mess", "admin", "owner")),
):
    """Update meals (Breakfast, Lunch, Snacks, Dinner) for a given day."""
    success, message = mess_service.update_mess_menu_day(
        day_of_week=day,
        breakfast=payload.breakfast,
        lunch=payload.lunch,
        snacks=payload.snacks,
        dinner=payload.dinner,
        actor=actor,
    )
    if not success:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=message)
    return {"status": "success", "message": message}


@router.post("/menu/reset")
def reset_menu(actor: dict = Depends(require_roles("mess", "admin", "owner"))):
    """Reset weekly mess menu back to system defaults."""
    success, message = mess_service.reset_mess_menu_to_default(actor=actor)
    if not success:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=message)
    return {"status": "success", "message": message}


@router.post("/menu/broadcast")
def broadcast_menu_notice(
    payload: BroadcastMenuRequest,
    actor: dict = Depends(require_roles("mess", "admin", "owner")),
):
    """Broadcast today's menu notice to students and staff."""
    success, message = mess_service.broadcast_mess_menu_notice(
        day_of_week=payload.day_of_week,
        actor=actor,
    )
    if not success:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=message)
    return {"status": "success", "message": message}


@router.get("/inventory")
def get_inventory(actor: dict = Depends(require_roles("mess", "admin", "owner"))):
    """List mess ration and ingredient stock items."""
    inventory = mess_service.get_mess_inventory(actor=actor)
    return {"status": "success", "data": inventory}


@router.post("/inventory")
def add_inventory_item(
    payload: AddInventoryItemRequest,
    actor: dict = Depends(require_roles("mess", "admin", "owner")),
):
    """Add a new ingredient / stock item to mess inventory."""
    success, message = mess_service.add_mess_inventory_item(
        item_name=payload.item_name,
        category=payload.category,
        current_stock=payload.current_stock,
        unit=payload.unit,
        min_threshold=payload.min_threshold,
        cost_per_unit=payload.cost_per_unit or 0.0,
        supplier_name=payload.supplier_name or "Local Mandi",
        remarks=payload.remarks or "",
        actor=actor,
    )
    if not success:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=message)
    return {"status": "success", "message": message}


@router.patch("/inventory/{item_id}/stock")
def update_inventory_stock(
    item_id: int,
    payload: UpdateInventoryStockRequest,
    actor: dict = Depends(require_roles("mess", "admin", "owner")),
):
    """Update current stock level for an inventory item."""
    success, message = mess_service.update_mess_inventory_stock(
        item_id=item_id,
        new_stock=payload.new_stock,
        actor=actor,
    )
    if not success:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=message)
    return {"status": "success", "message": message}


@router.delete("/inventory/{item_id}")
def delete_inventory_item(
    item_id: int,
    actor: dict = Depends(require_roles("mess", "admin", "owner")),
):
    """Delete an item from mess inventory."""
    success, message = mess_service.delete_mess_inventory_item(item_id=item_id, actor=actor)
    if not success:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=message)
    return {"status": "success", "message": message}


@router.get("/feedback")
def get_feedback(actor: dict = Depends(require_roles("mess", "admin", "owner"))):
    """List meal ratings and feedback from students."""
    feedback = mess_service.get_mess_feedback_list(actor=actor)
    return {"status": "success", "data": feedback}


@router.get("/special-diets")
def get_special_diets(actor: dict = Depends(require_roles("mess", "admin", "owner"))):
    """List special medical or fasting diets registered for students."""
    diets = mess_service.get_special_diets_list(actor=actor)
    return {"status": "success", "data": diets}


@router.post("/special-diets")
def add_special_diet(
    payload: AddSpecialDietRequest,
    actor: dict = Depends(require_roles("mess", "admin", "owner")),
):
    """Register special dietary needs for a student."""
    success, message = mess_service.add_special_diet(
        student_id=payload.student_id,
        student_name=payload.student_name,
        room_number=payload.room_number,
        diet_type=payload.diet_type,
        reason=payload.reason,
        start_date=payload.start_date,
        end_date=payload.end_date,
        actor=actor,
    )
    if not success:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=message)
    return {"status": "success", "message": message}
