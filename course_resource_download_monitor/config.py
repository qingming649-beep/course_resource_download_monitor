DB_PATH = "course_downloads.db"

ANOMALY_THRESHOLDS = {
    "short_time_burst": {
        "description": "同一学生短时间内大量下载",
        "time_window_minutes": 10,
        "max_downloads": 15,
        "severity": "high"
    },
    "repeated_download": {
        "description": "同一学生对同一资源重复下载",
        "max_repeats": 5,
        "severity": "medium"
    },
    "high_volume_resource": {
        "description": "单个资源整体下载量异常高",
        "min_downloads": 200,
        "uniqueness_ratio_threshold": 0.3,
        "severity": "medium"
    },
    "large_file_high_frequency": {
        "description": "大文件被高频下载",
        "large_file_threshold_mb": 50,
        "min_downloads_in_window": 10,
        "time_window_hours": 24,
        "severity": "high"
    }
}

FILE_TYPES = [
    "pdf", "ppt", "pptx", "doc", "docx", "xls", "xlsx",
    "zip", "rar", "mp4", "avi", "png", "jpg", "txt"
]

STATISTICS_CONFIG = {
    "course_download_stats": {
        "description": "课程维度下载量统计",
        "metrics": [
            {"name": "download_count", "description": "总下载次数"},
            {"name": "unique_students", "description": "独立学生数"},
            {"name": "unique_resources", "description": "被下载的资源数"},
            {"name": "avg_downloads_per_student", "description": "学生人均下载次数"},
            {"name": "total_download_size", "description": "总下载流量"}
        ]
    },
    "resource_ranking": {
        "description": "资料热度排行榜",
        "metrics": [
            {"name": "download_count", "description": "下载次数"},
            {"name": "unique_students", "description": "独立学生数"},
            {"name": "popularity_score", "description": "热度评分（下载次数*0.7 + 独立学生数*0.3）"}
        ]
    },
    "student_activity": {
        "description": "学生下载活跃度",
        "metrics": [
            {"name": "download_count", "description": "总下载次数"},
            {"name": "unique_resources", "description": "下载的不同资源数"},
            {"name": "unique_courses", "description": "涉及的课程数"},
            {"name": "download_period_days", "description": "活跃天数跨度"},
            {"name": "avg_daily_downloads", "description": "日均下载次数"}
        ]
    }
}
