import sys
import os
import random
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import DB_PATH, ANOMALY_THRESHOLDS
from database import init_db, get_db
from models import add_course, add_teacher, add_student, add_resource, add_download
from statistics import (
    stats_by_course, stats_resource_ranking, stats_student_activity,
    stats_by_file_type, stats_daily_trend
)
from anomaly_detection import (
    detect_short_time_burst, detect_repeated_downloads,
    detect_high_volume_resources, detect_large_file_high_frequency,
    get_anomaly_summary
)


class TestResult:
    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.results = []
    
    def add_pass(self, test_name, message=""):
        self.passed += 1
        self.results.append(("PASS", test_name, message))
        print(f"  ✓ {test_name}")
        if message:
            print(f"    {message}")
    
    def add_fail(self, test_name, message=""):
        self.failed += 1
        self.results.append(("FAIL", test_name, message))
        print(f"  ✗ {test_name}")
        if message:
            print(f"    错误: {message}")
    
    def print_summary(self):
        print("\n" + "=" * 80)
        print("                              测试结果汇总")
        print("=" * 80)
        for status, name, msg in self.results:
            icon = "✓" if status == "PASS" else "✗"
            print(f"[{status}] {name}")
            if msg:
                print(f"      {msg}")
        
        print("\n" + "=" * 80)
        if self.failed == 0:
            print(f"                           全部 {self.passed} 个测试通过 ✓")
        else:
            print(f"                           通过: {self.passed}, 失败: {self.failed}")
        print("=" * 80)


def clean_db():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)


def generate_fixed_test_data():
    random.seed(42)
    clean_db()
    init_db()
    
    test_data = {
        "expected": {
            "courses": [],
            "teachers": [],
            "students": [],
            "resources": [],
            "downloads_count": 0,
            "anomalies": {
                "short_time_burst": [],
                "repeated_download": [],
                "high_volume": [],
                "large_file_high_freq": []
            }
        }
    }
    
    course_id = add_course("测试课程-数据结构", "计算机系")
    test_data["expected"]["courses"].append({
        "id": course_id,
        "name": "测试课程-数据结构",
        "department": "计算机系"
    })
    
    teacher_id = add_teacher("李教授", "计算机系")
    test_data["expected"]["teachers"].append({
        "id": teacher_id,
        "name": "李教授"
    })
    
    students = [
        ("学生A", "S2023001", "计算机23级1班"),
        ("学生B", "S2023002", "计算机23级1班"),
        ("学生C", "S2023003", "计算机23级2班"),
        ("学生D", "S2023004", "计算机23级2班"),
        ("学生E", "S2023005", "计算机22级1班"),
    ]
    
    for name, sid, cls in students:
        db_id = add_student(name, sid, cls)
        test_data["expected"]["students"].append({
            "id": db_id,
            "name": name,
            "student_id": sid,
            "class": cls
        })
    
    resources = [
        ("第一章 绪论课件", "pdf", 2 * 1024 * 1024),
        ("第二章 线性表课件", "ppt", 3 * 1024 * 1024),
        ("第三章 栈和队列课件", "pdf", 1.5 * 1024 * 1024),
        ("第四章 串课件", "docx", 500 * 1024),
        ("实验指导书", "pdf", 800 * 1024),
        ("教学视频-第五章", "mp4", 120 * 1024 * 1024),
    ]
    
    for name, ftype, fsize in resources:
        db_id = add_resource(name, course_id, teacher_id, ftype, int(fsize))
        test_data["expected"]["resources"].append({
            "id": db_id,
            "name": name,
            "file_type": ftype,
            "file_size": int(fsize)
        })
    
    base_time = datetime.now()
    
    student_ids = [s["id"] for s in test_data["expected"]["students"]]
    resource_ids = [r["id"] for r in test_data["expected"]["resources"]]
    
    print("  生成正常下载数据...")
    normal_download_count = 0
    
    for s_idx in range(3):
        for r_idx in range(5):
            for _ in range(random.randint(1, 2)):
                days_offset = random.randint(0, 60)
                download_time = base_time - timedelta(days=days_offset, hours=random.randint(0, 23))
                add_download(
                    resource_ids[r_idx],
                    student_ids[s_idx],
                    download_time.strftime("%Y-%m-%d %H:%M:%S"),
                    f"192.168.1.{100 + s_idx}"
                )
                normal_download_count += 1
    
    test_data["expected"]["downloads_count"] += normal_download_count
    
    print("  生成 [TEST_CASE_1] 短时间大量下载的异常数据...")
    burst_student_idx = 3
    burst_resource_count = 18
    
    burst_start = base_time - timedelta(minutes=8)
    for i in range(burst_resource_count):
        download_time = burst_start + timedelta(seconds=i * 25)
        r_idx = i % 5
        add_download(
            resource_ids[r_idx],
            student_ids[burst_student_idx],
            download_time.strftime("%Y-%m-%d %H:%M:%S"),
            "192.168.1.200"
        )
        test_data["expected"]["downloads_count"] += 1
    
    test_data["expected"]["anomalies"]["short_time_burst"].append({
        "student_name": "学生D",
        "student_id": "S2023004",
        "download_count": burst_resource_count,
        "threshold": ANOMALY_THRESHOLDS["short_time_burst"]["max_downloads"]
    })
    
    print("  生成 [TEST_CASE_2] 重复下载同一资源的异常数据...")
    repeat_student_idx = 0
    repeat_resource_idx = 4
    repeat_count = 8
    
    for i in range(repeat_count):
        download_time = base_time - timedelta(days=i * 2, hours=random.randint(0, 23))
        add_download(
            resource_ids[repeat_resource_idx],
            student_ids[repeat_student_idx],
            download_time.strftime("%Y-%m-%d %H:%M:%S"),
            f"192.168.1.{100 + i}"
        )
        test_data["expected"]["downloads_count"] += 1
    
    test_data["expected"]["anomalies"]["repeated_download"].append({
        "student_name": "学生A",
        "student_id": "S2023001",
        "resource_name": "实验指导书",
        "download_count": repeat_count,
        "threshold": ANOMALY_THRESHOLDS["repeated_download"]["max_repeats"]
    })
    
    print("  生成 [TEST_CASE_3] 高下载量低独立性的异常数据（模拟刷量）...")
    high_volume_resource_idx = 0
    high_volume_download_count = 220
    high_volume_students = [student_ids[0], student_ids[1]]
    
    for i in range(high_volume_download_count):
        s_idx = i % 2
        hours_offset = random.randint(0, 168)
        download_time = base_time - timedelta(hours=hours_offset)
        add_download(
            resource_ids[high_volume_resource_idx],
            high_volume_students[s_idx],
            download_time.strftime("%Y-%m-%d %H:%M:%S"),
            f"192.168.1.{150 + s_idx}"
        )
        test_data["expected"]["downloads_count"] += 1
    
    test_data["expected"]["anomalies"]["high_volume"].append({
        "resource_name": "第一章 绪论课件",
        "total_downloads": high_volume_download_count + 2,
        "unique_students": 2,
        "uniqueness_ratio": 2 / (high_volume_download_count + 2),
        "threshold_downloads": ANOMALY_THRESHOLDS["high_volume_resource"]["min_downloads"],
        "threshold_ratio": ANOMALY_THRESHOLDS["high_volume_resource"]["uniqueness_ratio_threshold"],
        "expected_is_anomaly": True
    })
    
    print("  生成 [TEST_CASE_4] 大文件高频下载的异常数据...")
    large_file_resource_idx = 5
    large_file_download_count = 12
    large_file_students = [student_ids[0], student_ids[1], student_ids[2]]
    
    high_freq_start = base_time - timedelta(hours=18)
    for i in range(large_file_download_count):
        s_idx = i % 3
        download_time = high_freq_start + timedelta(minutes=i * 60)
        add_download(
            resource_ids[large_file_resource_idx],
            large_file_students[s_idx],
            download_time.strftime("%Y-%m-%d %H:%M:%S"),
            f"192.168.1.{180 + s_idx}"
        )
        test_data["expected"]["downloads_count"] += 1
    
    test_data["expected"]["anomalies"]["large_file_high_freq"].append({
        "resource_name": "教学视频-第五章",
        "file_size_mb": 120,
        "download_count": large_file_download_count,
        "threshold_size_mb": ANOMALY_THRESHOLDS["large_file_high_frequency"]["large_file_threshold_mb"],
        "threshold_downloads": ANOMALY_THRESHOLDS["large_file_high_frequency"]["min_downloads_in_window"]
    })
    
    print(f"\n  测试数据生成完成:")
    print(f"    - 课程: {len(test_data['expected']['courses'])} 门")
    print(f"    - 教师: {len(test_data['expected']['teachers'])} 位")
    print(f"    - 学生: {len(test_data['expected']['students'])} 人")
    print(f"    - 资源: {len(test_data['expected']['resources'])} 个")
    print(f"    - 下载记录: {test_data['expected']['downloads_count']} 条")
    
    return test_data


def run_tests():
    result = TestResult()
    
    print("=" * 80)
    print("                    课程资料下载统计工具 - 验证测试")
    print("=" * 80)
    
    print("\n[TEST_01] 生成可复现测试数据")
    print("-" * 80)
    try:
        test_data = generate_fixed_test_data()
        result.add_pass("TEST_01: 生成可复现测试数据", 
                       f"生成了 {test_data['expected']['downloads_count']} 条下载记录")
    except Exception as e:
        result.add_fail("TEST_01: 生成可复现测试数据", str(e))
        result.print_summary()
        return result.failed == 0
    
    print("\n[TEST_02] 验证课程统计")
    print("-" * 80)
    try:
        course_stats = stats_by_course()
        
        if len(course_stats) != 1:
            result.add_fail("TEST_02: 验证课程统计", f"期望1门课程，实际{len(course_stats)}门")
        else:
            course = course_stats[0]
            if course['course_name'] == "测试课程-数据结构":
                result.add_pass("TEST_02: 验证课程统计", 
                               f"课程 '{course['course_name']}' 下载次数: {course['download_count']}")
            else:
                result.add_fail("TEST_02: 验证课程统计", f"课程名称不匹配")
    except Exception as e:
        result.add_fail("TEST_02: 验证课程统计", str(e))
    
    print("\n[TEST_03] 验证资料热度排行")
    print("-" * 80)
    try:
        resources = stats_resource_ranking(top_n=10)
        
        if len(resources) == 0:
            result.add_fail("TEST_03: 验证资料热度排行", "没有找到任何资源")
        else:
            is_sorted = all(resources[i]['download_count'] >= resources[i+1]['download_count'] 
                          for i in range(len(resources)-1))
            
            if is_sorted:
                result.add_pass("TEST_03: 验证资料热度排行",
                               f"共 {len(resources)} 个资源，按下载次数降序排列")
                print(f"    热门资源Top3:")
                for i, r in enumerate(resources[:3], 1):
                    print(f"      {i}. {r['resource_name']} - {r['download_count']}次下载")
            else:
                result.add_fail("TEST_03: 验证资料热度排行", "资源没有按下载次数降序排列")
    except Exception as e:
        result.add_fail("TEST_03: 验证资料热度排行", str(e))
    
    print("\n[TEST_04] 验证学生活跃度")
    print("-" * 80)
    try:
        students = stats_student_activity(top_n=10)
        
        if len(students) == 0:
            result.add_fail("TEST_04: 验证学生活跃度", "没有找到任何学生记录")
        else:
            is_sorted = all(students[i]['download_count'] >= students[i+1]['download_count']
                          for i in range(len(students)-1))
            
            if is_sorted:
                result.add_pass("TEST_04: 验证学生活跃度",
                               f"共 {len(students)} 位活跃学生，按下载次数降序排列")
                print(f"    活跃学生Top3:")
                for i, s in enumerate(students[:3], 1):
                    print(f"      {i}. {s['student_name']} ({s['class_name']}) - {s['download_count']}次下载")
            else:
                result.add_fail("TEST_04: 验证学生活跃度", "学生没有按下载次数降序排列")
    except Exception as e:
        result.add_fail("TEST_04: 验证学生活跃度", str(e))
    
    print("\n[TEST_05] 验证文件类型统计")
    print("-" * 80)
    try:
        ft_stats = stats_by_file_type()
        
        if len(ft_stats) == 0:
            result.add_fail("TEST_05: 验证文件类型统计", "没有找到文件类型统计")
        else:
            pdf_stats = [ft for ft in ft_stats if ft['file_type'] == 'pdf']
            if pdf_stats:
                result.add_pass("TEST_05: 验证文件类型统计",
                               f"PDF类型: {pdf_stats[0]['download_count']}次下载, {pdf_stats[0]['resource_count']}个资源")
            else:
                result.add_fail("TEST_05: 验证文件类型统计", "没有找到PDF类型统计")
    except Exception as e:
        result.add_fail("TEST_05: 验证文件类型统计", str(e))
    
    print("\n[TEST_06] 验证异常检测 - 短时间大量下载")
    print("-" * 80)
    try:
        expected = test_data['expected']['anomalies']['short_time_burst'][0]
        anomalies = detect_short_time_burst()
        
        if len(anomalies) == 0:
            result.add_fail("TEST_06: 验证短时间大量下载", "没有检测到预期的异常")
        else:
            found = False
            for a in anomalies:
                if (a['student_name'] == expected['student_name'] and 
                    a['download_count'] >= expected['threshold']):
                    found = True
                    result.add_pass("TEST_06: 验证短时间大量下载",
                                   f"检测到异常: 学生 {a['student_name']} "
                                   f"在 {a['time_window_minutes']} 分钟内下载 {a['download_count']} 次 "
                                   f"(阈值: {expected['threshold']})")
                    print(f"    时间窗口: {a['time_window_start']} 至 {a['time_window_end']}")
                    print(f"    涉及资源数: {a['unique_resources_count']} 个")
                    break
            
            if not found:
                result.add_fail("TEST_06: 验证短时间大量下载",
                               f"没有找到预期的学生 {expected['student_name']} 的异常记录")
    except Exception as e:
        result.add_fail("TEST_06: 验证短时间大量下载", str(e))
    
    print("\n[TEST_07] 验证异常检测 - 重复下载")
    print("-" * 80)
    try:
        expected = test_data['expected']['anomalies']['repeated_download'][0]
        anomalies = detect_repeated_downloads()
        
        if len(anomalies) == 0:
            result.add_fail("TEST_07: 验证重复下载", "没有检测到预期的异常")
        else:
            found = False
            for a in anomalies:
                if (a['student_name'] == expected['student_name'] and
                    a['resource_name'] == expected['resource_name'] and
                    a['download_count'] >= expected['threshold']):
                    found = True
                    result.add_pass("TEST_07: 验证重复下载",
                                   f"检测到异常: 学生 {a['student_name']} "
                                   f"对资源 '{a['resource_name']}' 下载 {a['download_count']} 次 "
                                   f"(阈值: {expected['threshold']})")
                    print(f"    时间跨度: {a['days_span']} 天")
                    print(f"    平均间隔: {a['avg_days_between']} 天")
                    break
            
            if not found:
                result.add_fail("TEST_07: 验证重复下载",
                               f"没有找到预期的学生 {expected['student_name']} 对资源 {expected['resource_name']} 的异常记录")
    except Exception as e:
        result.add_fail("TEST_07: 验证重复下载", str(e))
    
    print("\n[TEST_08] 验证异常检测 - 高下载量低独立性")
    print("-" * 80)
    try:
        expected = test_data['expected']['anomalies']['high_volume'][0]
        anomalies = detect_high_volume_resources()
        
        if len(anomalies) == 0:
            result.add_fail("TEST_08: 验证高下载量低独立性", "没有检测到高下载量资源")
        else:
            found = False
            for a in anomalies:
                if a['resource_name'] == expected['resource_name']:
                    found = True
                    
                    if a['is_anomaly'] == expected['expected_is_anomaly']:
                        result.add_pass("TEST_08: 验证高下载量低独立性",
                                       f"检测到资源 '{a['resource_name']}':")
                        print(f"    总下载量: {a['download_count']} 次 (阈值: {a['threshold_downloads']})")
                        print(f"    独立学生数: {a['unique_students']} 人")
                        print(f"    独立学生占比: {a['uniqueness_ratio']:.2%} (阈值: {a['threshold_uniqueness']:.0%})")
                        print(f"    异常标记: {'是' if a['is_anomaly'] else '否'} ({a['anomaly_reason']})")
                        
                        if a['is_anomaly']:
                            print(f"    ⚠  判定为异常（独立学生占比过低，可能存在刷量）")
                        else:
                            print(f"    ✓ 判定为正常热门资源")
                    else:
                        result.add_fail("TEST_08: 验证高下载量低独立性",
                                       f"异常标记不匹配: 期望 {'异常' if expected['expected_is_anomaly'] else '正常'}, "
                                       f"实际 {'异常' if a['is_anomaly'] else '正常'}")
                    break
            
            if not found:
                result.add_fail("TEST_08: 验证高下载量低独立性",
                               f"没有找到预期的资源 {expected['resource_name']}")
    except Exception as e:
        result.add_fail("TEST_08: 验证高下载量低独立性", str(e))
    
    print("\n[TEST_09] 验证异常检测 - 大文件高频下载")
    print("-" * 80)
    try:
        expected = test_data['expected']['anomalies']['large_file_high_freq'][0]
        anomalies = detect_large_file_high_frequency()
        
        if len(anomalies) == 0:
            result.add_fail("TEST_09: 验证大文件高频下载", "没有检测到预期的异常")
        else:
            found = False
            for a in anomalies:
                if (a['resource_name'] == expected['resource_name'] and
                    a['download_count'] >= expected['threshold_downloads'] and
                    a['file_size_mb'] >= expected['threshold_size_mb']):
                    found = True
                    result.add_pass("TEST_09: 验证大文件高频下载",
                                   f"检测到异常: 大文件 '{a['resource_name']}'")
                    print(f"    文件大小: {a['file_size_mb']:.2f} MB (阈值: {a['large_file_threshold_mb']} MB)")
                    print(f"    24小时内下载次数: {a['download_count']} 次 (阈值: {a['threshold_downloads']})")
                    print(f"    涉及学生数: {a['unique_students_count']} 人")
                    print(f"    总流量消耗: {a['total_data_transferred_mb']:.2f} MB")
                    print(f"    时间窗口: {a['time_window_start']} 至 {a['time_window_end']}")
                    break
            
            if not found:
                result.add_fail("TEST_09: 验证大文件高频下载",
                               f"没有找到预期的大文件 {expected['resource_name']} 的异常记录")
    except Exception as e:
        result.add_fail("TEST_09: 验证大文件高频下载", str(e))
    
    print("\n[TEST_10] 验证异常统计摘要")
    print("-" * 80)
    try:
        summary, _ = get_anomaly_summary()
        
        result.add_pass("TEST_10: 验证异常统计摘要",
                       f"检测到 {summary['total_anomalies']} 个异常事件")
        print(f"    按类型分布:")
        for anomaly_type, count in summary['by_type'].items():
            print(f"      - {anomaly_type}: {count} 个")
        print(f"    按严重程度分布:")
        for severity, count in summary['by_severity'].items():
            if count > 0:
                print(f"      - {severity}: {count} 个")
    except Exception as e:
        result.add_fail("TEST_10: 验证异常统计摘要", str(e))
    
    result.print_summary()
    return result.failed == 0


if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
