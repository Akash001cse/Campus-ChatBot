"""
Sample Timetable Excel Generator
Run this script to generate a sample timetable Excel file for testing
"""
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill

def create_sample_timetable():
    """Create a sample timetable Excel file"""
    
    wb = openpyxl.Workbook()
    
    # Remove default sheet
    wb.remove(wb.active)
    
    # Sample timetable data for 5 day orders
    timetables = {
        "Day Order 1": [
            [1, "Compiler Design", "CS501", "Dr. Ramesh"],
            [2, "Database Management Systems", "CS502", "Dr. Lakshmi"],
            [3, "Computer Networks", "CS503", "Dr. Kumar"],
            [4, "Operating Systems", "CS504", "Dr. Priya"],
            [5, "BREAK", "", ""],
            [6, "Software Engineering", "CS505", "Dr. Suresh"],
            [7, "Web Technologies", "CS506", "Dr. Meena"],
            [8, "CN Lab", "CS503L", "Dr. Kumar"]
        ],
        "Day Order 2": [
            [1, "Database Management Systems", "CS502", "Dr. Lakshmi"],
            [2, "Operating Systems", "CS504", "Dr. Priya"],
            [3, "Compiler Design", "CS501", "Dr. Ramesh"],
            [4, "Web Technologies", "CS506", "Dr. Meena"],
            [5, "BREAK", "", ""],
            [6, "Computer Networks", "CS503", "Dr. Kumar"],
            [7, "DBMS Lab", "CS502L", "Dr. Lakshmi"],
            [8, "DBMS Lab", "CS502L", "Dr. Lakshmi"]
        ],
        "Day Order 3": [
            [1, "Operating Systems", "CS504", "Dr. Priya"],
            [2, "Software Engineering", "CS505", "Dr. Suresh"],
            [3, "Web Technologies", "CS506", "Dr. Meena"],
            [4, "Database Management Systems", "CS502", "Dr. Lakshmi"],
            [5, "BREAK", "", ""],
            [6, "Compiler Design", "CS501", "Dr. Ramesh"],
            [7, "Computer Networks", "CS503", "Dr. Kumar"],
            [8, "OS Lab", "CS504L", "Dr. Priya"]
        ],
        "Day Order 4": [
            [1, "Computer Networks", "CS503", "Dr. Kumar"],
            [2, "Compiler Design", "CS501", "Dr. Ramesh"],
            [3, "Software Engineering", "CS505", "Dr. Suresh"],
            [4, "Operating Systems", "CS504", "Dr. Priya"],
            [5, "BREAK", "", ""],
            [6, "Web Technologies", "CS506", "Dr. Meena"],
            [7, "CD Lab", "CS501L", "Dr. Ramesh"],
            [8, "CD Lab", "CS501L", "Dr. Ramesh"]
        ],
        "Day Order 5": [
            [1, "Web Technologies", "CS506", "Dr. Meena"],
            [2, "Computer Networks", "CS503", "Dr. Kumar"],
            [3, "Operating Systems", "CS504", "Dr. Priya"],
            [4, "Compiler Design", "CS501", "Dr. Ramesh"],
            [5, "BREAK", "", ""],
            [6, "Database Management Systems", "CS502", "Dr. Lakshmi"],
            [7, "Software Engineering", "CS505", "Dr. Suresh"],
            [8, "Web Lab", "CS506L", "Dr. Meena"]
        ]
    }
    
    # Create sheets for each day order
    for sheet_name, periods in timetables.items():
        ws = wb.create_sheet(title=sheet_name)
        
        # Header row
        headers = ["Period", "Subject", "Subject Code", "Faculty"]
        ws.append(headers)
        
        # Style header
        header_fill = PatternFill(start_color="4A90E2", end_color="4A90E2", fill_type="solid")
        header_font = Font(bold=True, color="FFFFFF")
        
        for cell in ws[1]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center", vertical="center")
        
        # Add data
        for period_data in periods:
            ws.append(period_data)
        
        # Adjust column widths
        ws.column_dimensions['A'].width = 10
        ws.column_dimensions['B'].width = 35
        ws.column_dimensions['C'].width = 15
        ws.column_dimensions['D'].width = 20
    
    # Save file
    filename = "sample_timetable_CSE_Year3.xlsx"
    wb.save(filename)
    print(f"✓ Sample timetable created: {filename}")
    print("  Upload this file from Admin Dashboard → Timetable Management")
    print("  Note: You'll need a spell_id from the spells list")


if __name__ == "__main__":
    create_sample_timetable()
