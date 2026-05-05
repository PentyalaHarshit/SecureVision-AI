import cv2
import os

PERSON_NAME = "# Enter the name here"
SAVE_DIR = os.path.join("known_faces", PERSON_NAME)

os.makedirs(SAVE_DIR, exist_ok=True)

face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)

cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("Camera not found")
    exit()

count = len(os.listdir(SAVE_DIR))

print("Camera started")
print("Press C to capture face")
print("Press Q to quit")

while True:
    ret, frame = cap.read()

    if not ret:
        print("Camera frame not received")
        break

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    faces = face_cascade.detectMultiScale(
        gray,
        scaleFactor=1.1,
        minNeighbors=5,
        minSize=(80, 80)
    )

    for (x, y, w, h) in faces:
        cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)

        cv2.putText(
            frame,
            "Face Detected - Press C",
            (x, y - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 0),
            2
        )

    cv2.imshow("Capture Face", frame)

    key = cv2.waitKey(1) & 0xFF

    if key == ord("c"):
        if len(faces) == 0:
            print("No face detected. Try again.")
        else:
            x, y, w, h = faces[0]

            face_img = gray[y:y+h, x:x+w]
            face_img = cv2.resize(face_img, (200, 200))

            count += 1
            file_path = os.path.join(SAVE_DIR, f"{count}.jpg")

            cv2.imwrite(file_path, face_img)

            print("Saved:", file_path)

    elif key == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()