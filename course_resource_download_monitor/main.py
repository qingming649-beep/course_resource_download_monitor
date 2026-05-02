import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from statistics import (
    stats_by_course, stats_resource_ranking, stats_student_activity,
    stats_by_file_type, stats_daily_trend, format_file_size
)
from anomaly_detection import get_all_anomalies
from sample_data import generate_sample_data
from models import get_all_downloads
from config import ANOMALY_THRESHOLDS


def print_separator(char="=", length=80):
    print(char * length)


def print_header(title):
    print_separator()
    print(f"{title:^80}")
    print_separator()


def show_course_stats():
    print_header("【课程维度下载量统计】")
    stats = stats_by_course()
    
    print(f"\n{'排名':<4} {'课程名称':<20} {'院系':<10} {'下载次数':<8} {'学生数':<6} {'资源数':<6} {'人均下载':<8} {'总大小':<10}")
    print("-" * 80)
    
    for i, course in enumerate(stats, 1):
        print(f"{i:<4} {course['course_name']:<20} {course['department'] or '-':<10} "
              f"{course['download_count']:<8} {course['unique_students']:<6} "
              f"{course['resource_count']:<6} {course['avg_download_per_student']:<8} "
              f"{format_file_size(course['total_download_size']):<10}")
    
    if not stats:
        print("暂无数据")


def show_resource_ranking():
    print_header("【资料热度排行榜（Top 20）】")
    resources = stats_resource_ranking(top_n=20)
    
    print(f"\n{'排名':<4} {'资料名称':<30} {'课程':<12} {'上传教师':<8} {'类型':<6} {'下载次数':<8} {'学生数':<6}")
    print("-" * 80)
    
    for i, res in enumerate(resources, 1):
        print(f"{i:<4} {res['resource_name'][:28]:<30} {res['course_name'][:10]:<12} "
              f"{res['teacher_name'][:6]:<8} {res['file_type']:<6} {res['download_count']:<8} "
              f"{res['unique_students']:<6}")
    
    if not resources:
        print("暂无数据")


def show_student_activity():
    print_header("【学生下载活跃度排行榜（Top 20）】")
    students = stats_student_activity(top_n=20)
    
    print(f"\n{'排名':<4} {'姓名':<8} {'学号':<12} {'班级':<16} {'下载次数':<8} {'资源数':<6} {'课程数':<6} {'活跃天数':<8}")
    print("-" * 80)
    
    for i, student in enumerate(students, 1):
        period = student['download_period_days'] or 0
        print(f"{i:<4} {student['student_name']:<8} {student['student_id_code']:<12} "
              f"{student['class_name'] or '-':<16} {student['download_count']:<8} "
              f"{student['unique_resources']:<6} {student['unique_courses']:<6} "
              f"{period:<8}")
    
    if not students:
        print("暂无数据")


def show_file_type_stats():
    print_header("【文件类型统计】")
    stats = stats_by_file_type()
    
    print(f"\n{'文件类型':<10} {'下载次数':<10} {'资源数':<10} {'总大小':<15} {'占比':<8}")
    print("-" * 65)
    
    total_downloads = sum(s['download_count'] or 0 for s in stats)
    
    for ft in stats:
        count = ft['download_count'] or 0
        percentage = (count / total_downloads * 100) if total_downloads > 0 else 0
        print(f"{ft['file_type']:<10} {count:<10} {ft['resource_count']:<10} "
              f"{format_file_size(ft['total_size'] or 0):<15} {percentage:.1f}%{'':<3}")
    
    if not stats:
        print("暂无数据")


def show_daily_trend():
    print_header("【近30天下载趋势】")
    trends = stats_daily_trend(days=30)
    
    print(f"\n{'日期':<12} {'下载次数':<10} {'学生数':<8} {'资源数':<8}")
    print("-" * 42)
    
    for trend in reversed(trends[-15:]):
        print(f"{trend['download_date']:<12} {trend['download_count']:<10} "
              f"{trend['student_count']:<8} {trend['resource_count']:<8}")
    
    if not trends:
        print("暂无数据")


def show_anomalies():
    print_header("【异常检测报告】")
    anomalies = get_all_anomalies()
    
    thresholds = ANOMALY_THRESHOLDS
    print(f"\n检测阈值:")
    print(f"  - 短时间大量下载: {thresholds['short_time_downloads']['time_window_minutes']}分钟内"
          f"超过{thresholds['short_time_downloads']['max_downloads']}次")
    print(f"  - 重复下载: 同一学生对同一资源下载超过{thresholds['repeated_downloads']['max_repeats']}次")
    
    print_separator("-")
    
    print("\n【1. 短时间内大量下载异常】")
    bursts = anomalies['short_time_bursts']
    if bursts:
        for i, burst in enumerate(bursts, 1):
            print(f"\n异常 {i}:")
            print(f"  学生: {burst['student_name']} (学号: {burst['student_id_code']}, 班级: {burst['class_name']})")
            print(f"  时间窗口: {burst['time_window_start']} 至 {burst['time_window_end']}")
            print(f"  下载次数: {burst['download_count']} 次")
            print(f"  下载的资源:")
            for dl in burst['downloads'][:5]:
                print(f"    - {dl['resource_name']} ({dl['course_name']}) - {dl['download_time']}")
            if len(burst['downloads']) > 5:
                print(f"    ... 还有 {len(burst['downloads']) - 5} 条记录")
    else:
        print("  无异常")
    
    print("\n【2. 重复下载异常】")
    repeated = anomalies['repeated_downloads']
    if repeated:
        for i, rep in enumerate(repeated, 1):
            print(f"\n异常 {i}:")
            print(f"  学生: {rep['student_name']} (学号: {rep['student_id_code']}, 班级: {rep['class_name']})")
            print(f"  资源: {rep['resource_name']}")
            print(f"  课程: {rep['course_name']} (教师: {rep['teacher_name']})")
            print(f"  下载次数: {rep['download_count']} 次")
            print(f"  时间范围: {rep['first_download']} 至 {rep['last_download']}")
    else:
        print("  无异常")
    
    print("\n【3. 高下载量资源（下载>=50次）】")
    high_volume = anomalies['high_volume_resources']
    if high_volume:
        print(f"\n{'排名':<4} {'资源名称':<30} {'课程':<12} {'教师':<8} {'下载次数':<8} {'学生数':<6}")
        print("-" * 70)
        for i, res in enumerate(high_volume, 1):
            print(f"{i:<4} {res['resource_name'][:28]:<30} {res['course_name'][:10]:<12} "
                  f"{res['teacher_name'][:6]:<8} {res['download_count']:<8} {res['unique_students']:<6}")
    else:
        print("  无高下载量资源")


def show_recent_downloads(limit=20):
    print_header(f"【最近{limit}条下载记录】")
    downloads = get_all_downloads()[:limit]
    
    print(f"\n{'序号':<4} {'资料名称':<25} {'课程':<12} {'教师':<8} {'学生':<8} {'下载时间':<20} {'类型':<6} {'大小':<10}")
    print("-" * 105)
    
    for i, dl in enumerate(downloads, 1):
        print(f"{i:<4} {dl['resource_name'][:23]:<25} {dl['course_name'][:10]:<12} "
              f"{dl['teacher_name'][:6]:<8} {dl['student_name'][:6]:<8} "
              f"{dl['download_time']:<20} {dl['file_type']:<6} "
              f"{format_file_size(dl['file_size']):<10}")
    
    if not downloads:
        print("暂无数据")


def show_menu():
    print_header("课程资料下载统计工具")
    print("\n请选择操作:")
    print("  1. 生成示例数据")
    print("  2. 查看课程维度下载量统计")
    print("  3. 查看资料热度排行榜")
    print("  4. 查看学生下载活跃度")
    print("  5. 查看文件类型统计")
    print("  6. 查看近30天下载趋势")
    print("  7. 异常检测报告")
    print("  8. 查看最近下载记录")
    print("  9. 运行完整统计报告")
    print("  0. 退出")
    print_separator()


def run_full_report():
    print("\n" + "=" * 80)
    print("=" * 20 + "  课程资料下载统计完整报告  " + "=" * 20)
    print("=" * 80)
    
    show_course_stats()
    show_resource_ranking()
    show_student_activity()
    show_file_type_stats()
    show_daily_trend()
    show_anomalies()


def main():
    while True:
        show_menu()
        choice = input("\n请输入选项 (0-9): ").strip()
        
        if choice == '0':
            print("感谢使用，再见！")
            break
        elif choice == '1':
            confirm = input("这将生成新的示例数据，是否继续？(y/n): ").strip().lower()
            if confirm == 'y':
                generate_sample_data()
        elif choice == '2':
            show_course_stats()
        elif choice == '3':
            show_resource_ranking()
        elif choice == '4':
            show_student_activity()
        elif choice == '5':
            show_file_type_stats()
        elif choice == '6':
            show_daily_trend()
        elif choice == '7':
            show_anomalies()
        elif choice == '8':
            show_recent_downloads()
        elif choice == '9':
            run_full_report()
        else:
            print("无效的选项，请重新选择。")
        
        input("\n按回车键返回菜单...")


if __name__ == "__main__":
    main()
