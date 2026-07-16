from datetime import datetime, timedelta
from typing import Optional, Dict
from app.db.connection import get_database, COLLECTIONS


class DayOrderService:
    """Service for calculating day orders with override and holiday logic"""
    
    def __init__(self):
        self.db = get_database()
    
    def get_active_spell(self, department: str, year: int) -> Optional[Dict]:
        """Get active spell for department and year"""
        today = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
        
        spell = self.db[COLLECTIONS["spells"]].find_one({
            "department": department,
            "year": year,
            "start_date": {"$lte": today},
            "end_date": {"$gte": today},
            "is_active": True
        })
        
        if spell:
            spell["_id"] = str(spell["_id"])
        
        return spell
    
    def is_holiday(self, date: datetime, department: str = None, year: int = None) -> Optional[Dict]:
        """Check if given date is a holiday"""
        query = {
            "date": {
                "$gte": date.replace(hour=0, minute=0, second=0, microsecond=0),
                "$lt": date.replace(hour=23, minute=59, second=59, microsecond=999999)
            }
        }
        
        # Check for department/year specific holidays or general holidays
        holiday = self.db[COLLECTIONS["holidays"]].find_one({
            **query,
            "$or": [
                {"department": department, "year": year},
                {"department": None, "year": None}
            ]
        })
        
        return holiday
    
    def get_override_for_date(self, date: datetime, department: str = None, year: int = None) -> Optional[Dict]:
        """Get day order override for specific date"""
        query = {
            "target_date": {
                "$gte": date.replace(hour=0, minute=0, second=0, microsecond=0),
                "$lt": date.replace(hour=23, minute=59, second=59, microsecond=999999)
            },
            "applied": False
        }
        
        # Check for department/year specific override or general override
        override = self.db[COLLECTIONS["day_order_overrides"]].find_one({
            **query,
            "$or": [
                {"department": department, "year": year},
                {"department": None, "year": None}
            ]
        })
        
        return override
    
    def mark_override_as_applied(self, override_id):
        """Mark an override as applied"""
        from bson import ObjectId
        self.db[COLLECTIONS["day_order_overrides"]].update_one(
            {"_id": ObjectId(override_id)},
            {"$set": {"applied": True}}
        )
    
    def calculate_day_order(self, date: datetime, department: str, year: int) -> Dict:
        """
        Calculate day order for given date with all business logic
        
        Rules:
        1. Sunday is always a holiday
        2. Saturday is a working day but does NOT increment day order
        3. Holidays freeze day order
        4. Admin overrides take precedence
        5. Day order cycles from 1 to total_day_orders
        """
        
        # Get active spell
        spell = self.get_active_spell(department, year)
        if not spell:
            return {
                "success": False,
                "message": f"No active spell found for {department} Year {year}",
                "day_order": None,
                "is_holiday": False,
                "is_saturday": False
            }
        
        total_day_orders = spell.get("total_day_orders", 5)
        start_date = spell["start_date"]
        start_day_order = spell.get("start_day_order", 1)
        
        # Check if Sunday
        if date.weekday() == 6:  # Sunday
            return {
                "success": True,
                "day_order": None,
                "is_holiday": True,
                "holiday_reason": "Sunday",
                "is_saturday": False
            }
        
        # Check for declared holidays
        holiday = self.is_holiday(date, department, year)
        if holiday:
            return {
                "success": True,
                "day_order": None,
                "is_holiday": True,
                "holiday_reason": holiday.get("reason", "Holiday"),
                "is_saturday": False
            }
        
        # Check for admin override
        override = self.get_override_for_date(date, department, year)
        if override:
            # Mark override as applied
            self.mark_override_as_applied(str(override["_id"]))
            
            return {
                "success": True,
                "day_order": override["override_day_order"],
                "is_holiday": False,
                "is_saturday": date.weekday() == 5,
                "is_override": True,
                "override_reason": override.get("reason", "Admin override")
            }
        
        # Saturday - working day but does NOT increment
        if date.weekday() == 5:  # Saturday
            # Find the last working day's day order
            prev_day_order = self._get_previous_day_order(date, department, year, spell)
            
            return {
                "success": True,
                "day_order": prev_day_order,
                "is_holiday": False,
                "is_saturday": True,
                "note": "Saturday follows previous day order"
            }
        
        # Normal calculation for weekdays (Mon-Fri)
        # Count working days from start_date to current date
        working_days = self._count_working_days(start_date, date, department, year)
        
        # Calculate day order
        day_order = ((start_day_order - 1 + working_days) % total_day_orders) + 1
        
        return {
            "success": True,
            "day_order": day_order,
            "is_holiday": False,
            "is_saturday": False,
            "working_days_count": working_days
        }
    
    def _get_previous_day_order(self, date: datetime, department: str, year: int, spell: Dict) -> int:
        """Get the day order of the previous working day"""
        current = date - timedelta(days=1)
        
        # Go back up to 7 days to find last working day
        for _ in range(7):
            if current.weekday() == 6:  # Skip Sunday
                current -= timedelta(days=1)
                continue
            
            if self.is_holiday(current, department, year):
                current -= timedelta(days=1)
                continue
            
            # Found a working day
            if current.weekday() == 5:  # If it was Saturday, go back one more
                return self._get_previous_day_order(current, department, year, spell)
            
            # Calculate day order for this day
            result = self.calculate_day_order(current, department, year)
            if result["success"] and result["day_order"]:
                return result["day_order"]
            
            current -= timedelta(days=1)
        
        # If no working day found, return start day order
        return spell.get("start_day_order", 1)
    
    def _count_working_days(self, start_date: datetime, end_date: datetime, 
                           department: str, year: int) -> int:
        """
        Count working days between start_date and end_date
        Excludes: Sundays, holidays, and Saturdays
        """
        count = 0
        current = start_date
        
        while current < end_date:
            # Skip Sunday
            if current.weekday() == 6:
                current += timedelta(days=1)
                continue
            
            # Skip Saturday (working day but doesn't increment)
            if current.weekday() == 5:
                current += timedelta(days=1)
                continue
            
            # Skip holidays
            if self.is_holiday(current, department, year):
                current += timedelta(days=1)
                continue
            
            # This is a working day
            count += 1
            current += timedelta(days=1)
        
        return count
    
    def get_day_order_info_for_student(self, department: str, year: int, 
                                       target_date: Optional[datetime] = None) -> Dict:
        """Get comprehensive day order information for student"""
        if target_date is None:
            target_date = datetime.utcnow()
        
        result = self.calculate_day_order(target_date, department, year)
        
        if not result["success"]:
            return result
        
        # Add additional information
        result["date"] = target_date.strftime("%Y-%m-%d")
        result["day_name"] = target_date.strftime("%A")
        
        # Get next day info
        next_date = target_date + timedelta(days=1)
        next_result = self.calculate_day_order(next_date, department, year)
        result["next_day_order"] = next_result.get("day_order")
        result["next_is_holiday"] = next_result.get("is_holiday", False)
        
        return result


# Global instance
day_order_service = DayOrderService()
