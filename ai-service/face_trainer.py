"""
face_trainer.py
---------------
Trains an OpenCV LBPH face recognizer on the student dataset.
Saves the trained model to models/trained_model.yml
Also saves a label mapping to models/labels.json
"""

import cv2
import os
import json
import numpy as np
from PIL import Image

DATASET_DIR = os.path.join(os.path.dirname(__file__), "dataset")
MODEL_DIR = os.path.join(os.path.dirname(__file__), "models")
MODEL_PATH = os.path.join(MODEL_DIR, "trained_model.yml")
LABELS_PATH = os.path.join(MODEL_DIR, "labels.json")


def get_images_and_labels(dataset_dir: str):
    """
    Reads all student face images from dataset directory.
    Directory structure: dataset/student_<numericId>/face_*.jpg
    Returns (faces_list, labels_list)
    """
    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    )

    faces = []
    labels = []
    label_map = {}  # numeric_student_id -> numeric_student_id (direct mapping)

    if not os.path.exists(dataset_dir):
        raise FileNotFoundError(f"Dataset directory not found: {dataset_dir}")

    student_dirs = [
        d for d in os.listdir(dataset_dir)
        if os.path.isdir(os.path.join(dataset_dir, d)) and d.startswith("student_")
    ]

    if not student_dirs:
        raise ValueError("No student dataset folders found. Please capture face samples first.")

    for student_dir in student_dirs:
        try:
            student_id = int(student_dir.replace("student_", ""))
        except ValueError:
            print(f"⚠️  Skipping invalid folder: {student_dir}")
            continue

        label_map[student_id] = student_id
        folder_path = os.path.join(dataset_dir, student_dir)
        image_files = [
            f for f in os.listdir(folder_path)
            if f.lower().endswith((".jpg", ".jpeg", ".png"))
        ]

        print(f"📂 Processing student_{student_id}: {len(image_files)} images")

        for img_file in image_files:
            img_path = os.path.join(folder_path, img_file)
            try:
                pil_img = Image.open(img_path).convert("L")  # grayscale
                img_array = np.array(pil_img, dtype=np.uint8)

                # Detect faces in the image
                detected = face_cascade.detectMultiScale(
                    img_array, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30)
                )

                for (x, y, w, h) in detected:
                    face_roi = img_array[y:y + h, x:x + w]
                    face_roi = cv2.resize(face_roi, (200, 200))
                    faces.append(face_roi)
                    labels.append(student_id)

                # If no face detected, try using the whole image
                if len(detected) == 0:
                    resized = cv2.resize(img_array, (200, 200))
                    faces.append(resized)
                    labels.append(student_id)

            except Exception as e:
                print(f"⚠️  Error processing {img_path}: {e}")
                continue

    return faces, labels, label_map


def train_model():
    """Train LBPH model and save to disk."""
    os.makedirs(MODEL_DIR, exist_ok=True)

    print("🔄 Loading face dataset...")
    faces, labels, label_map = get_images_and_labels(DATASET_DIR)

    if not faces:
        raise ValueError("No faces found in dataset. Capture more face samples.")

    print(f"✅ Found {len(faces)} face samples for {len(set(labels))} students")
    print("🧠 Training LBPH model...")

    recognizer = cv2.face.LBPHFaceRecognizer_create(
        radius=1, neighbors=8, grid_x=8, grid_y=8, threshold=100.0
    )
    recognizer.train(faces, np.array(labels))
    recognizer.save(MODEL_PATH)

    # Save label map as JSON
    with open(LABELS_PATH, "w") as f:
        json.dump({str(k): v for k, v in label_map.items()}, f, indent=2)

    print(f"💾 Model saved to {MODEL_PATH}")
    print(f"💾 Labels saved to {LABELS_PATH}")
    return len(faces), len(set(labels))


if __name__ == "__main__":
    try:
        total_faces, total_students = train_model()
        print(f"\n✅ Training complete! {total_faces} faces, {total_students} students")
    except Exception as e:
        print(f"❌ Training failed: {e}")
