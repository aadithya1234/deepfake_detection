import os
import cv2
import tensorflow as tf
import numpy as np
from tensorflow.keras.preprocessing.image import img_to_array
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Conv2D, LSTM, Dense, Flatten, TimeDistributed, BatchNormalization, MaxPooling2D, Dropout



# Load your trained model
model = tf.keras.models.load_model(r'C:\Users\mr\Downloads\deepfake_detection\deepfake_detection\my_model.keras')  # Replace with the actual path

def preprocess_frames(video_path, frame_size=(128, 128), max_frames=20):
        cap = cv2.VideoCapture(video_path)
        frames = []

        if not cap.isOpened():
            print(f"Error: Could not open video file {video_path}")
            return None

        while cap.isOpened() and len(frames) < max_frames:
            ret, frame = cap.read()
            if not ret:
                break
            frame = cv2.resize(frame, frame_size)
            frame = img_to_array(frame)
            frames.append(frame)

        cap.release()

        if len(frames) < max_frames:
            # Padding with zero frames if video is shorter than max_frames
            for _ in range(max_frames - len(frames)):
                frames.append(np.zeros((frame_size[0], frame_size[1], 3)))

        frames = np.array(frames)
        frames = frames / 255.0  # Normalize pixel values
        return frames
    # ... (same preprocessing code as before)

def predict_video(video_path, model, frame_size=(128, 128), max_frames=20):
        frames = preprocess_frames(video_path, frame_size, max_frames)
        if frames is None:
            return None
        frames = np.expand_dims(frames, axis=0)  # Ensure the input tensor has the correct shape
        predictions = model.predict(frames)
        avg_prediction = np.mean(predictions)
        return avg_prediction > 0.5  # Return a boolean indicating whether it's a deepfake

def predict_deepfake(video_path):
        # Example usage
    # video_path = r'C:\Users\PREMIUM\Downloads\archive (4)-20240902T150818Z-001\archive (4)\FF++\real\03__podium_speech_happy'
    is_deepfake = predict_video(video_path, model)
    if is_deepfake:
        print("The video is a deepfake.")
    else:
        print("The video is not a deepfake.")
    return is_deepfake