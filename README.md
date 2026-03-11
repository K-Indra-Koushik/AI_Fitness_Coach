# AI Powered Personal Fitness Coach using Deep Learning

A comprehensive AI-based system to monitor workouts through a webcam, detect body posture using computer vision, analyze performance, count repetitions, and provide personalized workout recommendations.

## Features
- **Real-time Pose Detection**: Uses MediaPipe to track 33 body landmarks.
- **Repetition Counter**: Automated counting for Squats and Push-ups.
- **Posture Correction**: Real-time feedback (e.g., "Go deeper", "Stand straight").
- **Personalized Recommendations**: Plans based on BMI and fitness goals (Weight Loss, Muscle Gain, Endurance).
- **Workout Dashboard**: Interactive visualizations of total reps and calories burned using Plotly.
- **FastAPI Backend**: Robust API with SQLite for storing user profiles and history.

## Project Structure
- `app.py`: Main Streamlit application.
- `backend/`: FastAPI server and database logic.
- `pose_detection/`: MediaPipe integration and angle utilities.
- `exercise_classifier/`: Repetition and posture logic.
- `workout_recommender/`: Fitness planning and calorie estimation.
- `requirements.txt`: Project dependencies.

## Installation & Setup

1. **Clone the repository** (if applicable).
2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
3. **Start the Backend**:
   ```bash
   uvicorn backend.main:app --reload
   ```
4. **Start the Frontend**:
   ```bash
   streamlit run app.py
   ```

## Usage
1. Open the Streamlit interface.
2. Go to the **Profile** page and create your user profile.
3. Go to the **Workout** page, select an exercise, and click **Start Camera**.
4. Perform the exercise in front of your webcam.
5. Click **Stop Camera** to save your session.
6. Check your progress in the **Dashboard**.
