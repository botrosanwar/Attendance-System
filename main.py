import os
import pickle
from datetime import datetime

import cv2
import cvzone
import face_recognition
import numpy as np

from database import get_connection

with open("EncodeFile.p", "rb") as file:
    encodeListKnown, studentIds = pickle.load(file)


def getStudentData(student_id):
    conn = get_connection()
    with conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    name,
                    major,
                    starting_year,
                    total_attendance,
                    standing,
                    year,
                    last_attendance_time,
                    image
                FROM Students
                WHERE student_id = %s
                """,
                (student_id,),
            )
            row = cursor.fetchone()

    conn.close()

    if row is None:
        return None, None

    studentInfo = {
        "name": row[0],
        "major": row[1],
        "starting_year": row[2],
        "total_attendance": row[3],
        "standing": row[4],
        "year": row[5],
        "last_attendance_time": row[6],
    }

    imgStudent = None
    if row[7] is not None:
        array = np.frombuffer(bytes(row[7]), dtype=np.uint8)
        imgStudent = cv2.imdecode(array, cv2.IMREAD_COLOR)

    return studentInfo, imgStudent


def updateAttendance(student_id, studentInfo):
    now = datetime.now()
    conn = get_connection()

    try:
        with conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    UPDATE Students
                    SET
                        total_attendance = COALESCE(total_attendance, 0) + 1,
                        last_attendance_time = %s
                    WHERE student_id = %s
                      AND (
                          last_attendance_time IS NULL
                          OR CAST(last_attendance_time AS DATE) < CAST(%s AS DATE)
                      )
                    """,
                    (now, student_id, now),
                )
                print(
                    f"[DEBUG] ID={student_id!r} | prev_last={studentInfo.get('last_attendance_time')} | Students rowcount={cursor.rowcount}"
                )

                if cursor.rowcount == 1:
                    cursor.execute(
                        """
                        INSERT INTO Attendance (
                            student_id,
                            attendance_time
                        )
                        VALUES (%s, %s)
                        """,
                        (student_id, now),
                    )
                    print(f"[DEBUG] Inserted into Attendance at {now}")
                    current_total = studentInfo.get("total_attendance") or 0
                    studentInfo["total_attendance"] = current_total + 1
                    studentInfo["last_attendance_time"] = now
                    return True
        return False
    except Exception as exc:
        print(f"[ERROR] updateAttendance failed: {type(exc).__name__}: {exc}")
        return False
    finally:
        conn.close()


imgBackground = cv2.imread("Resources/background.png")

folderModePath = "Resources/Modes"
modeFiles = [
    "1.png",  # Active
    "2.png",  # ID + Major
    "3.png",  # Marked
    "4.png",  # Already Marked
]
imgModeList = []
for fileName in modeFiles:
    path = os.path.join(folderModePath, fileName)
    img = cv2.imread(path)
    imgModeList.append(img)

cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

modeType = 0
counter = 0
student_id = None
studentInfo = None
imgStudent = None
frame_count = 0
cachedFaceLocations = []
cachedEncodings = []

try:
    while True:
        success, img = cap.read()
        if not success:
            print("Cannot read camera frame!")
            break

        frame_count += 1
        if frame_count % 5 == 0 and counter == 0:
            imgS = cv2.resize(img, (0, 0), fx=0.25, fy=0.25)
            imgS = cv2.cvtColor(imgS, cv2.COLOR_BGR2RGB)
            cachedFaceLocations = face_recognition.face_locations(
                imgS, number_of_times_to_upsample=0, model="hog"
            )
            cachedEncodings = face_recognition.face_encodings(imgS, cachedFaceLocations)

        faceCurFrame = cachedFaceLocations
        encodeCurFrame = cachedEncodings

        imgBackground[162:642, 55:695] = img
        imgBackground[44:677, 808:1222] = imgModeList[modeType]

        if faceCurFrame and counter == 0:
            for encodeFace, faceLoc in zip(encodeCurFrame, faceCurFrame):
                matches = face_recognition.compare_faces(encodeListKnown, encodeFace)
                faceDis = face_recognition.face_distance(encodeListKnown, encodeFace)
                matchIndex = int(np.argmin(faceDis))
                if matches[matchIndex]:
                    print("Known Face Detected")
                    y1, x2, y2, x1 = faceLoc
                    y1, x2, y2, x1 = (y1 * 4, x2 * 4, y2 * 4, x1 * 4)
                    bbox = (55 + x1, 162 + y1, x2 - x1, y2 - y1)
                    imgBackground = cvzone.cornerRect(imgBackground, bbox, rt=0)
                    student_id = studentIds[matchIndex]

                    counter = 1
                    modeType = 1
                    break

        if counter == 1:
            studentInfo, imgStudent = getStudentData(student_id)
            if studentInfo is None:
                counter = 0
                modeType = 0
                student_id = None
                imgStudent = None
                cachedFaceLocations = []
                cachedEncodings = []
            else:
                updated = updateAttendance(student_id, studentInfo)
                if updated:
                    modeType = 1
                else:
                    modeType = 3

        if counter != 0:
            if counter <= 300 and modeType != 3:
                cv2.putText(
                    imgBackground,
                    str(studentInfo["total_attendance"]),
                    (861, 125),
                    cv2.FONT_HERSHEY_COMPLEX,
                    1,
                    (255, 255, 255),
                    1,
                )
                cv2.putText(
                    imgBackground,
                    str(studentInfo["major"]),
                    (1006, 550),
                    cv2.FONT_HERSHEY_COMPLEX,
                    0.5,
                    (255, 255, 255),
                    1,
                )
                cv2.putText(
                    imgBackground,
                    str(student_id),
                    (1006, 493),
                    cv2.FONT_HERSHEY_COMPLEX,
                    0.5,
                    (255, 255, 255),
                    1,
                )
                cv2.putText(
                    imgBackground,
                    str(studentInfo["standing"]),
                    (910, 625),
                    cv2.FONT_HERSHEY_COMPLEX,
                    0.6,
                    (100, 100, 100),
                    1,
                )
                cv2.putText(
                    imgBackground,
                    str(studentInfo["year"]),
                    (1025, 625),
                    cv2.FONT_HERSHEY_COMPLEX,
                    0.6,
                    (100, 100, 100),
                    1,
                )
                cv2.putText(
                    imgBackground,
                    str(studentInfo["starting_year"]),
                    (1125, 625),
                    cv2.FONT_HERSHEY_COMPLEX,
                    0.6,
                    (100, 100, 100),
                    1,
                )
                if modeType == 1 and imgStudent is not None:
                    imgBackground[175 : 175 + 216, 909 : 909 + 216] = cv2.resize(
                        imgStudent, (216, 216)
                    )
            if 300 < counter < 500 and modeType != 3:
                modeType = 2
                imgBackground[44:677, 808:1222] = imgModeList[modeType]

            counter += 1
            if counter >= 500:
                counter = 0
                modeType = 0
                studentInfo = None
                imgStudent = None
                student_id = None
                cachedFaceLocations = []
                cachedEncodings = []
                imgBackground[44:677, 808:1222] = imgModeList[modeType]

        cv2.imshow("Student Attendance", imgBackground)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break
finally:
    cap.release()
    cv2.destroyAllWindows()