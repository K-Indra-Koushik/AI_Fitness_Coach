from pose_detection.utils import calculate_angle

class ExerciseClassifier:
    def __init__(self):
        self.counter = 0
        self.stage = None # 'up' or 'down'
        self.feedback = ""

    def process_squat(self, lm_list):
        # Landmarks for Squat: Hip (24), Knee (26), Ankle (28)
        # Using left side as example
        if len(lm_list) > 28:
            hip = [lm_list[24][1], lm_list[24][2]]
            knee = [lm_list[26][1], lm_list[26][2]]
            ankle = [lm_list[28][1], lm_list[28][2]]

            angle = calculate_angle(hip, knee, ankle)

            # Squat logic
            if angle > 160:
                if self.stage == 'down':
                    self.counter += 1
                self.stage = "up"
            if angle < 90:
                self.stage = "down"

            # Posture Correction
            self.feedback = ""
            if self.stage == 'down' and angle > 110:
                self.feedback = "Go deeper into your squat!"
            elif self.stage == 'up' and angle < 140:
                self.feedback = "Stand up straight!"

            return self.counter, self.stage, self.feedback
        return self.counter, self.stage, self.feedback

    def process_pushup(self, lm_list):
        # Landmarks for Pushup: Shoulder (12), Elbow (14), Wrist (16)
        if len(lm_list) > 16:
            shoulder = [lm_list[12][1], lm_list[12][2]]
            elbow = [lm_list[14][1], lm_list[14][2]]
            wrist = [lm_list[16][1], lm_list[16][2]]

            angle = calculate_angle(shoulder, elbow, wrist)

            if angle > 160:
                if self.stage == 'down':
                    self.counter += 1
                self.stage = "up"
            if angle < 70:
                self.stage = "down"

            # Posture Correction
            self.feedback = ""
            if self.stage == 'down' and angle > 90:
                self.feedback = "Lower your chest more!"
            
            return self.counter, self.stage, self.feedback
        return self.counter, self.stage, self.feedback

    def reset(self):
        self.counter = 0
        self.stage = None
        self.feedback = ""
