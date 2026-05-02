from collections import Counter, defaultdict
from datetime import datetime, timedelta
from database import get_db


def stats_by_course():
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT 
                c.id AS course_id,
                c.course_name,
                c.department,
                COUNT(DISTINCT dl.id) AS download_count,
                COUNT(DISTINCT s.id) AS unique_students,
                COUNT(DISTINCT r.id) AS resource_count,
                SUM(r.file_size) AS total_download_size
            FROM courses c
            LEFT JOIN resources r ON c.id = r.course_id
            LEFT JOIN download_logs dl ON r.id = dl.resource_id
            LEFT JOIN students s ON dl.student_id = s.id
            GROUP BY c.id, c.course_name, c.department
            ORDER BY download_count DESC
        ''')
        results = []
        for row in cursor.fetchall():
            results.append({
                'course_id': row['course_id'],
                'course_name': row['course_name'],
                'department': row['department'],
                'download_count': row['download_count'] or 0,
                'unique_students': row['unique_students'] or 0,
                'resource_count': row['resource_count'] or 0,
                'total_download_size': row['total_download_size'] or 0,
                'avg_download_per_student': round((row['download_count'] or 0) / (row['unique_students'] or 1), 2)
            })
        return results


def stats_resource_ranking(top_n=20):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT 
                r.id AS resource_id,
                r.resource_name,
                c.course_name,
                t.teacher_name,
                r.file_type,
                r.file_size,
                COUNT(dl.id) AS download_count,
                COUNT(DISTINCT s.id) AS unique_students
            FROM resources r
            JOIN courses c ON r.course_id = c.id
            JOIN teachers t ON r.teacher_id = t.id
            LEFT JOIN download_logs dl ON r.id = dl.resource_id
            LEFT JOIN students s ON dl.student_id = s.id
            GROUP BY r.id, r.resource_name, c.course_name, t.teacher_name, r.file_type, r.file_size
            ORDER BY download_count DESC
            LIMIT ?
        ''', (top_n,))
        return [dict(row) for row in cursor.fetchall()]


def stats_student_activity(top_n=20):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT 
                s.id AS student_id,
                s.student_name,
                s.student_id,
                s.class_name,
                COUNT(dl.id) AS download_count,
                COUNT(DISTINCT r.id) AS unique_resources,
                COUNT(DISTINCT c.id) AS unique_courses,
                MIN(dl.download_time) AS first_download,
                MAX(dl.download_time) AS last_download
            FROM students s
            LEFT JOIN download_logs dl ON s.id = dl.student_id
            LEFT JOIN resources r ON dl.resource_id = r.id
            LEFT JOIN courses c ON r.course_id = c.id
            GROUP BY s.id, s.student_name, s.student_id, s.class_name
            ORDER BY download_count DESC
            LIMIT ?
        ''', (top_n,))
        results = []
        for row in cursor.fetchall():
            if row['download_count'] == 0:
                continue
            results.append({
                'student_id': row['student_id'],
                'student_name': row['student_name'],
                'student_id_code': row['student_id'],
                'class_name': row['class_name'],
                'download_count': row['download_count'],
                'unique_resources': row['unique_resources'],
                'unique_courses': row['unique_courses'],
                'first_download': row['first_download'],
                'last_download': row['last_download'],
                'download_period_days': None
            })
            if row['first_download'] and row['last_download']:
                first = datetime.fromisoformat(row['first_download'].replace(' ', 'T'))
                last = datetime.fromisoformat(row['last_download'].replace(' ', 'T'))
                results[-1]['download_period_days'] = (last - first).days
        return results


def stats_by_file_type():
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT 
                r.file_type,
                COUNT(dl.id) AS download_count,
                COUNT(DISTINCT r.id) AS resource_count,
                SUM(r.file_size) AS total_size
            FROM resources r
            LEFT JOIN download_logs dl ON r.id = dl.resource_id
            GROUP BY r.file_type
            ORDER BY download_count DESC
        ''')
        return [dict(row) for row in cursor.fetchall()]


def stats_daily_trend(days=30):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT 
                date(dl.download_time) AS download_date,
                COUNT(dl.id) AS download_count,
                COUNT(DISTINCT s.id) AS student_count,
                COUNT(DISTINCT r.id) AS resource_count
            FROM download_logs dl
            LEFT JOIN students s ON dl.student_id = s.id
            LEFT JOIN resources r ON dl.resource_id = r.id
            WHERE dl.download_time >= date('now', '-' || ? || ' days')
            GROUP BY date(dl.download_time)
            ORDER BY download_date DESC
        ''', (days,))
        return [dict(row) for row in cursor.fetchall()]


def format_file_size(size_bytes):
    if size_bytes == 0:
        return "0 B"
    units = ['B', 'KB', 'MB', 'GB']
    size = float(size_bytes)
    unit_index = 0
    while size >= 1024 and unit_index < len(units) - 1:
        size /= 1024
        unit_index += 1
    return f"{size:.2f} {units[unit_index]}"
