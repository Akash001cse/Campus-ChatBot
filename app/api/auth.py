from fastapi import APIRouter, HTTPException, status
from app.models.schemas import LoginRequest, TokenResponse
from app.core.security import verify_password, create_access_token
from app.db.connection import get_database, COLLECTIONS

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/admin/login", response_model=TokenResponse)
async def admin_login(request: LoginRequest):
    """Admin login endpoint"""
    
    db = get_database()
    
    # Find admin
    admin = db[COLLECTIONS["admins"]].find_one({"username": request.username})
    
    if not admin or not verify_password(request.password, admin["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password"
        )
    
    # Create access token
    access_token = create_access_token(
        data={"sub": admin["username"], "role": "admin"}
    )
    
    return TokenResponse(
        access_token=access_token,
        role="admin",
        user_data={
            "username": admin["username"],
            "full_name": admin.get("full_name", "Admin"),
            "email": admin.get("email", "")
        }
    )


@router.post("/student/login", response_model=TokenResponse)
async def student_login(request: LoginRequest):
    """Student login endpoint"""
    
    db = get_database()
    
    # Find student (username is roll_number)
    student = db[COLLECTIONS["students"]].find_one({"roll_number": request.username})
    
    if not student or not verify_password(request.password, student["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid roll number or password"
        )
    
    # Create access token
    access_token = create_access_token(
        data={
            "sub": student["roll_number"],
            "role": "student",
            "department": student["department"],
            "year": student["year"]
        }
    )
    
    return TokenResponse(
        access_token=access_token,
        role="student",
        user_data={
            "roll_number": student["roll_number"],
            "full_name": student["full_name"],
            "department": student["department"],
            "year": student["year"],
            "email": student.get("email", "")
        }
    )
