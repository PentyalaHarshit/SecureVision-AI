from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import sqlite3
import os
import base64
import tempfile

from deepface import DeepFace

from database import init_db, get_events, get_stats, DB_PATH
from rag_service import ask_logs
from crew_security import run_security_crew


app = FastAPI(title="AI Smart Surveillance Platform")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

init_db()


@app.get("/")
def home():
    return {"message": "AI Smart Surveillance Backend is running"}


@app.get("/events")
def events():
    return get_events(50)


@app.get("/stats")
def stats():
    return get_stats()


@app.post("/rag/ask")
def ask(payload: dict):
    question = payload.get("question", "")
    answer = ask_logs(question)
    return {"answer": answer}


@app.post("/crew/ask")
def crew_ask(payload: dict):
    question = payload.get("question", "")
    answer = run_security_crew(question)
    return {"answer": answer}


@app.delete("/events/clear")
def clear_events():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("DELETE FROM events")
    conn.commit()
    conn.close()
    return {"message": "All events deleted"}


@app.get("/debug")
def debug():
    return {
        "db_path": DB_PATH,
        "db_exists": os.path.exists(DB_PATH),
        "event_count": len(get_events(1000)),
        "latest_events": get_events(5)
    }


def image_to_base64(file_bytes):
    return base64.b64encode(file_bytes).decode("utf-8")


@app.post("/image/match")
async def match_images(
    actual_image: UploadFile = File(...),
    ordinary_image: UploadFile = File(...)
):
    actual_path = None
    ordinary_path = None

    try:
        actual_bytes = await actual_image.read()
        ordinary_bytes = await ordinary_image.read()

        with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as f1:
            f1.write(actual_bytes)
            actual_path = f1.name

        with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as f2:
            f2.write(ordinary_bytes)
            ordinary_path = f2.name

        result = DeepFace.verify(
            img1_path=actual_path,
            img2_path=ordinary_path,
            model_name="Facenet",
            detector_backend="opencv",
            enforce_detection=False
        )

        matched = result.get("verified", False)
        distance = float(result.get("distance", 1.0))
        threshold = float(result.get("threshold", 0.4))

        confidence_percent = max(0, min(100, (1 - distance) * 100))

        explanation = (
            "Both images appear to be the same person."
            if matched
            else "Images do not confidently match. Try clearer, closer, front-facing face images."
        )

        return {
            "result": "Matched" if matched else "Unmatched",
            "confidence_percent": round(confidence_percent, 2),
            "distance": round(distance, 4),
            "threshold": round(threshold, 4),
            "explanation": explanation,
            "actual_image": image_to_base64(actual_bytes),
            "ordinary_image": image_to_base64(ordinary_bytes)
        }

    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"error": str(e)}
        )

    finally:
        if actual_path and os.path.exists(actual_path):
            os.remove(actual_path)

        if ordinary_path and os.path.exists(ordinary_path):
            os.remove(ordinary_path)