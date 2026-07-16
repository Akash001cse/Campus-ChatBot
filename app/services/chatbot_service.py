import re
from typing import Dict, Optional, List
from datetime import datetime, timedelta
from fuzzywuzzy import fuzz


class ChatbotNLP:
    """
    Rule-based NLP engine for chatbot
    Supports Tamil/English with intent detection
    """
    
    def __init__(self):
        # Tamil to English translations
        self.tamil_translations = {
            # Greetings
            "வணக்கம்": "hello",
            "ஹாய்": "hi",
            "ஹலோ": "hello",
            
            # Time-related
            "இன்று": "today",
            "நாளை": "tomorrow",
            "நேற்று": "yesterday",
            
            # Timetable
            "டைம் டேபிள்": "timetable",
            "நேர அட்டவணை": "timetable",
            "வகுப்பு": "class",
            "பீரியட்": "period",
            
            # Day order
            "டே ஆர்டர்": "day order",
            "நாள் வரிசை": "day order",
            
            # Notes
            "குறிப்புகள்": "notes",
            "நோட்ஸ்": "notes",
            
            # Holiday
            "விடுமுறை": "holiday",
            
            # Questions
            "என்ன": "what",
            "எப்போது": "when",
            "எங்கே": "where"
        }
        
        # Intent patterns
        self.intent_patterns = {
            "greeting": [
                r'\b(hi|hello|hey|hai|hola|greetings|வணக்கம்|ஹாய்)\b',
            ],
            "timetable": [
                r'\b(timetable|time table|schedule|class|periods?|டைம்\s*டேபிள்|வகுப்பு)\b',
                r'\b(what|which|என்ன).*(class|period|subject)',
                r'\b(show|display|get|tell).*(timetable|schedule)',
            ],
            "day_order": [
                r'\b(day\s*order|dayorder|டே\s*ஆர்டர்|நாள்\s*வரிசை)\b',
                r'\b(which|what|என்ன).*(day\s*order)',
                r'\b(today|tomorrow|நேற்று|இன்று|நாளை).*(day\s*order)',
            ],
            "notes": [
                r'\b(notes?|study\s*material|குறிப்புகள்|நோட்ஸ்)\b',
                r'\b(download|get|show|need).*(notes?)',
                r'\b(unit|chapter|u\d+)',
            ],
            "holiday": [
                r'\b(holiday|leave|off|விடுமுறை)\b',
                r'\b(is\s*today|tomorrow).*(holiday|off)',
            ],
        }
    
    def translate_tamil_to_english(self, text: str) -> str:
        """Translate Tamil words to English"""
        normalized = text.lower()
        
        for tamil, english in self.tamil_translations.items():
            normalized = normalized.replace(tamil, english)
        
        return normalized
    
    def detect_intent(self, message: str) -> str:
        """Detect user intent from message"""
        
        # Normalize message
        normalized = self.translate_tamil_to_english(message)
        normalized = normalized.lower().strip()
        
        # Check each intent pattern
        scores = {}
        for intent, patterns in self.intent_patterns.items():
            score = 0
            for pattern in patterns:
                if re.search(pattern, normalized, re.IGNORECASE):
                    score += 1
            scores[intent] = score
        
        # Return intent with highest score
        if max(scores.values()) > 0:
            return max(scores, key=scores.get)
        
        return "unknown"
    
    def extract_date_context(self, message: str) -> str:
        """Extract date context (today, tomorrow, etc.)"""
        normalized = self.translate_tamil_to_english(message).lower()
        
        if re.search(r'\b(tomorrow|நாளை)\b', normalized):
            return "tomorrow"
        elif re.search(r'\b(yesterday|நேற்று)\b', normalized):
            return "yesterday"
        else:
            return "today"
    
    def extract_unit_number(self, message: str) -> Optional[str]:
        """Extract unit number from message"""
        # Match patterns like: u1, u2, unit 1, unit 2
        match = re.search(r'u(?:nit)?\s*(\d+)', message.lower())
        if match:
            return f"Unit {match.group(1)}"
        return None
    
    def extract_subject_keywords(self, message: str) -> List[str]:
        """Extract potential subject keywords"""
        normalized = self.translate_tamil_to_english(message).lower()
        
        # Remove common words
        stop_words = {'the', 'a', 'an', 'for', 'of', 'give', 'show', 'get', 'me', 
                     'my', 'notes', 'note', 'unit', 'chapter'}
        
        words = re.findall(r'\b\w+\b', normalized)
        keywords = [w for w in words if w not in stop_words and len(w) > 2]
        
        return keywords


class ChatbotService:
    """Main chatbot service handling conversations"""
    
    def __init__(self):
        self.nlp = ChatbotNLP()
    
    def generate_response(self, message: str, student_data: Dict, 
                         day_order_info: Dict, notifications: List[Dict]) -> Dict:
        """Generate chatbot response based on intent"""
        
        intent = self.nlp.detect_intent(message)
        
        if intent == "greeting":
            return self._handle_greeting(student_data)
        
        elif intent == "timetable":
            return self._handle_timetable(message, student_data, day_order_info)
        
        elif intent == "day_order":
            return self._handle_day_order(message, student_data, day_order_info)
        
        elif intent == "notes":
            return self._handle_notes(message, student_data)
        
        elif intent == "holiday":
            return self._handle_holiday(message, student_data, day_order_info)
        
        else:
            return self._handle_unknown(message, student_data)
    
    def _handle_greeting(self, student_data: Dict) -> Dict:
        """Handle greeting intent"""
        name = student_data.get("full_name", "Student")
        
        responses = [
            f"Hello {name}! How can I assist you today?",
            f"Hi {name}! What would you like to know?",
            f"Hey {name}! I'm here to help. What do you need?"
        ]
        
        import random
        response = random.choice(responses)
        
        suggestions = [
            "Ask me about today's timetable",
            "Check what day order it is",
            "Search for study notes",
            "Check for holidays"
        ]
        
        return {
            "response": response,
            "intent": "greeting",
            "suggestions": suggestions
        }
    
    def _handle_timetable(self, message: str, student_data: Dict, 
                         day_order_info: Dict) -> Dict:
        """Handle timetable queries"""
        
        date_context = self.nlp.extract_date_context(message)
        
        # Get timetable for specific day
        target_date = datetime.utcnow()
        if date_context == "tomorrow":
            target_date += timedelta(days=1)
        elif date_context == "yesterday":
            target_date -= timedelta(days=1)
        
        # Import here to avoid circular dependency
        from app.services.day_order_service import day_order_service
        from app.services.timetable_service import timetable_service
        
        day_info = day_order_service.calculate_day_order(
            target_date,
            student_data["department"],
            student_data["year"]
        )
        
        if not day_info["success"]:
            return {
                "response": day_info.get("message", "Unable to fetch timetable information."),
                "intent": "timetable"
            }
        
        if day_info.get("is_holiday"):
            reason = day_info.get("holiday_reason", "Holiday")
            return {
                "response": f"{date_context.capitalize()} ({target_date.strftime('%d %B')}) is a holiday. Reason: {reason}",
                "intent": "timetable",
                "data": {"is_holiday": True, "reason": reason}
            }
        
        day_order = day_info["day_order"]
        timetable = timetable_service.get_timetable(
            student_data["department"],
            student_data["year"],
            day_order
        )
        
        if not timetable:
            return {
                "response": f"Timetable not available for Day Order {day_order}.",
                "intent": "timetable"
            }
        
        # Format timetable response
        response = f"📅 Timetable for {date_context.capitalize()} - Day Order {day_order}\n"
        response += f"📆 Date: {target_date.strftime('%d %B %Y, %A')}\n\n"
        
        for period in timetable["periods"]:
            period_num = period["period"]
            subject = period["subject"]
            subject_code = period["subject_code"]
            faculty = period["faculty"]
            
            if subject == "BREAK":
                response += f"☕ Period {period_num}: BREAK\n"
            else:
                response += f"📚 Period {period_num}: {subject} ({subject_code})\n"
                response += f"   👨‍🏫 Faculty: {faculty}\n"
        
        return {
            "response": response,
            "intent": "timetable",
            "data": {
                "day_order": day_order,
                "date": target_date.strftime('%Y-%m-%d'),
                "timetable": timetable["periods"]
            }
        }
    
    def _handle_day_order(self, message: str, student_data: Dict, 
                         day_order_info: Dict) -> Dict:
        """Handle day order queries"""
        
        date_context = self.nlp.extract_date_context(message)
        
        target_date = datetime.utcnow()
        if date_context == "tomorrow":
            target_date += timedelta(days=1)
        elif date_context == "yesterday":
            target_date -= timedelta(days=1)
        
        from app.services.day_order_service import day_order_service
        
        day_info = day_order_service.calculate_day_order(
            target_date,
            student_data["department"],
            student_data["year"]
        )
        
        if not day_info["success"]:
            return {
                "response": day_info.get("message", "Unable to fetch day order information."),
                "intent": "day_order"
            }
        
        response = f"📅 Day Order Information for {date_context.capitalize()}\n"
        response += f"📆 Date: {target_date.strftime('%d %B %Y, %A')}\n\n"
        
        if day_info.get("is_holiday"):
            reason = day_info.get("holiday_reason", "Holiday")
            response += f"🏖️ Today is a holiday!\n"
            response += f"📝 Reason: {reason}\n"
        else:
            day_order = day_info["day_order"]
            response += f"📌 Day Order: {day_order}\n"
            
            if day_info.get("is_saturday"):
                response += f"📅 Note: Saturday follows the previous day order.\n"
            
            if day_info.get("is_override"):
                response += f"⚠️ Special Override: {day_info.get('override_reason', '')}\n"
        
        # Add next day info
        if day_info.get("next_day_order"):
            response += f"\n🔜 Next Day Order: {day_info['next_day_order']}"
        elif day_info.get("next_is_holiday"):
            response += f"\n🔜 Tomorrow is a holiday"
        
        return {
            "response": response,
            "intent": "day_order",
            "data": day_info
        }
    
    def _handle_notes(self, message: str, student_data: Dict) -> Dict:
        """Handle study notes queries"""
        
        from app.services.notes_service import notes_service
        
        # Try fuzzy search first
        notes = notes_service.search_notes(
            message,
            student_data["department"],
            student_data["year"]
        )
        
        if not notes:
            # Get all available subjects
            subjects = notes_service.get_all_subjects(
                student_data["department"],
                student_data["year"]
            )
            
            response = "❌ No notes found for your query.\n\n"
            if subjects:
                response += "📚 Available subjects:\n"
                for subject in subjects:
                    response += f"  • {subject}\n"
                response += "\nTry searching with subject name or abbreviation (e.g., 'dbms notes', 'os unit 2')"
            else:
                response += "No notes uploaded yet for your class."
            
            return {
                "response": response,
                "intent": "notes",
                "data": {"available_subjects": subjects}
            }
        
        response = f"📚 Found {len(notes)} note(s):\n\n"
        
        for i, note in enumerate(notes, 1):
            response += f"{i}. {note['subject']}"
            if note.get('unit'):
                response += f" - {note['unit']}"
            response += f"\n   📄 File: {note['filename']}\n"
            response += f"   📅 Uploaded: {note['uploaded_at'].strftime('%d %b %Y')}\n"
            response += f"   🔗 ID: {note['id']}\n\n"
        
        response += "💡 Click on 'Download Notes' to get the files."
        
        return {
            "response": response,
            "intent": "notes",
            "data": {"notes": notes}
        }
    
    def _handle_holiday(self, message: str, student_data: Dict, 
                       day_order_info: Dict) -> Dict:
        """Handle holiday queries"""
        
        date_context = self.nlp.extract_date_context(message)
        
        target_date = datetime.utcnow()
        if date_context == "tomorrow":
            target_date += timedelta(days=1)
        
        from app.services.day_order_service import day_order_service
        
        day_info = day_order_service.calculate_day_order(
            target_date,
            student_data["department"],
            student_data["year"]
        )
        
        if day_info.get("is_holiday"):
            reason = day_info.get("holiday_reason", "Holiday")
            response = f"✅ Yes, {date_context} ({target_date.strftime('%d %B')}) is a holiday!\n"
            response += f"📝 Reason: {reason}"
        else:
            response = f"❌ No, {date_context} ({target_date.strftime('%d %B')}) is a working day.\n"
            response += f"📌 Day Order: {day_info.get('day_order')}"
        
        return {
            "response": response,
            "intent": "holiday",
            "data": day_info
        }
    
    def _handle_unknown(self, message: str, student_data: Dict) -> Dict:
        """Handle unknown intents"""
        
        response = "I'm not sure I understand. I can help you with:\n\n"
        response += "📅 Timetable information\n"
        response += "📌 Day order details\n"
        response += "📚 Study notes\n"
        response += "🏖️ Holiday information\n\n"
        response += "Try asking something like:\n"
        response += "  • What's today's timetable?\n"
        response += "  • Which day order is it?\n"
        response += "  • DBMS unit 2 notes\n"
        response += "  • Is tomorrow a holiday?"
        
        return {
            "response": response,
            "intent": "unknown"
        }


# Global instance
chatbot_service = ChatbotService()
