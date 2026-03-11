import streamlit as st
import cv2
import numpy as np
import requests
import time
from pose_detection.pose_module import PoseDetector
from exercise_classifier.classifier import ExerciseClassifier
from workout_recommender.recommender import WorkoutRecommender
import plotly.express as px
import pandas as pd

# Page Config
st.set_page_config(page_title="AI Fitness Coach", layout="wide")

# API Base URL
API_URL = "http://localhost:8000"

# Initialize Session State
if 'user_id' not in st.session_state:
    st.session_state.user_id = None
if 'user_data' not in st.session_state:
    st.session_state.user_data = None

# Sidebar Navigation
st.sidebar.title("🏋️ AI Fitness Coach")
page = st.sidebar.radio("Go to", ["Home", "Profile", "Workout", "Dashboard"])

# Home Page
if page == "Home":
    st.title("Welcome to AI Powered Personal Fitness Coach")
    st.markdown("""
    ### Transform your fitness journey with AI.
    - **Real-time Pose Detection**: Monitor your form with computer vision.
    - **Repetition Counter**: Automated counting for multiple exercises.
    - **Personalized Recommendations**: Plans tailored to your goals.
    - **Visualized Analytics**: Track your progress over time.
    """)
    if not st.session_state.user_id:
        st.info("Please create a profile to get started!")

# Profile Page
elif page == "Profile":
    st.title("User Profile")
    with st.form("user_profile"):
        name = st.text_input("Name")
        email = st.text_input("Email")
        age = st.number_input("Age", min_value=5, max_value=120, value=25)
        gender = st.selectbox("Gender", ["Male", "Female", "Other"])
        height = st.number_input("Height (cm)", min_value=50, max_value=250, value=170)
        weight = st.number_input("Weight (kg)", min_value=10, max_value=300, value=70)
        goal = st.selectbox("Fitness Goal", ["Weight Loss", "Muscle Gain", "Endurance"])
        
        submit = st.form_submit_button("Save Profile")
        
        if submit:
            payload = {
                "name": name,
                "email": email,
                "age": age,
                "gender": gender,
                "height": height,
                "weight": weight,
                "goal": goal
            }
            try:
                response = requests.post(f"{API_URL}/users/", json=payload)
                if response.status_code == 200:
                    data = response.json()
                    st.session_state.user_id = data['user_id']
                    # Fetch user data
                    user_response = requests.get(f"{API_URL}/users/{st.session_state.user_id}")
                    if user_response.status_code == 200:
                        st.session_state.user_data = user_response.json()
                        st.success(f"Profile saved! Your BMI is {st.session_state.user_data['bmi']} ({st.session_state.user_data['fitness_level']})")
                else:
                    st.error(f"Error saving profile. Status: {response.status_code}")
            except Exception as e:
                st.error(f"Connection error: {e}")

    if st.session_state.user_data:
        st.write("---")
        st.write(f"**Current Status for {st.session_state.user_data['name']}:**")
        st.write(f"Goal: {st.session_state.user_data['goal']}")
        st.write(f"BMI: {st.session_state.user_data['bmi']}")

# Workout Page
elif page == "Workout":
    st.title("Real-time Workout Session")
    if not st.session_state.user_id:
        st.warning("Please create your profile first!")
    else:
        exercise_type = st.sidebar.selectbox("Select Exercise", ["Squats", "Push-ups"])
        
        recommender = WorkoutRecommender()
        plans = recommender.get_recommendation(st.session_state.user_data['goal'])
        st.sidebar.info(f"Target: {plans[0]['reps']} reps x {plans[0]['sets']} sets")

        run = st.button("Start Camera")
        stop = st.button("Stop Camera")
        
        FRAME_WINDOW = st.image([])
        detector = PoseDetector()
        classifier = ExerciseClassifier()
        
        camera = cv2.VideoCapture(0)
        
        start_time = time.time()
        
        while run:
            success, img = camera.read()
            if not success:
                st.error("Failed to Capture Video")
                break
            
            img = detector.find_pose(img)
            lm_list = detector.find_position(img, draw=False)
            
            if exercise_type == "Squats":
                count, stage, feedback = classifier.process_squat(lm_list)
            else:
                count, stage, feedback = classifier.process_pushup(lm_list)
                
            # UI Overlays
            cv2.rectangle(img, (0, 0), (250, 75), (245, 117, 16), -1)
            cv2.putText(img, 'REPS', (15, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1, cv2.LINE_AA)
            cv2.putText(img, str(count), (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 2, (255, 255, 255), 2, cv2.LINE_AA)
            cv2.putText(img, 'STAGE', (65, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1, cv2.LINE_AA)
            cv2.putText(img, stage if stage else "", (60, 60), cv2.FONT_HERSHEY_SIMPLEX, 2, (255, 255, 255), 2, cv2.LINE_AA)
            
            if feedback:
                st.sidebar.warning(feedback)

            FRAME_WINDOW.image(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
            
            if stop:
                duration = (time.time() - start_time) / 60
                cals = recommender.estimate_calories(exercise_type, duration, st.session_state.user_data['weight'])
                
                # Save to DB
                workout_payload = {
                    "user_id": st.session_state.user_id,
                    "exercise_name": exercise_type,
                    "sets": 1, 
                    "reps": count,
                    "calories_burned": cals
                }
                requests.post(f"{API_URL}/workouts/", json=workout_payload)
                st.success(f"Session Saved! Calories burned: {cals}")
                break
        camera.release()

# Dashboard Page
elif page == "Dashboard":
    st.title("Workout Analytics")
    if not st.session_state.user_id:
        st.warning("Please create your profile first!")
    else:
        try:
            response = requests.get(f"{API_URL}/users/{st.session_state.user_id}/workouts/")
            if response.status_code == 200:
                workouts = response.json()
                if workouts:
                    df = pd.DataFrame(workouts)
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        st.subheader("Total Reps by Exercise")
                        fig1 = px.bar(df, x="exercise_name", y="reps", color="exercise_name", title="Exercise Progress")
                        st.plotly_chart(fig1)
                    
                    with col2:
                        st.subheader("Calories Burned Over Time")
                        fig2 = px.line(df, x="timestamp", y="calories_burned", title="Calorie Trend")
                        st.plotly_chart(fig2)
                else:
                    st.info("No workouts found yet. Start training!")
        except Exception as e:
            st.error(f"Error fetching data: {e}")
