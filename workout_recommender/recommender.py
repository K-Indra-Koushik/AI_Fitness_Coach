class WorkoutRecommender:
    def __init__(self):
        # Basic mapping of goals to exercise plans
        self.recommendations = {
            "Weight Loss": [
                {"exercise": "Jumping Jacks", "sets": 3, "reps": 20, "rest": "30s"},
                {"exercise": "Lunges", "sets": 3, "reps": 15, "rest": "30s"},
                {"exercise": "Squats", "sets": 3, "reps": 15, "rest": "30s"}
            ],
            "Muscle Gain": [
                {"exercise": "Push-ups", "sets": 4, "reps": 12, "rest": "60s"},
                {"exercise": "Squats", "sets": 4, "reps": 10, "rest": "60s"},
                {"exercise": "Plank", "sets": 3, "reps": 1, "rest": "45s", "duration": "60s"}
            ],
            "Endurance": [
                {"exercise": "High Knees", "sets": 4, "reps": 30, "rest": "15s"},
                {"exercise": "Mountain Climbers", "sets": 4, "reps": 20, "rest": "15s"},
                {"exercise": "Jumping Jacks", "sets": 4, "reps": 30, "rest": "15s"}
            ]
        }

    def get_recommendation(self, fitness_goal):
        return self.recommendations.get(fitness_goal, self.recommendations["Endurance"])

    def get_met_value(self, exercise_name):
        # Metabolic Equivalent of Task values
        met_values = {
            "Push-ups": 8.0,
            "Squats": 5.0,
            "Lunges": 6.0,
            "Plank": 3.0,
            "Jumping Jacks": 8.0,
            "Casual": 3.5
        }
        return met_values.get(exercise_name, 3.5)

    def estimate_calories(self, exercise_name, duration_min, weight_kg):
        met = self.get_met_value(exercise_name)
        # Formula: Calories = MET * weight_kg * (duration_min / 60)
        calories = met * weight_kg * (duration_min / 60)
        return round(calories, 2)
