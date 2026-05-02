from collections import defaultdict
from datetime import datetime, timedelta
from database import get_db
from config import ANOMALY_THRESHOLDS


def detect_short_time_burst():
    config = ANOMALY_THRESHOLDS["short_time_burst"]
    time_window = config["time_window_minutes"]
    max_downloads = config["max_downloads"]
    
    anomalies = []
    
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT 
                s.id AS student_id,
                s.student_name,
                s.student_id AS student_id_code,
                s.class_name,
                dl.download_time,
                r.resource_name,
                c.course_name,
                r.id AS resource_id
            FROM download_logs dl
            JOIN students s ON dl.student_id = s.id
            JOIN resources r ON dl.resource_id = r.id
            JOIN courses c ON r.course_id = c.id
            ORDER BY s.id, dl.download_time
        ''')
        
        student_downloads = defaultdict(list)
        for row in cursor.fetchall():
            student_downloads[row['student_id']].append({
                'student_name': row['student_name'],
                'student_id_code': row['student_id_code'],
                'class_name': row['class_name'],
                'download_time': row['download_time'],
                'resource_name': row['resource_name'],
                'course_name': row['course_name'],
                'resource_id': row['resource_id']
            })
    
    for student_id, downloads in student_downloads.items():
        if len(downloads) < max_downloads:
            continue
        
        downloads = sorted(downloads, key=lambda x: x['download_time'])
        
        i = 0
        while i < len(downloads):
            window_start = datetime.fromisoformat(downloads[i]['download_time'].replace(' ', 'T'))
            window_end = window_start + timedelta(minutes=time_window)
            
            j = i
            while j < len(downloads):
                dl_time = datetime.fromisoformat(downloads[j]['download_time'].replace(' ', 'T'))
                if dl_time <= window_end:
                    j += 1
                else:
                    break
            
            downloads_in_window = downloads[i:j]
            if len(downloads_in_window) >= max_downloads:
                unique_resources = set(d['resource_id'] for d in downloads_in_window)
                
                anomalies.append({
                    'type': 'short_time_burst',
                    'severity': config["severity"],
                    'student_name': downloads_in_window[0]['student_name'],
                    'student_id_code': downloads_in_window[0]['student_id_code'],
                    'class_name': downloads_in_window[0]['class_name'],
                    'time_window_minutes': time_window,
                    'download_count': len(downloads_in_window),
                    'unique_resources_count': len(unique_resources),
                    'time_window_start': downloads_in_window[0]['download_time'],
                    'time_window_end': downloads_in_window[-1]['download_time'],
                    'threshold': max_downloads,
                    'downloads': [
                        {
                            'resource_name': d['resource_name'],
                            'course_name': d['course_name'],
                            'download_time': d['download_time']
                        }
                        for d in downloads_in_window[:10]
                    ],
                    'more_downloads_count': max(0, len(downloads_in_window) - 10)
                })
                i = j
            else:
                i += 1
    
    return anomalies


def detect_repeated_downloads():
    config = ANOMALY_THRESHOLDS["repeated_download"]
    max_repeats = config["max_repeats"]
    
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT 
                s.id AS student_id,
                s.student_name,
                s.student_id AS student_id_code,
                s.class_name,
                r.id AS resource_id,
                r.resource_name,
                c.course_name,
                t.teacher_name,
                r.file_type,
                r.file_size,
                COUNT(dl.id) AS download_count,
                MIN(dl.download_time) AS first_download,
                MAX(dl.download_time) AS last_download
            FROM download_logs dl
            JOIN students s ON dl.student_id = s.id
            JOIN resources r ON dl.resource_id = r.id
            JOIN courses c ON r.course_id = c.id
            JOIN teachers t ON r.teacher_id = t.id
            GROUP BY s.id, r.id, s.student_name, s.student_id, s.class_name, 
                     r.resource_name, c.course_name, t.teacher_name, r.file_type, r.file_size
            HAVING COUNT(dl.id) >= ?
            ORDER BY download_count DESC
        ''', (max_repeats,))
        
        anomalies = []
        for row in cursor.fetchall():
            first = datetime.fromisoformat(row['first_download'].replace(' ', 'T'))
            last = datetime.fromisoformat(row['last_download'].replace(' ', 'T'))
            days_span = (last - first).days
            
            anomalies.append({
                'type': 'repeated_download',
                'severity': config["severity"],
                'student_name': row['student_name'],
                'student_id_code': row['student_id_code'],
                'class_name': row['class_name'],
                'resource_name': row['resource_name'],
                'course_name': row['course_name'],
                'teacher_name': row['teacher_name'],
                'file_type': row['file_type'],
                'file_size': row['file_size'],
                'download_count': row['download_count'],
                'threshold': max_repeats,
                'first_download': row['first_download'],
                'last_download': row['last_download'],
                'days_span': days_span,
                'avg_days_between': round(days_span / (row['download_count'] - 1), 2) if row['download_count'] > 1 else 0
            })
        
        return anomalies


def detect_high_volume_resources():
    config = ANOMALY_THRESHOLDS["high_volume_resource"]
    min_downloads = config["min_downloads"]
    uniqueness_threshold = config["uniqueness_ratio_threshold"]
    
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
            HAVING COUNT(dl.id) >= ?
            ORDER BY download_count DESC
        ''', (min_downloads,))
        
        anomalies = []
        all_resources = cursor.fetchall()
        
        total_downloads = 0
        for row in all_resources:
            total_downloads += row['download_count']
        
        for row in all_resources:
            download_count = row['download_count']
            unique_students = row['unique_students']
            
            uniqueness_ratio = unique_students / download_count if download_count > 0 else 0
            
            if total_downloads > 0:
                download_ratio = download_count / total_downloads
            else:
                download_ratio = 0
            
            is_anomaly = uniqueness_ratio < uniqueness_threshold
            
            anomalies.append({
                'type': 'high_volume_resource',
                'severity': config["severity"],
                'resource_name': row['resource_name'],
                'course_name': row['course_name'],
                'teacher_name': row['teacher_name'],
                'file_type': row['file_type'],
                'file_size': row['file_size'],
                'download_count': download_count,
                'unique_students': unique_students,
                'uniqueness_ratio': round(uniqueness_ratio, 4),
                'download_ratio': round(download_ratio, 4),
                'threshold_downloads': min_downloads,
                'threshold_uniqueness': uniqueness_threshold,
                'is_anomaly': is_anomaly,
                'anomaly_reason': '独立学生占比过低，可能存在异常刷量' if is_anomaly else '正常热门资源'
            })
        
        return anomalies


def detect_large_file_high_frequency():
    config = ANOMALY_THRESHOLDS["large_file_high_frequency"]
    large_file_threshold = config["large_file_threshold_mb"] * 1024 * 1024
    min_downloads = config["min_downloads_in_window"]
    time_window_hours = config["time_window_hours"]
    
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
                dl.download_time,
                s.student_name,
                s.student_id AS student_id_code
            FROM download_logs dl
            JOIN resources r ON dl.resource_id = r.id
            JOIN courses c ON r.course_id = c.id
            JOIN teachers t ON r.teacher_id = t.id
            JOIN students s ON dl.student_id = s.id
            WHERE r.file_size >= ?
            ORDER BY r.id, dl.download_time
        ''', (large_file_threshold,))
        
        resource_downloads = defaultdict(list)
        for row in cursor.fetchall():
            resource_downloads[row['resource_id']].append({
                'resource_name': row['resource_name'],
                'course_name': row['course_name'],
                'teacher_name': row['teacher_name'],
                'file_type': row['file_type'],
                'file_size': row['file_size'],
                'download_time': row['download_time'],
                'student_name': row['student_name'],
                'student_id_code': row['student_id_code']
            })
    
    anomalies = []
    
    for resource_id, downloads in resource_downloads.items():
        if len(downloads) < min_downloads:
            continue
        
        downloads = sorted(downloads, key=lambda x: x['download_time'])
        
        i = 0
        while i < len(downloads):
            window_start = datetime.fromisoformat(downloads[i]['download_time'].replace(' ', 'T'))
            window_end = window_start + timedelta(hours=time_window_hours)
            
            j = i
            while j < len(downloads):
                dl_time = datetime.fromisoformat(downloads[j]['download_time'].replace(' ', 'T'))
                if dl_time <= window_end:
                    j += 1
                else:
                    break
            
            downloads_in_window = downloads[i:j]
            if len(downloads_in_window) >= min_downloads:
                unique_students = set(d['student_id_code'] for d in downloads_in_window)
                
                total_size_mb = (downloads_in_window[0]['file_size'] * len(downloads_in_window)) / (1024 * 1024)
                
                anomalies.append({
                    'type': 'large_file_high_frequency',
                    'severity': config["severity"],
                    'resource_name': downloads_in_window[0]['resource_name'],
                    'course_name': downloads_in_window[0]['course_name'],
                    'teacher_name': downloads_in_window[0]['teacher_name'],
                    'file_type': downloads_in_window[0]['file_type'],
                    'file_size_mb': round(downloads_in_window[0]['file_size'] / (1024 * 1024), 2),
                    'large_file_threshold_mb': config["large_file_threshold_mb"],
                    'time_window_hours': time_window_hours,
                    'download_count': len(downloads_in_window),
                    'threshold_downloads': min_downloads,
                    'unique_students_count': len(unique_students),
                    'total_data_transferred_mb': round(total_size_mb, 2),
                    'time_window_start': downloads_in_window[0]['download_time'],
                    'time_window_end': downloads_in_window[-1]['download_time'],
                    'downloads': [
                        {
                            'student_name': d['student_name'],
                            'student_id_code': d['student_id_code'],
                            'download_time': d['download_time']
                        }
                        for d in downloads_in_window[:10]
                    ],
                    'more_downloads_count': max(0, len(downloads_in_window) - 10)
                })
                i = j
            else:
                i += 1
    
    return anomalies


def get_all_anomalies():
    return {
        'short_time_bursts': detect_short_time_burst(),
        'repeated_downloads': detect_repeated_downloads(),
        'high_volume_resources': detect_high_volume_resources(),
        'large_file_high_frequency': detect_large_file_high_frequency()
    }


def get_anomaly_summary():
    anomalies = get_all_anomalies()
    
    summary = {
        'total_anomalies': 0,
        'by_type': {},
        'by_severity': {'high': 0, 'medium': 0, 'low': 0}
    }
    
    for anomaly_type, items in anomalies.items():
        count = len(items)
        summary['by_type'][anomaly_type] = count
        summary['total_anomalies'] += count
        
        for item in items:
            severity = item.get('severity', 'medium')
            summary['by_severity'][severity] = summary['by_severity'].get(severity, 0) + 1
    
    return summary, anomalies
