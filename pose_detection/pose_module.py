import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import numpy as np
import os

class PoseDetector:
    def __init__(self, mode=False, up_body=False, smooth=True, detection_con=0.5, track_con=0.5):
        # Get the model path
        model_path = os.path.join(os.path.dirname(__file__), '..', 'models', 'pose_landmarker_lite.task')
        model_path = os.path.abspath(model_path)
        
        # Create PoseLandmarker options
        base_options = python.BaseOptions(model_asset_path=model_path)
        options = vision.PoseLandmarkerOptions(
            base_options=base_options,
            running_mode=vision.RunningMode.IMAGE,
            min_pose_detection_confidence=detection_con,
            min_tracking_confidence=track_con
        )
        self.pose = vision.PoseLandmarker.create_from_options(options)
        self.results = None
        self.frame_count = 0

    def find_pose(self, img, draw=True):
        # Convert to RGB and create MediaPipe Image
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=img_rgb)
        
        # Detect pose
        self.results = self.pose.detect(mp_image)
        
        # Draw landmarks if requested
        if draw and self.results.pose_landmarks:
            for pose_landmarks in self.results.pose_landmarks:
                # Draw landmarks
                for landmark in pose_landmarks:
                    h, w, c = img.shape
                    cx, cy = int(landmark.x * w), int(landmark.y * h)
                    cv2.circle(img, (cx, cy), 3, (0, 255, 0), cv2.FILLED)
                    
                # Draw connections
                connections = vision.PoseLandmarksConnections.POSE_LANDMARKS
                for connection in connections:
                    start_idx = connection.start
                    end_idx = connection.end
                    if start_idx < len(pose_landmarks) and end_idx < len(pose_landmarks):
                        h, w, c = img.shape
                        start = pose_landmarks[start_idx]
                        end = pose_landmarks[end_idx]
                        start_point = (int(start.x * w), int(start.y * h))
                        end_point = (int(end.x * w), int(end.y * h))
                        cv2.line(img, start_point, end_point, (255, 255, 255), 2)
        
        return img

    def find_position(self, img, draw=True):
        lm_list = []
        if self.results and self.results.pose_landmarks:
            # Get the first pose (assuming single person)
            pose_landmarks = self.results.pose_landmarks[0]
            for id, lm in enumerate(pose_landmarks):
                h, w, c = img.shape
                cx, cy = int(lm.x * w), int(lm.y * h)
                # z and visibility are also available
                lm_list.append([id, cx, cy, lm.z, lm.visibility])
                if draw:
                    cv2.circle(img, (cx, cy), 5, (255, 0, 0), cv2.FILLED)
        return lm_list
