
# Face Recognition Attendance System

A Python application that recognizes students through a webcam and records their attendance in a PostgreSQL database.

## Features

- Real-time face recognition from a webcam
- Shows the student's photo and details on screen
- Records attendance once per day for each student

## Tech Stack

Python, OpenCV, face_recognition, cvzone, NumPy, PostgreSQL (psycopg)

## Project Structure

- `AddStudentData.py`: adds sample students to the database
- `EncodeGenerator.py`: creates face encodings and saves photos to the database
- `main.py`: runs the attendance system
- `database.py`: database connection
- `schema.sql`: database tables 

## Setup

1. Clone the project:
   ```
   git clone https://github.com/botrosanwar/attendance-system.git
   cd attendance-system
   ```
2. Install the libraries:
   ```
   pip install -r requirements.txt
   ```
3. Create the database:
   ```
   createdb -U postgres attendance
   psql -U postgres -d attendance -f schema.sql
   ```
4. Copy `.env.example` to `.env` and enter your database details.
5. Add the sample students:
   ```
   python AddStudentData.py
   ```
6. Add student photos to `Images`, named by student ID (for example `1001.png`).
7. Generate the face encodings:
   ```
   python EncodeGenerator.py
   ```
8. Start the system, and press `q` to quit:
   ```
   python main.py
   ```

## Requirements

Python `3.13.9`, PostgreSQL 18 and a webcam.

## Privacy

Student photos, face encodings and passwords are not included in this repository.
