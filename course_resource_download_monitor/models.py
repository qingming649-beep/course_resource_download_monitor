from datetime import datetime
from database import get_db


def add_course(course_name, department=None):
    with get_db() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO courses (course_name, department) VALUES (?, ?)",
                (course_name, department)
            )
            conn.commit()
            return cursor.lastrowid
        except sqlite3.IntegrityError:
            cursor.execute(
                "SELECT id FROM courses WHERE course_name = ?",
                (course_name,)
            )
            return cursor.fetchone()['id']


def add_teacher(teacher_name, department=None):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO teachers (teacher_name, department) VALUES (?, ?)",
            (teacher_name, department)
        )
        conn.commit()
        return cursor.lastrowid


def add_student(student_name, student_id, class_name=None):
    with get_db() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO students (student_name, student_id, class_name) VALUES (?, ?, ?)",
                (student_name, student_id, class_name)
            )
            conn.commit()
            return cursor.lastrowid
        except sqlite3.IntegrityError:
            cursor.execute(
                "SELECT id FROM students WHERE student_id = ?",
                (student_id,)
            )
            return cursor.fetchone()['id']


def add_resource(resource_name, course_id, teacher_id, file_type, file_size, upload_time=None):
    with get_db() as conn:
        cursor = conn.cursor()
        if upload_time:
            cursor.execute(
                "INSERT INTO resources (resource_name, course_id, teacher_id, file_type, file_size, upload_time) VALUES (?, ?, ?, ?, ?, ?)",
                (resource_name, course_id, teacher_id, file_type, file_size, upload_time)
            )
        else:
            cursor.execute(
                "INSERT INTO resources (resource_name, course_id, teacher_id, file_type, file_size) VALUES (?, ?, ?, ?, ?)",
                (resource_name, course_id, teacher_id, file_type, file_size)
            )
        conn.commit()
        return cursor.lastrowid


def add_download(resource_id, student_id, download_time=None, ip_address=None):
    with get_db() as conn:
        cursor = conn.cursor()
        if download_time:
            cursor.execute(
                "INSERT INTO download_logs (resource_id, student_id, download_time, ip_address) VALUES (?, ?, ?, ?)",
                (resource_id, student_id, download_time, ip_address)
            )
        else:
            cursor.execute(
                "INSERT INTO download_logs (resource_id, student_id, ip_address) VALUES (?, ?, ?)",
                (resource_id, student_id, ip_address)
            )
        conn.commit()
        return cursor.lastrowid


def get_all_downloads():
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT 
                dl.id,
                r.resource_name,
                c.course_name,
                t.teacher_name,
                s.student_name,
                s.student_id,
                dl.download_time,
                r.file_type,
                r.file_size,
                dl.ip_address
            FROM download_logs dl
            JOIN resources r ON dl.resource_id = r.id
            JOIN courses c ON r.course_id = c.id
            JOIN teachers t ON r.teacher_id = t.id
            JOIN students s ON dl.student_id = s.id
            ORDER BY dl.download_time DESC
        ''')
        return [dict(row) for row in cursor.fetchall()]


import sqlite3
