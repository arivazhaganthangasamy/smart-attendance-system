# Smart Face Recognition Monitoring System

A real-time face recognition and monitoring system built using **Flask**, **OpenCV**, and **face_recognition**.  
The system verifies known students, detects unknown persons, stores evidence images, and provides a live monitoring dashboard.

---

## Features

- Real-time face detection and recognition
- Student face registration system
- Live webcam monitoring
- Unknown face alert system
- Automatic evidence image saving
- Dashboard with live statistics
- REST API support
- Multi-threaded video processing
- Easy student management

---

## Technologies Used

- Python 3
- Flask
- OpenCV
- face_recognition
- NumPy
- HTML/CSS/JavaScript

---

# Project Structure

```bash
project/
│
├── app.py
├── known_students/
│   ├── student1.jpg
│   ├── student2.jpg
│
├── evidence/
│   ├── unknown_20260526_101010.jpg
│
├── templates/
│   ├── index.html
│   ├── dashboard.html
│   ├── about.html
│
├── static/
│
└── README.md
```

---

# Installation

## 1. Clone the Repository

```bash
git clone https://github.com/yourusername/face-monitoring-system.git
cd face-monitoring-system
```

---

## 2. Create Virtual Environment

### Windows

```bash
python -m venv venv
venv\Scripts\activate
```

### Linux / Mac

```bash
python3 -m venv venv
source venv/bin/activate
```

---

## 3. Install Dependencies

```bash
pip install -r requirements.txt
```

Or manually install:

```bash
pip install flask opencv-python face_recognition numpy
```

---

# Running the Application

```bash
python app.py
```

Application runs at:

```bash
http://localhost:5000
```

---

# How It Works

## Step 1 — Add Known Students

Upload student images using the upload API or place images inside:

```bash
known_students/
```

Example:

```bash
john.jpg
```

Student name becomes:

```bash
john
```

---

## Step 2 — Start Monitoring

Start monitoring from the dashboard or API:

```http
POST /api/start
```

The webcam starts scanning faces in real time.

---

## Step 3 — Face Verification

### Known Face

- Label:
  
```bash
Verified: Student_Name
```

- Green bounding box displayed

### Unknown Face

- Label:

```bash
UNKNOWN DETECTED
```

- Red bounding box displayed
- Evidence image automatically saved

---

## Step 4 — Evidence Storage

Unknown face images are stored inside:

```bash
evidence/
```

Example:

```bash
unknown_20260526_101010.jpg
```

---

# API Endpoints

## Home Page

```http
GET /
```

Loads the main interface.

---

## Video Feed

```http
GET /video_feed
```

Returns live camera stream.

---

## Start Monitoring

```http
POST /api/start
```

### Response

```json
{
  "status": "started",
  "students_loaded": 5
}
```

---

## Stop Monitoring

```http
POST /api/stop
```

### Response

```json
{
  "status": "stopped"
}
```

---

## System Status

```http
GET /api/status
```

### Response

```json
{
  "monitoring": true,
  "students_loaded": 5,
  "current_faces": ["John"]
}
```

---

## Monitoring Statistics

```http
GET /api/stats
```

### Response

```json
{
  "verified_count": 20,
  "unknown_count": 2,
  "alerts": [],
  "start_time": "10:20:15"
}
```

---

## Upload Student

```http
POST /api/upload_student
```

### Form Data

| Key   | Type   |
|-------|--------|
| image | File   |
| name  | String |

---

## Student List

```http
GET /api/students
```

---

# Face Recognition Workflow

```text
Camera Feed
     ↓
Face Detection
     ↓
Face Encoding
     ↓
Compare with Known Faces
     ↓
Known? ─── Yes → Verified Student
     │
     No
     ↓
Save Evidence + Trigger Alert
```

---

# Security Features

- Unknown person detection
- Evidence image storage
- Real-time monitoring
- Session statistics tracking

---

# Future Improvements

- Email/SMS alert system
- Database integration
- Attendance management
- Multi-camera support
- Face mask detection
- Cloud deployment
- Admin authentication
- AI-based suspicious activity detection

---

# requirements.txt

```txt
flask
opencv-python
face_recognition
numpy
```

---

# Troubleshooting

## Webcam Not Working

- Check camera permissions
- Ensure no other application is using the webcam

---

## face_recognition Installation Error

Install CMake and dlib dependencies.

### Ubuntu

```bash
sudo apt-get install cmake
sudo apt-get install build-essential
```

### Windows

Install:
- Visual Studio Build Tools
- CMake

---

# License

This project is licensed under the MIT License.

---

# Author

Developed using:
- Flask
- OpenCV
- face_recognition
- Python

---

# Conclusion

This Smart Face Recognition Monitoring System provides a complete real-time surveillance and identity verification solution for classrooms, labs, offices, and secure environments using computer vision and AI-powered face recognition.