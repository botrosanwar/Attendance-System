import cv2
import os
import pickle
import face_recognition

from database import get_connection

folderPath = "Images"
pathList = [
    f for f in os.listdir(folderPath)
    if f.lower().endswith((".png", ".jpg", ".jpeg"))
]


imgList = []
imgPaths = []
studentIds = []

for path in pathList:

    img = cv2.imread(os.path.join(folderPath, path))

    if img is None:
        print(f"Cannot read {path}")
        continue

    imgList.append(img)
    imgPaths.append(path)
    
    student_id = os.path.splitext(path)[0]
    studentIds.append(student_id)


def findEncodings(images):

    encodeList = []

    for img in images:

        imgRGB = cv2.cvtColor(
            img,
            cv2.COLOR_BGR2RGB
        )

        encodings = face_recognition.face_encodings(imgRGB)

        if len(encodings) == 0:
            print("No face found in an image!")
            encodeList.append(None)
            continue

        encodeList.append(encodings[0])

    return encodeList


print("Encoding Started...")

encodeListKnown = findEncodings(imgList)

# Keep only images with valid encodings
validEncodings = []
validStudentIds = []

conn = get_connection()
cursor = conn.cursor()

for img, encoding, student_id, path in zip(imgList,encodeListKnown,studentIds,imgPaths):
    if encoding is None:
        continue

    validEncodings.append(encoding)
    validStudentIds.append(student_id)

    
    filePath = os.path.join(folderPath, path)

    with open(filePath, "rb") as f:
        imageBytes = f.read()

    conn = get_connection()

    with conn.cursor() as cursor:
        cursor.execute(
            """
            UPDATE Students
            SET image = %s
            WHERE student_id = %s
            """,
            (imageBytes, student_id)
        )

    conn.commit()
    if cursor.rowcount == 0:
        print(f"Student {student_id} not found!")

    else:
        print(f"{student_id} image saved in Database!")


conn.commit()
cursor.close()
conn.close()


encodeListKnownWithIds = [
    validEncodings,
    validStudentIds
]

with open("EncodeFile.p", "wb") as file:
    pickle.dump(encodeListKnownWithIds, file)

print("Encoding Complete!")
print("File Saved Successfully!")