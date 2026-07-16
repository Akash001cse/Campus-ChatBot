from typing import Dict, Optional, List
from app.db.connection import get_database, COLLECTIONS
from bson import ObjectId


class TimetableService:
    """Service for managing timetables"""
    
    def __init__(self):
        self.db = get_database()
    
    def get_timetable(self, department: str, year: int, day_order: int) -> Optional[Dict]:
        """Get timetable for specific department, year, and day order"""
        
        # First, get active spell
        from app.services.day_order_service import day_order_service
        spell = day_order_service.get_active_spell(department, year)
        
        if not spell:
            return None
        
        spell_id = spell["_id"]
        
        # Get timetable
        timetable = self.db[COLLECTIONS["timetables"]].find_one({
            "spell_id": spell_id,
            "department": department,
            "year": year,
            "day_order": day_order
        })
        
        if timetable:
            timetable["id"] = str(timetable["_id"])
            del timetable["_id"]
        
        return timetable
    
    def save_timetable(self, spell_id: str, department: str, year: int,
                      day_order: int, periods: List[Dict]) -> str:
        """Save or update timetable"""
        
        # Check if timetable exists
        existing = self.db[COLLECTIONS["timetables"]].find_one({
            "spell_id": spell_id,
            "department": department,
            "year": year,
            "day_order": day_order
        })
        
        timetable_data = {
            "spell_id": spell_id,
            "department": department,
            "year": year,
            "day_order": day_order,
            "periods": periods,
            "updated_at": __import__('datetime').datetime.utcnow()
        }
        
        if existing:
            # Update existing
            self.db[COLLECTIONS["timetables"]].update_one(
                {"_id": existing["_id"]},
                {"$set": timetable_data}
            )
            return str(existing["_id"])
        else:
            # Create new
            from datetime import datetime
            timetable_data["created_at"] = datetime.utcnow()
            result = self.db[COLLECTIONS["timetables"]].insert_one(timetable_data)
            return str(result.inserted_id)
    
    def get_all_timetables(self, department: str, year: int) -> List[Dict]:
        """Get all timetables for department and year"""
        
        timetables = list(self.db[COLLECTIONS["timetables"]].find({
            "department": department,
            "year": year
        }).sort("day_order", 1))
        
        for tt in timetables:
            tt["id"] = str(tt["_id"])
            del tt["_id"]
        
        return timetables


# Global instance
timetable_service = TimetableService()
