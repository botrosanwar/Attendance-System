from database import get_connection

data = {
    1001: {
        "name": "S1",
        "major": "AI",
        "starting_year": 2026,
        "total_attendance": 6,
        "standing": "G",
        "year": 4,
        "last_attendance_time": "2026-12-10 14:25:00"
    },

    1002: {
        "name": "S2",
        "major": "Data Science",
        "starting_year": 2026,
        "total_attendance": 8,
        "standing": "VG",
        "year": 3,
        "last_attendance_time": "2026-04-08 08:25:00"
    },

    1003: {
        "name": "S3",
        "major": "AI",
        "starting_year": 2026,
        "total_attendance": 1,
        "standing": "VG",
        "year": 1,
        "last_attendance_time": "2026-04-11 12:44:30"
    },

    1004: {
        "name": "S4",
        "major": "AI",
        "starting_year": 2026,
        "total_attendance": 10,
        "standing": "VG",
        "year": 4,
        "last_attendance_time": "2026-04-11 12:44:30"
    },

    1005: {
        "name": "S5",
        "major": "AI",
        "starting_year": 2026,
        "total_attendance": 8,
        "standing": "VG",
        "year": 4,
        "last_attendance_time": "2026-04-11 12:44:30"
    },

    1006: {
        "name": "S6",
        "major": "AI",
        "starting_year": 2026,
        "total_attendance": 20,
        "standing": "VG",
        "year": 4,
        "last_attendance_time": "2026-04-11 12:44:30"
    }
}

conn = get_connection()

with conn.cursor() as cursor:
    for student_id, student in data.items():
        cursor.execute(
            """
            INSERT INTO Students (
                student_id,
                name,
                major,
                starting_year,
                total_attendance,
                standing,
                year,
                last_attendance_time
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (student_id) DO NOTHING
            """,
            (
                student_id,
                student["name"],
                student["major"],
                student["starting_year"],
                student["total_attendance"],
                student["standing"],
                student["year"],
                student["last_attendance_time"],
            ),
        )

conn.commit()

cursor.close()
conn.close()

print("All Students Added Successfully!")