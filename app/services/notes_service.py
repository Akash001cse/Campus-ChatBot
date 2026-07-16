import os
from datetime import datetime
from typing import List, Dict, Optional
from fuzzywuzzy import fuzz, process
import re
from app.db.connection import get_database, COLLECTIONS
from app.core.config import settings
from bson import ObjectId


class NotesService:
    """Service for managing study notes with versioning and fuzzy search"""
    
    def __init__(self):
        self.db = get_database()
        self.notes_dir = settings.NOTES_DIR
        
        # Subject name mappings and abbreviations
        self.subject_mappings = {
            "dbms": "Database Management Systems",
            "database": "Database Management Systems",
            "db": "Database Management Systems",
            "os": "Operating Systems",
            "operating system": "Operating Systems",
            "cn": "Computer Networks",
            "network": "Computer Networks",
            "networks": "Computer Networks",
            "cd": "Compiler Design",
            "compiler": "Compiler Design",
            "se": "Software Engineering",
            "software": "Software Engineering",
            "web": "Web Technologies",
            "wt": "Web Technologies",
            "web tech": "Web Technologies"
        }
    
    def save_note(self, file_path: str, filename: str, department: str, year: int,
                 spell: str, subject: str, unit: Optional[str] = None,
                 description: Optional[str] = None, uploaded_by: str = "admin") -> str:
        """
        Save note with versioning
        Creates new version, never deletes old versions
        """
        
        # Check for existing notes with same criteria
        query = {
            "department": department,
            "year": year,
            "spell": spell,
            "subject": subject
        }
        
        if unit:
            query["unit"] = unit
        
        # Get latest version number
        latest = self.db[COLLECTIONS["notes"]].find_one(
            query,
            sort=[("version", -1)]
        )
        
        version = 1
        if latest:
            version = latest.get("version", 0) + 1
        
        # Save note metadata
        note_data = {
            "department": department,
            "year": year,
            "spell": spell,
            "subject": subject,
            "unit": unit,
            "filename": filename,
            "file_path": file_path,
            "version": version,
            "description": description,
            "uploaded_by": uploaded_by,
            "uploaded_at": datetime.utcnow(),
            "is_latest": True
        }
        
        # Mark previous versions as not latest
        if latest:
            self.db[COLLECTIONS["notes"]].update_many(
                query,
                {"$set": {"is_latest": False}}
            )
        
        result = self.db[COLLECTIONS["notes"]].insert_one(note_data)
        return str(result.inserted_id)
    
    def search_notes(self, query_text: str, department: str, year: int) -> List[Dict]:
        """
        Intelligent fuzzy search for notes
        Supports:
        - Subject abbreviations (dbms, os, cn)
        - Unit extraction (u1, u2, unit 3)
        - Partial matching
        """
        
        # Extract unit number if present
        unit_match = re.search(r'u(?:nit)?\s*(\d+)', query_text.lower())
        unit_number = None
        if unit_match:
            unit_number = f"Unit {unit_match.group(1)}"
        
        # Remove unit mentions from query for subject matching
        subject_query = re.sub(r'u(?:nit)?\s*\d+', '', query_text.lower()).strip()
        
        # Normalize subject name using mappings
        normalized_subject = self._normalize_subject(subject_query)
        
        # Build MongoDB query
        mongo_query = {
            "department": department,
            "year": year,
            "is_latest": True
        }
        
        if unit_number:
            mongo_query["unit"] = unit_number
        
        # Get all notes for the department/year
        all_notes = list(self.db[COLLECTIONS["notes"]].find(mongo_query))
        
        if not all_notes:
            return []
        
        # If we have a normalized subject, filter by it
        if normalized_subject:
            filtered_notes = [
                note for note in all_notes
                if normalized_subject.lower() in note.get("subject", "").lower()
            ]
            
            if filtered_notes:
                all_notes = filtered_notes
        
        # If still multiple results, use fuzzy matching on subject
        if len(all_notes) > 1 and subject_query:
            subjects = [note.get("subject", "") for note in all_notes]
            best_match = process.extractOne(subject_query, subjects, scorer=fuzz.token_sort_ratio)
            
            if best_match and best_match[1] > 60:  # 60% confidence threshold
                all_notes = [note for note in all_notes if note.get("subject") == best_match[0]]
        
        # Convert ObjectId to string
        for note in all_notes:
            note["id"] = str(note["_id"])
            del note["_id"]
        
        return all_notes
    
    def _normalize_subject(self, query: str) -> Optional[str]:
        """Normalize subject query using mappings"""
        query_lower = query.lower().strip()
        
        # Direct mapping
        if query_lower in self.subject_mappings:
            return self.subject_mappings[query_lower]
        
        # Partial matching
        for abbr, full_name in self.subject_mappings.items():
            if abbr in query_lower or query_lower in abbr:
                return full_name
        
        return None
    
    def get_notes_by_criteria(self, department: str, year: int, 
                             spell: Optional[str] = None,
                             subject: Optional[str] = None,
                             unit: Optional[str] = None,
                             include_old_versions: bool = False) -> List[Dict]:
        """Get notes by specific criteria"""
        
        query = {
            "department": department,
            "year": year
        }
        
        if spell:
            query["spell"] = spell
        
        if subject:
            query["subject"] = subject
        
        if unit:
            query["unit"] = unit
        
        if not include_old_versions:
            query["is_latest"] = True
        
        notes = list(self.db[COLLECTIONS["notes"]].find(query).sort("uploaded_at", -1))
        
        for note in notes:
            note["id"] = str(note["_id"])
            del note["_id"]
        
        return notes
    
    def get_note_by_id(self, note_id: str) -> Optional[Dict]:
        """Get note by ID"""
        try:
            note = self.db[COLLECTIONS["notes"]].find_one({"_id": ObjectId(note_id)})
            if note:
                note["id"] = str(note["_id"])
                del note["_id"]
            return note
        except:
            return None
    
    def get_all_subjects(self, department: str, year: int) -> List[str]:
        """Get all unique subjects for department/year"""
        subjects = self.db[COLLECTIONS["notes"]].distinct(
            "subject",
            {"department": department, "year": year, "is_latest": True}
        )
        return sorted(subjects)


# Global instance
notes_service = NotesService()
