from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from typing import List, Optional
from datetime import datetime
import os
import shutil
from app.api.dependencies import get_current_admin
from app.models.schemas import *
from app.db.connection import get_database, COLLECTIONS
from app.core.config import settings
from app.services.notification_service import notification_service
from app.services.notes_service import notes_service
from bson import ObjectId

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.post("/holidays", dependencies=[Depends(get_current_admin)])
async def announce_holiday(holiday: HolidayCreate):
    """Announce a holiday"""
    
    db = get_database()
    
    holiday_data = {
        "date": holiday.date,
        "reason": holiday.reason,
        "department": holiday.department,
        "year": holiday.year,
        "created_at": datetime.utcnow()
    }
    
    result = db[COLLECTIONS["holidays"]].insert_one(holiday_data)
    
    # Create notification
    notification_service.create_holiday_notification(
        holiday.date,
        holiday.reason,
        holiday.department,
        holiday.year
    )
    
    return {
        "success": True,
        "message": "Holiday announced successfully",
        "holiday_id": str(result.inserted_id)
    }


@router.get("/holidays")
async def get_holidays(current_admin = Depends(get_current_admin)):
    """Get all holidays"""
    
    db = get_database()
    holidays = list(db[COLLECTIONS["holidays"]].find().sort("date", -1))
    
    for holiday in holidays:
        holiday["id"] = str(holiday["_id"])
        del holiday["_id"]
    
    return {"holidays": holidays}


@router.post("/day-order-override", dependencies=[Depends(get_current_admin)])
async def announce_day_order_override(override: DayOrderOverrideCreate):
    """Announce day order override"""
    
    db = get_database()
    
    override_data = {
        "target_date": override.target_date,
        "override_day_order": override.override_day_order,
        "reason": override.reason,
        "department": override.department,
        "year": override.year,
        "applied": False,
        "created_at": datetime.utcnow()
    }
    
    result = db[COLLECTIONS["day_order_overrides"]].insert_one(override_data)
    
    # Create notification
    notification_service.create_override_notification(
        override.target_date,
        override.override_day_order,
        override.reason,
        override.department,
        override.year
    )
    
    return {
        "success": True,
        "message": "Day order override announced successfully",
        "override_id": str(result.inserted_id)
    }


@router.get("/day-order-overrides")
async def get_day_order_overrides(current_admin = Depends(get_current_admin)):
    """Get all day order overrides"""
    
    db = get_database()
    overrides = list(db[COLLECTIONS["day_order_overrides"]].find().sort("target_date", -1))
    
    for override in overrides:
        override["id"] = str(override["_id"])
        del override["_id"]
    
    return {"overrides": overrides}


@router.post("/spells", dependencies=[Depends(get_current_admin)])
async def create_spell(spell: SpellCreate):
    """Create a new spell (semester)"""
    
    db = get_database()
    
    spell_data = {
        "spell_name": spell.spell_name,
        "department": spell.department,
        "year": spell.year,
        "start_date": spell.start_date,
        "end_date": spell.end_date,
        "start_day_order": spell.start_day_order,
        "total_day_orders": spell.total_day_orders,
        "is_active": True,
        "created_at": datetime.utcnow()
    }
    
    result = db[COLLECTIONS["spells"]].insert_one(spell_data)
    
    return {
        "success": True,
        "message": "Spell created successfully",
        "spell_id": str(result.inserted_id)
    }


@router.get("/spells")
async def get_spells(current_admin = Depends(get_current_admin)):
    """Get all spells"""
    
    db = get_database()
    spells = list(db[COLLECTIONS["spells"]].find().sort("created_at", -1))
    
    for spell in spells:
        spell["id"] = str(spell["_id"])
        del spell["_id"]
    
    return {"spells": spells}


@router.post("/notes/upload")
async def upload_notes(
    file: UploadFile = File(...),
    department: str = Form(...),
    year: int = Form(...),
    spell: str = Form(...),
    subject: str = Form(...),
    unit: Optional[str] = Form(None),
    description: Optional[str] = Form(None),
    current_admin = Depends(get_current_admin)
):
    """Upload study notes with versioning"""
    
    # Validate file type
    allowed_extensions = ['.pdf', '.ppt', '.pptx', '.doc', '.docx']
    file_ext = os.path.splitext(file.filename)[1].lower()
    
    if file_ext not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type. Allowed: {', '.join(allowed_extensions)}"
        )
    
    # Create upload directory if not exists
    os.makedirs(settings.NOTES_DIR, exist_ok=True)
    
    # Generate unique filename
    timestamp = datetime.utcnow().strftime("%Y%m%d%H%M%S")
    safe_filename = f"{department}_Y{year}_{subject.replace(' ', '_')}_{timestamp}{file_ext}"
    file_path = os.path.join(settings.NOTES_DIR, safe_filename)
    
    # Save file
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # Save to database with versioning
    note_id = notes_service.save_note(
        file_path=file_path,
        filename=file.filename,
        department=department,
        year=year,
        spell=spell,
        subject=subject,
        unit=unit,
        description=description,
        uploaded_by=current_admin["username"]
    )
    
    # Create notification
    notification_service.create_notes_notification(subject, department, year)
    
    return {
        "success": True,
        "message": "Notes uploaded successfully",
        "note_id": note_id,
        "filename": safe_filename
    }


@router.get("/notes")
async def get_all_notes(
    department: Optional[str] = None,
    year: Optional[int] = None,
    current_admin = Depends(get_current_admin)
):
    """Get all notes (admin view)"""
    
    db = get_database()
    
    query = {"is_latest": True}
    if department:
        query["department"] = department
    if year:
        query["year"] = year
    
    notes = list(db[COLLECTIONS["notes"]].find(query).sort("uploaded_at", -1))
    
    for note in notes:
        note["id"] = str(note["_id"])
        del note["_id"]
    
    return {"notes": notes}


@router.post("/timetable/upload")
async def upload_timetable_excel(
    file: UploadFile = File(...),
    spell_id: str = Form(...),
    department: str = Form(...),
    year: int = Form(...),
    current_admin = Depends(get_current_admin)
):
    """Upload timetable from Excel file"""
    
    if not file.filename.endswith(('.xlsx', '.xls')):
        raise HTTPException(status_code=400, detail="Only Excel files are allowed")
    
    # Save temporary file
    os.makedirs(settings.TIMETABLES_DIR, exist_ok=True)
    temp_path = os.path.join(settings.TIMETABLES_DIR, f"temp_{datetime.utcnow().timestamp()}.xlsx")
    
    with open(temp_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    try:
        # Parse Excel file
        import openpyxl
        wb = openpyxl.load_workbook(temp_path)
        
        from app.services.timetable_service import timetable_service
        
        timetables_created = 0
        
        for sheet in wb.worksheets:
            sheet_name = sheet.title
            
            # Extract day order from sheet name (e.g., "Day Order 1")
            import re
            match = re.search(r'day\s*order\s*(\d+)', sheet_name.lower())
            if not match:
                continue
            
            day_order = int(match.group(1))
            
            # Parse periods (assuming format: Period | Subject | Subject Code | Faculty)
            periods = []
            for row in sheet.iter_rows(min_row=2, values_only=True):
                if row[0] and row[1]:  # Has period number and subject
                    periods.append({
                        "period": int(row[0]),
                        "subject": str(row[1]),
                        "subject_code": str(row[2]) if row[2] else "",
                        "faculty": str(row[3]) if row[3] else ""
                    })
            
            if periods:
                timetable_service.save_timetable(
                    spell_id=spell_id,
                    department=department,
                    year=year,
                    day_order=day_order,
                    periods=periods
                )
                timetables_created += 1
        
        # Clean up temp file
        os.remove(temp_path)
        
        # Create notification
        notification_service.create_timetable_notification(department, year)
        
        return {
            "success": True,
            "message": f"Timetables uploaded successfully ({timetables_created} day orders)",
            "timetables_created": timetables_created
        }
        
    except Exception as e:
        # Clean up on error
        if os.path.exists(temp_path):
            os.remove(temp_path)
        raise HTTPException(status_code=500, detail=f"Error parsing Excel: {str(e)}")


@router.get("/students")
async def get_all_students(current_admin = Depends(get_current_admin)):
    """Get all students"""
    
    db = get_database()
    students = list(db[COLLECTIONS["students"]].find())
    
    for student in students:
        student["id"] = str(student["_id"])
        del student["_id"]
        student.pop("password_hash", None)
    
    return {"students": students}
