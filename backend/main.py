from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from . import models, database, auth
from pydantic import BaseModel, EmailStr
from typing import List, Optional
from datetime import timedelta
import uvicorn

models.Base.metadata.create_all(bind=database.engine)

app = FastAPI(title="AI Fitness Coach API")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic Schemas
class UserBase(BaseModel):
    name: str
    email: EmailStr
    age: int
    gender: str
    height: float
    weight: float
    goal: str

class UserRegister(UserBase):
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    age: int
    gender: str
    height: float
    weight: float
    goal: str
    bmi: float
    fitness_level: str
    
    class Config:
        from_attributes = True

class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse

class WorkoutBase(BaseModel):
    exercise_type: str
    reps: int
    duration: int
    calories_burned: float

class WorkoutCreate(WorkoutBase):
    pass

class WorkoutResponse(WorkoutBase):
    id: int
    created_at: str
    
    class Config:
        from_attributes = True

# Helper functions
def calculate_bmi(weight: float, height: float):
    h_m = height / 100
    bmi = weight / (h_m * h_m)
    return round(bmi, 2)

def determine_fitness_level(bmi: float):
    if bmi < 18.5: return "Underweight"
    elif 18.5 <= bmi < 25: return "Normal"
    elif 25 <= bmi < 30: return "Overweight"
    else: return "Obese"

# Authentication endpoints
@app.post("/auth/register", response_model=TokenResponse)
def register(user_data: UserRegister, db: Session = Depends(database.get_db)):
    # Check if user exists
    existing_user = db.query(models.User).filter(models.User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Calculate BMI and fitness level
    bmi = calculate_bmi(user_data.weight, user_data.height)
    fitness_level = determine_fitness_level(bmi)
    
    # Create user
    hashed_password = auth.get_password_hash(user_data.password)
    db_user = models.User(
        name=user_data.name,
        email=user_data.email,
        hashed_password=hashed_password,
        age=user_data.age,
        gender=user_data.gender,
        height=user_data.height,
        weight=user_data.weight,
        goal=user_data.goal,
        bmi=bmi,
        fitness_level=fitness_level
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    # Create token
    access_token = auth.create_access_token(data={"sub": db_user.id})
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": db_user
    }

@app.post("/auth/login", response_model=TokenResponse)
def login(user_data: UserLogin, db: Session = Depends(database.get_db)):
    user = auth.authenticate_user(db, user_data.email, user_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token = auth.create_access_token(data={"sub": user.id})
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": user
    }

@app.get("/auth/me", response_model=UserResponse)
def get_current_user_info(current_user: models.User = Depends(auth.get_current_user)):
    return current_user

# User endpoints (legacy, keeping for compatibility)
@app.post("/users/", response_model=dict)
def create_user_legacy(user: UserBase, db: Session = Depends(database.get_db)):
    # For backwards compatibility with existing frontend
    bmi = calculate_bmi(user.weight, user.height)
    fitness_level = determine_fitness_level(bmi)
    
    # Create user without password (legacy mode)
    db_user = models.User(
        name=user.name,
        email=user.email,
        hashed_password=auth.get_password_hash("default"),  # Default password
        age=user.age,
        gender=user.gender,
        height=user.height,
        weight=user.weight,
        goal=user.goal,
        bmi=bmi,
        fitness_level=fitness_level
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    return {"user_id": db_user.id, "message": "User created successfully"}

@app.get("/users/{user_id}", response_model=UserResponse)
def read_user(user_id: int, db: Session = Depends(database.get_db)):
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return db_user

@app.put("/users/{user_id}", response_model=dict)
def update_user(user_id: int, user: UserBase, db: Session = Depends(database.get_db)):
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    
    bmi = calculate_bmi(user.weight, user.height)
    fitness_level = determine_fitness_level(bmi)
    
    db_user.name = user.name
    db_user.email = user.email
    db_user.age = user.age
    db_user.gender = user.gender
    db_user.height = user.height
    db_user.weight = user.weight
    db_user.goal = user.goal
    db_user.bmi = bmi
    db_user.fitness_level = fitness_level
    
    db.commit()
    db.refresh(db_user)
    
    return {"user_id": db_user.id, "message": "User updated successfully"}

# Workout endpoints
@app.post("/users/{user_id}/workouts/", response_model=WorkoutResponse)
def create_workout(user_id: int, workout: WorkoutCreate, db: Session = Depends(database.get_db)):
    db_workout = models.WorkoutHistory(
        user_id=user_id,
        exercise_name=workout.exercise_type,
        sets=0,  # Not used in new system
        reps=workout.reps,
        duration=workout.duration,
        calories_burned=workout.calories_burned,
    )
    db.add(db_workout)
    db.commit()
    db.refresh(db_workout)
    
    return {
        "id": db_workout.id,
        "exercise_type": db_workout.exercise_name,
        "reps": db_workout.reps,
        "duration": db_workout.duration,
        "calories_burned": db_workout.calories_burned,
        "created_at": db_workout.timestamp.isoformat()
    }

@app.get("/users/{user_id}/workouts/", response_model=List[WorkoutResponse])
def read_user_workouts(user_id: int, db: Session = Depends(database.get_db)):
    workouts = db.query(models.WorkoutHistory).filter(models.WorkoutHistory.user_id == user_id).all()
    return [
        {
            "id": w.id,
            "exercise_type": w.exercise_name,
            "reps": w.reps,
            "duration": w.duration if hasattr(w, 'duration') else 0,
            "calories_burned": w.calories_burned,
            "created_at": w.timestamp.isoformat()
        }
        for w in workouts
    ]

@app.get("/users/{user_id}/recommendation/")
def get_recommendation(user_id: int, db: Session = Depends(database.get_db)):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Simple recommendation logic
    exercises = []
    if user.goal == "Weight Loss":
        exercises = [
            {"name": "Squats", "sets": 4, "reps": 15},
            {"name": "Push-ups", "sets": 3, "reps": 12}
        ]
        calories = 250
    elif user.goal == "Muscle Gain":
        exercises = [
            {"name": "Squats", "sets": 4, "reps": 12},
            {"name": "Push-ups", "sets": 4, "reps": 10}
        ]
        calories = 200
    else:  # Endurance
        exercises = [
            {"name": "Squats", "sets": 3, "reps": 20},
            {"name": "Push-ups", "sets": 3, "reps": 15}
        ]
        calories = 300
    
    return {
        "workout_plan": {
            "name": f"{user.goal} Plan",
            "exercises": exercises
        },
        "estimated_calories": calories
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
