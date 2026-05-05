import cv2
import time
import os
from ultralytics import YOLO

from database import init_db, save_event

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "trained_model.yml")

LABEL_NAMES = {
    1: "enter the name here"
}

SAVE_GAP_SECONDS = 60
last_saved = {}

SUSPICIOUS_OBJECTS = {
    "knife",
    "scissors",
    "baseball bat"
}

CARRYING_OBJECTS = {
    "backpack",
    "handbag",
    "suitcase",
    "cell phone",
    "bottle",
    "umbrella"
}


def should_save(key):
    now = time.time()

    if key not in last_saved:
        last_saved[key] = now
        return True

    if now - last_saved[key] >= SAVE_GAP_SECONDS:
        last_saved[key] = now
        return True

    return False


def start_camera():
    init_db()

    yolo = YOLO("yolov8n.pt")

    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    )

    recognizer = None

    if os.path.exists(MODEL_PATH):
        recognizer = cv2.face.LBPHFaceRecognizer_create()
        recognizer.read(MODEL_PATH)
        print("Face model loaded.")
    else:
        print("trained_model.yml not found. Face recognition disabled.")

    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("Camera not found.")
        return

    print("Camera started. Press Q to quit.")

    while True:
        ret, frame = cap.read()

        if not ret:
            break

        person = "No Person"
        person_status = "No Face"

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        faces = face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(80, 80)
        )

        for (x, y, w, h) in faces:
            color = (0, 0, 255)

            if recognizer:
                face_roi = gray[y:y+h, x:x+w]
                face_roi = cv2.resize(face_roi, (200, 200))

                label, confidence = recognizer.predict(face_roi)

                if confidence < 70:
                    person = LABEL_NAMES.get(label, "enter the name here")
                    person_status = "Authorized"
                    color = (0, 255, 0)
                else:
                    person = "Unknown Person"
                    person_status = "Unauthorized"
                    color = (0, 0, 255)
            else:
                confidence = 0.0
                person = "Unknown Person"
                person_status = "Unauthorized"

            if should_save(f"face_{person}_{person_status}"):
                save_event(
                    person=person,
                    event_type=person_status,
                    object_name="face",
                    confidence=float(confidence),
                    description=f"{person} detected. Security status: {person_status}"
                )
                print("[FACE SAVED]", person, person_status)

            cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)

            cv2.putText(
                frame,
                f"{person} - {person_status}",
                (x, y - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                color,
                2
            )

        results = yolo(frame, verbose=False)

        for result in results:
            for box in result.boxes:
                cls_id = int(box.cls[0])
                name = yolo.names[cls_id]
                conf = float(box.conf[0])

                if name == "knife" and conf < 0.80:
                    continue

                if name == "scissors" and conf < 0.70:
                    continue

                if conf < 0.50:
                    continue

                x1, y1, x2, y2 = map(int, box.xyxy[0])

                if name == "knife":
                    event_type = "Possible Suspicious Object"
                    color = (0, 0, 255)

                elif name in SUSPICIOUS_OBJECTS:
                    event_type = "Suspicious Object"
                    color = (0, 0, 255)

                elif name in CARRYING_OBJECTS:
                    event_type = "Carrying Object"
                    color = (0, 255, 255)

                else:
                    event_type = "Normal Object"
                    color = (255, 255, 255)

                description = f"{person} detected with object: {name}. Status: {event_type}"

                if person == "Unknown Person" and event_type in [
                    "Suspicious Object",
                    "Possible Suspicious Object"
                ]:
                    event_type = "CRITICAL ALERT"
                    description = f"CRITICAL: Unknown person carrying {name}"
                    color = (0, 0, 255)

                if event_type != "Normal Object" and should_save(f"{person}_{name}_{event_type}"):
                    save_event(
                        person=person,
                        event_type=event_type,
                        object_name=name,
                        confidence=float(conf),
                        description=description
                    )
                    print("[OBJECT SAVED]", description)

                cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)

                cv2.putText(
                    frame,
                    f"{name} - {event_type}",
                    (x1, y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    color,
                    2
                )

        cv2.imshow("AI Surveillance Camera", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    start_camera()