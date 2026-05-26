from flask import Flask, render_template, Response, jsonify, request
import face_recognition
import cv2
import os
import numpy as np
from datetime import datetime
import threading
import json
import base64

app = Flask(__name__)

# -----------------------------------
# Configuration
# -----------------------------------

KNOWN_FACES_DIR = "known_students"
EVIDENCE_DIR = "evidence"
os.makedirs(EVIDENCE_DIR, exist_ok=True)
os.makedirs(KNOWN_FACES_DIR, exist_ok=True)

# -----------------------------------
# Global State
# -----------------------------------

known_face_encodings = []
known_face_names = []
monitoring_active = False
video_capture = None
lock = threading.Lock()

session_stats = {
    "verified_count": 0,
    "unknown_count": 0,
    "alerts": [],
    "start_time": None,
    "current_faces": []
}

# -----------------------------------
# Load Known Faces
# -----------------------------------

def load_known_faces():
    global known_face_encodings, known_face_names
    known_face_encodings = []
    known_face_names = []

    if not os.path.exists(KNOWN_FACES_DIR):
        return 0

    for filename in os.listdir(KNOWN_FACES_DIR):
        if filename.lower().endswith((".jpg", ".jpeg", ".png")):
            path = os.path.join(KNOWN_FACES_DIR, filename)
            image = face_recognition.load_image_file(path)
            encodings = face_recognition.face_encodings(image)
            if encodings:
                known_face_encodings.append(encodings[0])
                known_face_names.append(os.path.splitext(filename)[0])

    return len(known_face_names)


# -----------------------------------
# Frame Generator for Live Stream
# -----------------------------------

def generate_frames():
    global video_capture, monitoring_active, session_stats

    while monitoring_active:
        with lock:
            if video_capture is None or not video_capture.isOpened():
                break
            ret, frame = video_capture.read()

        if not ret:
            break

        small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
        rgb_small = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

        face_locations = face_recognition.face_locations(rgb_small)
        face_encodings_list = face_recognition.face_encodings(rgb_small, face_locations)

        current_faces = []

        for face_encoding, (top, right, bottom, left) in zip(face_encodings_list, face_locations):
            name = "Unknown"

            if known_face_encodings:
                matches = face_recognition.compare_faces(
                    known_face_encodings, face_encoding, tolerance=0.5
                )
                distances = face_recognition.face_distance(known_face_encodings, face_encoding)

                if len(distances) > 0:
                    best_idx = np.argmin(distances)
                    if matches[best_idx]:
                        name = known_face_names[best_idx]

            top *= 4; right *= 4; bottom *= 4; left *= 4

            if name != "Unknown":
                color = (0, 230, 130)
                label = f"Verified: {name}"
                session_stats["verified_count"] += 1
            else:
                color = (0, 60, 255)
                label = "UNKNOWN DETECTED"
                session_stats["unknown_count"] += 1

                # Save evidence
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
                ev_path = os.path.join(EVIDENCE_DIR, f"unknown_{timestamp}.jpg")
                cv2.imwrite(ev_path, frame)

                alert = {
                    "time": datetime.now().strftime("%H:%M:%S"),
                    "image": f"evidence/unknown_{timestamp}.jpg"
                }
                session_stats["alerts"].insert(0, alert)
                session_stats["alerts"] = session_stats["alerts"][:20]

            cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
            cv2.rectangle(frame, (left, bottom - 32), (right, bottom), color, cv2.FILLED)
            cv2.putText(frame, label, (left + 6, bottom - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

            current_faces.append(name)

        session_stats["current_faces"] = current_faces

        _, buffer = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
        frame_bytes = buffer.tobytes()

        yield (b"--frame\r\n"
               b"Content-Type: image/jpeg\r\n\r\n" + frame_bytes + b"\r\n")


# -----------------------------------
# Routes
# -----------------------------------

@app.route("/")
def index():
    load_known_faces()
    return render_template("index.html", student_count=len(known_face_names))


@app.route("/video_feed")
def video_feed():
    return Response(generate_frames(),
                    mimetype="multipart/x-mixed-replace; boundary=frame")


@app.route("/api/start", methods=["POST"])
def start_monitoring():
    global video_capture, monitoring_active, session_stats

    if monitoring_active:
        return jsonify({"status": "already_running"})

    count = load_known_faces()
    video_capture = cv2.VideoCapture(0)

    if not video_capture.isOpened():
        return jsonify({"status": "error", "message": "Camera not accessible"}), 500

    monitoring_active = True
    session_stats = {
        "verified_count": 0,
        "unknown_count": 0,
        "alerts": [],
        "start_time": datetime.now().strftime("%H:%M:%S"),
        "current_faces": []
    }

    return jsonify({"status": "started", "students_loaded": count})


@app.route("/api/stop", methods=["POST"])
def stop_monitoring():
    global video_capture, monitoring_active

    monitoring_active = False

    with lock:
        if video_capture:
            video_capture.release()
            video_capture = None

    return jsonify({"status": "stopped"})


@app.route("/api/stats")
def get_stats():
    return jsonify(session_stats)


@app.route("/api/students")
def list_students():
    return jsonify({"students": known_face_names})


@app.route("/api/upload_student", methods=["POST"])
def upload_student():
    if "image" not in request.files or "name" not in request.form:
        return jsonify({"status": "error", "message": "Missing image or name"}), 400

    file = request.files["image"]
    name = request.form["name"].strip()

    if not name or not file:
        return jsonify({"status": "error", "message": "Invalid data"}), 400

    ext = os.path.splitext(file.filename)[1].lower()
    save_path = os.path.join(KNOWN_FACES_DIR, f"{name}{ext}")
    file.save(save_path)

    # Validate face exists
    image = face_recognition.load_image_file(save_path)
    encodings = face_recognition.face_encodings(image)

    if not encodings:
        os.remove(save_path)
        return jsonify({"status": "error", "message": "No face detected in image"}), 400

    load_known_faces()
    return jsonify({"status": "success", "name": name})


@app.route("/api/status")
def get_status():
    return jsonify({
        "monitoring": monitoring_active,
        "students_loaded": len(known_face_names),
        "current_faces": session_stats.get("current_faces", [])
    })


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")


if __name__ == "__main__":
    app.run(debug=True, threaded=True, host="0.0.0.0", port=5000)
