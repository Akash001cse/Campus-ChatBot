from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from typing import List, Optional
from datetime import datetime
import os
from app.api.dependencies import get_current_student
from app.models.schemas import ChatRequest, ChatResponse
from app.services.chatbot_service import chatbot_service
from app.services.day_order_service import day_order_service
from app.services.notification_service import notification_service
from app.services.notes_service import notes_service

router = APIRouter(prefix="/student", tags=["Student"])

# Session storage for read notifications (simple in-memory for demo)
session_notifications = {}


@router.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    student = Depends(get_current_student)
):
    """Chat with the chatbot"""
    
    # Get session ID
    session_id = request.session_id or student["roll_number"]
    
    # Get active notifications (not read in this session)
    notification_service.expire_old_notifications()
    
    read_ids = session_notifications.get(session_id, [])
    notifications = notification_service.get_active_notifications(
        student["department"],
        student["year"],
        read_ids
    )
    
    # Mark notifications as read for this session
    if notifications:
        if session_id not in session_notifications:
            session_notifications[session_id] = []
        session_notifications[session_id].extend([n["id"] for n in notifications])
    
    # Get day order info
    day_order_info = day_order_service.get_day_order_info_for_student(
        student["department"],
        student["year"]
    )
    
    # Generate chatbot response
    response = chatbot_service.generate_response(
        request.message,
        student,
        day_order_info,
        notifications
    )
    
    # Add notifications to response if any
    if notifications:
        response["notifications"] = notifications
    
    return ChatResponse(**response)


@router.get("/day-order")
async def get_day_order(
    date: Optional[str] = None,
    student = Depends(get_current_student)
):
    """Get day order information"""
    
    target_date = datetime.utcnow()
    if date:
        try:
            target_date = datetime.fromisoformat(date)
        except:
            raise HTTPException(status_code=400, detail="Invalid date format")
    
    day_order_info = day_order_service.get_day_order_info_for_student(
        student["department"],
        student["year"],
        target_date
    )
    
    return day_order_info


@router.get("/timetable")
async def get_timetable(
    day_order: Optional[int] = None,
    student = Depends(get_current_student)
):
    """Get timetable"""
    
    from app.services.timetable_service import timetable_service
    
    # If no day order specified, get current day order
    if day_order is None:
        day_order_info = day_order_service.calculate_day_order(
            datetime.utcnow(),
            student["department"],
            student["year"]
        )
        
        if not day_order_info["success"] or day_order_info.get("is_holiday"):
            raise HTTPException(
                status_code=400,
                detail="Cannot fetch timetable for holiday or invalid day"
            )
        
        day_order = day_order_info["day_order"]
    
    timetable = timetable_service.get_timetable(
        student["department"],
        student["year"],
        day_order
    )
    
    if not timetable:
        raise HTTPException(
            status_code=404,
            detail=f"Timetable not found for Day Order {day_order}"
        )
    
    return timetable


@router.get("/notes")
async def get_notes(
    subject: Optional[str] = None,
    unit: Optional[str] = None,
    student = Depends(get_current_student)
):
    """Get available study notes"""
    
    notes = notes_service.get_notes_by_criteria(
        department=student["department"],
        year=student["year"],
        subject=subject,
        unit=unit,
        include_old_versions=False
    )
    
    return {"notes": notes}


@router.get("/notes/search")
async def search_notes(
    query: str,
    student = Depends(get_current_student)
):
    """Search notes with fuzzy matching"""
    
    notes = notes_service.search_notes(
        query,
        student["department"],
        student["year"]
    )
    
    return {"notes": notes}


@router.get("/notes/download/{note_id}")
async def download_note(
    note_id: str,
    student = Depends(get_current_student)
):
    """Download a specific note"""
    
    note = notes_service.get_note_by_id(note_id)
    
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    
    # Verify student has access
    if note["department"] != student["department"] or note["year"] != student["year"]:
        raise HTTPException(status_code=403, detail="Access denied")
    
    file_path = note["file_path"]
    
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found on server")
    
    return FileResponse(
        file_path,
        media_type='application/octet-stream',
        filename=note["filename"]
    )


@router.get("/notifications")
async def get_notifications(
    student = Depends(get_current_student)
):
    """Get active notifications"""
    
    notification_service.expire_old_notifications()
    
    notifications = notification_service.get_active_notifications(
        student["department"],
        student["year"]
    )
    
    return {"notifications": notifications}
