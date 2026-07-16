from datetime import datetime
from typing import List, Dict, Optional
from app.db.connection import get_database, COLLECTIONS
from bson import ObjectId


class NotificationService:
    """Service for managing notifications with auto-expiry"""
    
    def __init__(self):
        self.db = get_database()
    
    def create_notification(self, title: str, message: str, notification_type: str,
                          department: Optional[str] = None, year: Optional[int] = None,
                          expires_at: Optional[datetime] = None) -> str:
        """Create a new notification"""
        
        notification = {
            "title": title,
            "message": message,
            "notification_type": notification_type,  # holiday, override, notes, timetable
            "department": department,
            "year": year,
            "created_at": datetime.utcnow(),
            "expires_at": expires_at,
            "is_active": True
        }
        
        result = self.db[COLLECTIONS["notifications"]].insert_one(notification)
        return str(result.inserted_id)
    
    def get_active_notifications(self, department: str, year: int, 
                                session_read_ids: Optional[List[str]] = None) -> List[Dict]:
        """
        Get active notifications for student
        Filters out:
        1. Expired notifications (by date)
        2. Already read in current session
        """
        
        now = datetime.utcnow()
        
        # Build query
        query = {
            "$or": [
                {"department": department, "year": year},
                {"department": None, "year": None}
            ],
            "is_active": True,
            "$or": [
                {"expires_at": None},
                {"expires_at": {"$gt": now}}
            ]
        }
        
        # Exclude session-read notifications
        if session_read_ids:
            query["_id"] = {"$nin": [ObjectId(id) for id in session_read_ids]}
        
        notifications = list(self.db[COLLECTIONS["notifications"]].find(query).sort("created_at", -1))
        
        # Convert ObjectId to string
        for notif in notifications:
            notif["id"] = str(notif["_id"])
            del notif["_id"]
        
        return notifications
    
    def expire_old_notifications(self):
        """Mark expired notifications as inactive (called at read-time)"""
        now = datetime.utcnow()
        
        self.db[COLLECTIONS["notifications"]].update_many(
            {
                "expires_at": {"$lt": now},
                "is_active": True
            },
            {
                "$set": {"is_active": False}
            }
        )
    
    def create_holiday_notification(self, holiday_date: datetime, reason: str,
                                   department: Optional[str] = None, 
                                   year: Optional[int] = None):
        """Create notification for holiday announcement"""
        
        title = "Holiday Declared"
        message = f"Holiday on {holiday_date.strftime('%d %B %Y')} - {reason}"
        
        # Expire after the holiday date
        expires_at = holiday_date.replace(hour=23, minute=59, second=59)
        
        return self.create_notification(
            title=title,
            message=message,
            notification_type="holiday",
            department=department,
            year=year,
            expires_at=expires_at
        )
    
    def create_override_notification(self, target_date: datetime, day_order: int, 
                                    reason: str, department: Optional[str] = None,
                                    year: Optional[int] = None):
        """Create notification for day order override"""
        
        title = "Day Order Override"
        message = f"Day Order {day_order} on {target_date.strftime('%d %B %Y')} - {reason}"
        
        # Expire after the target date
        expires_at = target_date.replace(hour=23, minute=59, second=59)
        
        return self.create_notification(
            title=title,
            message=message,
            notification_type="override",
            department=department,
            year=year,
            expires_at=expires_at
        )
    
    def create_notes_notification(self, subject: str, department: str, year: int):
        """Create notification for new notes upload"""
        
        title = "New Study Notes"
        message = f"New notes uploaded for {subject}"
        
        # Notes notifications expire after 7 days
        from datetime import timedelta
        expires_at = datetime.utcnow() + timedelta(days=7)
        
        return self.create_notification(
            title=title,
            message=message,
            notification_type="notes",
            department=department,
            year=year,
            expires_at=expires_at
        )
    
    def create_timetable_notification(self, department: str, year: int):
        """Create notification for timetable update"""
        
        title = "Timetable Updated"
        message = f"Timetable has been updated for {department} Year {year}"
        
        # Timetable notifications expire after 3 days
        from datetime import timedelta
        expires_at = datetime.utcnow() + timedelta(days=3)
        
        return self.create_notification(
            title=title,
            message=message,
            notification_type="timetable",
            department=department,
            year=year,
            expires_at=expires_at
        )


# Global instance
notification_service = NotificationService()
