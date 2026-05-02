import sys
import io


class Capturing(list):
    def __enter__(self):
        self._stdout = sys.stdout
        sys.stdout = self._stringio = io.StringIO()
        return self
    
    def __exit__(self, *args):
        self.extend(self._stringio.getvalue().splitlines())
        del self._stringio
        sys.stdout = self._stdout


def run_test():
    from statistics import (
        stats_by_course, stats_resource_ranking, stats_student_activity,
        stats_by_file_type, stats_daily_trend, format_file_size
    )
    from anomaly_detection import get_all_anomalies
    from models import get_all_downloads
    from config import ANOMALY_THRESHOLDS
    
    print("=" * 80)
    print("=" * 20 + "  课程资料下载统计完整报告  " + "=" * 20)
    print("=" * 80)
    
    print("\n" + "=" * 80)
    print("【课程维度下载量统计】")
    print("=" * 80)
    stats = stats_by_course()
    if stats:
        print(f"\n{'排名':<4} {'课程名称':<20} {'院系':<10} {'下载次数':<8} {'学生数':<6} {'资源数':<6} {'人均下载':<8} {'总大小':<10}")
        print("-" * 80)
        for i, course in enumerate(stats, 1):
            print(f"{i:<4} {course['course_name']:<20} {course['department'] or '-':<10} "
                  f"{course['download_count']:<8} {course['unique_students']:<6} "
                  f"{course['resource_count']:<6} {course['avg_download_per_student']:<8} "
                  f"{format_file_size(course['total_download_size']):<10}")
    
    print("\n" + "=" * 80)
    print("【资料热度排行榜（Top 10）】")
    print("=" * 80)
    resources = stats_resource_ranking(top_n=10)
    if resources:
        print(f"\n{'排名':<4} {'资料名称':<30} {'课程':<12} {'上传教师':<8} {'类型':<6} {'下载次数':<8} {'学生数':<6}")
        print("-" * 80)
        for i, res in enumerate(resources, 1):
            print(f"{i:<4} {res['resource_name'][:28]:<30} {res['course_name'][:10]:<12} "
                  f"{res['teacher_name'][:6]:<8} {res['file_type']:<6} {res['download_count']:<8} "
                  f"{res['unique_students']:<6}")
    
    print("\n" + "=" * 80)
    print("【学生下载活跃度排行榜（Top 10）】")
    print("=" * 80)
    students = stats_student_activity(top_n=10)
    if students:
        print(f"\n{'排名':<4} {'姓名':<8} {'学号':<12} {'班级':<16} {'下载次数':<8} {'资源数':<6} {'课程数':<6}")
        print("-" * 65)
        for i, student in enumerate(students, 1):
            print(f"{i:<4} {student['student_name']:<8} {student['student_id_code']:<12} "
                  f"{student['class_name'] or '-':<16} {student['download_count']:<8} "
                  f"{student['unique_resources']:<6} {student['unique_courses']:<6}")
    
    print("\n" + "=" * 80)
    print("【文件类型统计】")
    print("=" * 80)
    ft_stats = stats_by_file_type()
    if ft_stats:
        total_downloads = sum(s['download_count'] or 0 for s in ft_stats)
        print(f"\n{'文件类型':<10} {'下载次数':<10} {'资源数':<10} {'总大小':<15} {'占比':<8}")
        print("-" * 65)
        for ft in ft_stats:
            count = ft['download_count'] or 0
            percentage = (count / total_downloads * 100) if total_downloads > 0 else 0
            print(f"{ft['file_type']:<10} {count:<10} {ft['resource_count']:<10} "
                  f"{format_file_size(ft['total_size'] or 0):<15} {percentage:.1f}%{'':<3}")
    
    print("\n" + "=" * 80)
    print("【近30天下载趋势（最近10天）】")
    print("=" * 80)
    trends = stats_daily_trend(days=30)
    if trends:
        print(f"\n{'日期':<12} {'下载次数':<10} {'学生数':<8} {'资源数':<8}")
        print("-" * 42)
        for trend in reversed(trends[-10:]):
            print(f"{trend['download_date']:<12} {trend['download_count']:<10} "
                  f"{trend['student_count']:<8} {trend['resource_count']:<8}")
    
    print("\n" + "=" * 80)
    print("【异常检测报告】")
    print("=" * 80)
    anomalies = get_all_anomalies()
    thresholds = ANOMALY_THRESHOLDS
    
    print(f"\n检测阈值:")
    print(f"  - 短时间大量下载: {thresholds['short_time_downloads']['time_window_minutes']}分钟内"
          f"超过{thresholds['short_time_downloads']['max_downloads']}次")
    print(f"  - 重复下载: 同一学生对同一资源下载超过{thresholds['repeated_downloads']['max_repeats']}次")
    
    print("\n" + "-" * 80)
    print("【1. 短时间内大量下载异常】")
    bursts = anomalies['short_time_bursts']
    if bursts:
        for i, burst in enumerate(bursts, 1):
            print(f"\n异常 {i}:")
            print(f"  学生: {burst['student_name']} (学号: {burst['student_id_code']}, 班级: {burst['class_name']})")
            print(f"  时间窗口: {burst['time_window_start']} 至 {burst['time_window_end']}")
            print(f"  下载次数: {burst['download_count']} 次")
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
        print(f"\n{'排名':<4} {'资源名称':<30} {'课程':<12} {'教师':<8} {'下载次数':<8}")
        print("-" * 70)
        for i, res in enumerate(high_volume, 1):
            print(f"{i:<4} {res['resource_name'][:28]:<30} {res['course_name'][:10]:<12} "
                  f"{res['teacher_name'][:6]:<8} {res['download_count']:<8}")
    else:
        print("  无高下载量资源")
    
    print("\n" + "=" * 80)
    print("【最近5条下载记录】")
    print("=" * 80)
    downloads = get_all_downloads()[:5]
    if downloads:
        print(f"\n{'资料名称':<25} {'课程':<12} {'教师':<8} {'学生':<8} {'下载时间':<20}")
        print("-" * 75)
        for dl in downloads:
            print(f"{dl['resource_name'][:23]:<25} {dl['course_name'][:10]:<12} "
                  f"{dl['teacher_name'][:6]:<8} {dl['student_name'][:6]:<8} "
                  f"{dl['download_time']:<20}")
    
    print("\n" + "=" * 80)
    print("统计报告完成！")
    print("=" * 80)


if __name__ == "__main__":
    run_test()
