import cv2
import os
import numpy as np

KNOWN_DIR = "known_faces"
MODEL_PATH = "trained_model.yml"

LABEL_MAP = {
    "harshit": 1
}

face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)

recognizer = cv2.face.LBPHFaceRecognizer_create()

faces = []
labels = []

for person_name in os.listdir(KNOWN_DIR):
    person_path = os.path.join(KNOWN_DIR, person_name)

    if not os.path.isdir(person_path):
        continue

    label = LABEL_MAP.get(person_name.lower())

    if label is None:
        continue

    for file_name in os.listdir(person_path):
        img_path = os.path.join(person_path, file_name)

        img = cv2.imread(img_path)

        if img is None:
            continue

        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        detected_faces = face_cascade.detectMultiScale(gray)

        for (x, y, w, h) in detected_faces:
            face_roi = gray[y:y+h, x:x+w]
            face_roi = cv2.resize(face_roi, (200, 200))

            faces.append(face_roi)
            labels.append(label)

if len(faces) == 0:
    print("No faces found")
    exit()

recognizer.train(faces, np.array(labels))
recognizer.save(MODEL_PATH)

print("Training completed. Model saved as", MODEL_PATH)