import random
import os
from datetime import datetime, timedelta
from database import init_db, get_db
from models import add_course, add_teacher, add_student, add_resource, add_download
from config import FILE_TYPES, DB_PATH


COURSES_DATA = [
    {"name": "高等数学", "department": "数学系"},
    {"name": "线性代数", "department": "数学系"},
    {"name": "概率论与数理统计", "department": "数学系"},
    {"name": "大学物理", "department": "物理系"},
    {"name": "程序设计基础", "department": "计算机系"},
    {"name": "数据结构", "department": "计算机系"},
    {"name": "数据库原理", "department": "计算机系"},
    {"name": "计算机网络", "department": "计算机系"},
    {"name": "操作系统", "department": "计算机系"},
    {"name": "大学英语", "department": "外语系"},
    {"name": "经济学原理", "department": "经济系"},
    {"name": "管理学原理", "department": "管理系"},
]

TEACHERS_DATA = [
    {"name": "张教授", "department": "数学系"},
    {"name": "李副教授", "department": "数学系"},
    {"name": "王讲师", "department": "物理系"},
    {"name": "赵教授", "department": "计算机系"},
    {"name": "钱副教授", "department": "计算机系"},
    {"name": "孙讲师", "department": "计算机系"},
    {"name": "周教授", "department": "外语系"},
    {"name": "吴副教授", "department": "经济系"},
    {"name": "郑讲师", "department": "管理系"},
]

STUDENT_PREFIXES = ["张", "李", "王", "刘", "陈", "杨", "赵", "黄", "周", "吴",
                     "徐", "孙", "胡", "朱", "高", "林", "何", "郭", "马", "罗"]
STUDENT_SUFFIXES = ["伟", "芳", "娜", "敏", "静", "丽", "强", "磊", "洋", "勇",
                     "艳", "杰", "军", "峰", "华", "明", "超", "秀", "英", "慧"]

CLASSES = [
    "计算机2023级1班",
    "计算机2023级2班",
    "计算机2022级1班",
    "计算机2022级2班",
    "软件工程2023级1班",
    "软件工程2022级1班",
    "数学与应用数学2023级1班",
    "数学与应用数学2022级1班",
]

RESOURCE_NAMES = {
    "高等数学": [
        "第一章 函数与极限课件",
        "第二章 导数与微分课件",
        "第三章 微分中值定理课件",
        "第四章 不定积分课件",
        "第五章 定积分课件",
        "第六章 定积分应用课件",
        "期中考试复习资料",
        "期末考试复习资料",
        "课后习题答案1-3章",
        "课后习题答案4-6章",
    ],
    "线性代数": [
        "第一章 行列式课件",
        "第二章 矩阵及其运算课件",
        "第三章 矩阵的初等变换课件",
        "第四章 向量组的线性相关性课件",
        "第五章 相似矩阵课件",
        "第六章 二次型课件",
        "作业题答案",
        "复习题集",
    ],
    "概率论与数理统计": [
        "第一章 概率论的基本概念课件",
        "第二章 随机变量及其分布课件",
        "第三章 多维随机变量及其分布课件",
        "第四章 随机变量的数字特征课件",
        "第五章 大数定律课件",
        "第六章 样本及抽样分布课件",
        "第七章 参数估计课件",
        "第八章 假设检验课件",
        "历年真题汇总",
    ],
    "大学物理": [
        "第一章 质点运动学课件",
        "第二章 牛顿运动定律课件",
        "第三章 动量守恒定律课件",
        "第四章 刚体转动课件",
        "第五章 静电场课件",
        "第六章 稳恒磁场课件",
        "实验指导书",
        "期末复习要点",
    ],
    "程序设计基础": [
        "第一章 C语言概述课件",
        "第二章 数据类型与运算符课件",
        "第三章 顺序结构程序设计课件",
        "第四章 选择结构程序设计课件",
        "第五章 循环结构程序设计课件",
        "第六章 数组课件",
        "第七章 函数课件",
        "第八章 指针课件",
        "第九章 结构体课件",
        "实验报告模板",
        "期末复习题",
    ],
    "数据结构": [
        "第一章 绪论课件",
        "第二章 线性表课件",
        "第三章 栈和队列课件",
        "第四章 串课件",
        "第五章 数组和广义表课件",
        "第六章 树和二叉树课件",
        "第七章 图课件",
        "第八章 查找课件",
        "第九章 排序课件",
        "课程设计题目",
        "复习资料",
    ],
    "数据库原理": [
        "第一章 数据库系统概述课件",
        "第二章 关系模型课件",
        "第三章 SQL语言课件",
        "第四章 数据库安全性课件",
        "第五章 数据库完整性课件",
        "第六章 关系数据理论课件",
        "第七章 数据库设计课件",
        "第八章 查询优化课件",
        "实验指导",
    ],
    "计算机网络": [
        "第一章 计算机网络概述课件",
        "第二章 物理层课件",
        "第三章 数据链路层课件",
        "第四章 网络层课件",
        "第五章 传输层课件",
        "第六章 应用层课件",
        "实验报告要求",
        "期末复习重点",
    ],
    "操作系统": [
        "第一章 操作系统概述课件",
        "第二章 进程管理课件",
        "第三章 处理机调度课件",
        "第四章 存储器管理课件",
        "第五章 虚拟存储器课件",
        "第六章 输入输出系统课件",
        "第七章 文件管理课件",
        "实验指导书",
    ],
    "大学英语": [
        "Unit 1 课文课件",
        "Unit 2 课文课件",
        "Unit 3 课文课件",
        "Unit 4 课文课件",
        "Unit 5 课文课件",
        "Unit 6 课文课件",
        "Unit 7 课文课件",
        "Unit 8 课文课件",
        "听力材料",
        "口语练习资料",
        "四级词汇表",
    ],
    "经济学原理": [
        "第一章 导言课件",
        "第二章 需求与供给课件",
        "第三章 消费者行为理论课件",
        "第四章 生产理论课件",
        "第五章 成本理论课件",
        "第六章 市场结构课件",
        "第七章 要素市场课件",
        "案例分析资料",
    ],
    "管理学原理": [
        "第一章 管理与管理学课件",
        "第二章 管理思想的发展课件",
        "第三章 管理的基本原理课件",
        "第四章 决策课件",
        "第五章 计划课件",
        "第六章 组织课件",
        "第七章 领导课件",
        "第八章 控制课件",
        "案例库",
    ],
}


def generate_random_name():
    prefix = random.choice(STUDENT_PREFIXES)
    suffix = random.choice(STUDENT_SUFFIXES)
    if random.random() > 0.5:
        suffix2 = random.choice(STUDENT_SUFFIXES)
        return prefix + suffix + suffix2
    return prefix + suffix


def generate_random_ip():
    return f"192.168.{random.randint(1, 10)}.{random.randint(1, 254)}"


def generate_file_size(file_type):
    size_ranges = {
        'pdf': (100 * 1024, 5 * 1024 * 1024),
        'ppt': (500 * 1024, 10 * 1024 * 1024),
        'pptx': (500 * 1024, 10 * 1024 * 1024),
        'doc': (100 * 1024, 3 * 1024 * 1024),
        'docx': (100 * 1024, 3 * 1024 * 1024),
        'xls': (50 * 1024, 2 * 1024 * 1024),
        'xlsx': (50 * 1024, 2 * 1024 * 1024),
        'zip': (1 * 1024 * 1024, 50 * 1024 * 1024),
        'rar': (1 * 1024 * 1024, 50 * 1024 * 1024),
        'mp4': (50 * 1024 * 1024, 500 * 1024 * 1024),
        'avi': (50 * 1024 * 1024, 500 * 1024 * 1024),
        'png': (50 * 1024, 500 * 1024),
        'jpg': (50 * 1024, 500 * 1024),
        'txt': (1 * 1024, 100 * 1024),
    }
    min_size, max_size = size_ranges.get(file_type, (1 * 1024, 10 * 1024 * 1024))
    return random.randint(min_size, max_size)


def generate_sample_data(seed=None):
    if seed is not None:
        random.seed(seed)
    
    print("开始初始化数据库...")
    init_db()
    
    print("开始生成课程数据...")
    course_ids = {}
    for course in COURSES_DATA:
        cid = add_course(course["name"], course["department"])
        course_ids[course["name"]] = cid
    print(f"  生成了 {len(course_ids)} 门课程")
    
    print("开始生成教师数据...")
    teacher_ids = []
    for teacher in TEACHERS_DATA:
        tid = add_teacher(teacher["name"], teacher["department"])
        teacher_ids.append({"id": tid, "name": teacher["name"], "dept": teacher["department"]})
    print(f"  生成了 {len(teacher_ids)} 位教师")
    
    print("开始生成学生数据...")
    student_ids = []
    used_names = set()
    for _ in range(150):
        while True:
            name = generate_random_name()
            if name not in used_names:
                used_names.add(name)
                break
        student_code = f"2023{random.randint(10000, 99999)}"
        class_name = random.choice(CLASSES)
        sid = add_student(name, student_code, class_name)
        student_ids.append({"id": sid, "name": name, "code": student_code, "class": class_name})
    print(f"  生成了 {len(student_ids)} 位学生")
    
    print("开始生成资源数据...")
    resource_ids = []
    teacher_to_courses = {}
    for teacher in teacher_ids:
        eligible_courses = [c for c in COURSES_DATA if c["department"] == teacher["dept"]]
        if not eligible_courses:
            eligible_courses = COURSES_DATA
        assigned_courses = random.sample(eligible_courses, min(2, len(eligible_courses)))
        teacher_to_courses[teacher["id"]] = [c["name"] for c in assigned_courses]
    
    for course_name, course_resources in RESOURCE_NAMES.items():
        course_id = course_ids.get(course_name)
        if not course_id:
            continue
        
        assigned_teachers = [t for t in teacher_ids if course_name in teacher_to_courses.get(t["id"], [])]
        if not assigned_teachers:
            assigned_teachers = random.sample(teacher_ids, 1)
        
        for resource_name in course_resources:
            teacher = random.choice(assigned_teachers)
            file_type = random.choice(["pdf", "ppt", "pptx", "doc", "docx"])
            file_size = generate_file_size(file_type)
            
            days_ago = random.randint(1, 180)
            upload_time = (datetime.now() - timedelta(days=days_ago)).strftime("%Y-%m-%d %H:%M:%S")
            
            rid = add_resource(
                resource_name=resource_name,
                course_id=course_id,
                teacher_id=teacher["id"],
                file_type=file_type,
                file_size=file_size,
                upload_time=upload_time
            )
            resource_ids.append({
                "id": rid,
                "name": resource_name,
                "course_id": course_id,
                "course_name": course_name,
                "file_type": file_type,
                "file_size": file_size
            })
    print(f"  生成了 {len(resource_ids)} 个资源")
    
    print("开始生成下载记录...")
    download_count = 0
    
    base_time = datetime.now() - timedelta(days=90)
    
    for student in student_ids:
        courses_taken = random.sample(list(course_ids.keys()), random.randint(4, 8))
        
        for course_name in courses_taken:
            course_resources = [r for r in resource_ids if r["course_name"] == course_name]
            if not course_resources:
                continue
            
            resources_to_download = random.sample(course_resources, min(random.randint(2, len(course_resources)), len(course_resources)))
            
            for resource in resources_to_download:
                for _ in range(random.randint(1, 2)):
                    days_offset = random.randint(0, 89)
                    hours_offset = random.randint(0, 23)
                    minutes_offset = random.randint(0, 59)
                    
                    download_time = base_time + timedelta(
                        days=days_offset,
                        hours=hours_offset,
                        minutes=minutes_offset
                    )
                    
                    ip_address = generate_random_ip()
                    
                    add_download(
                        resource_id=resource["id"],
                        student_id=student["id"],
                        download_time=download_time.strftime("%Y-%m-%d %H:%M:%S"),
                        ip_address=ip_address
                    )
                    download_count += 1
    
    print("开始生成异常测试数据...")
    
    abnormal_info = {
        "short_time_burst": {},
        "repeated_download": {},
        "high_volume_anomaly": {},
        "large_file_high_freq": {}
    }
    
    print("\n  [TEST_CASE_1] 生成短时间内大量下载的异常数据...")
    burst_student = student_ids[0]
    burst_resources = resource_ids[:20]
    
    burst_start_time = datetime.now() - timedelta(minutes=5)
    for i, resource in enumerate(burst_resources):
        download_time = burst_start_time + timedelta(seconds=i * 30)
        add_download(
            resource_id=resource["id"],
            student_id=burst_student["id"],
            download_time=download_time.strftime("%Y-%m-%d %H:%M:%S"),
            ip_address="192.168.1.100"
        )
        download_count += 1
    
    abnormal_info["short_time_burst"] = {
        "student_name": burst_student["name"],
        "student_id": burst_student["code"],
        "download_count": len(burst_resources),
        "time_window_minutes": 10
    }
    print(f"    学生: {burst_student['name']} ({burst_student['code']})")
    print(f"    下载次数: {len(burst_resources)} 次 (10分钟内)")
    
    print("\n  [TEST_CASE_2] 生成重复下载同一资源的异常数据...")
    repeated_student = student_ids[1]
    repeated_resource = resource_ids[0]
    
    for i in range(10):
        hours_offset = i * 24
        download_time = datetime.now() - timedelta(hours=hours_offset)
        add_download(
            resource_id=repeated_resource["id"],
            student_id=repeated_student["id"],
            download_time=download_time.strftime("%Y-%m-%d %H:%M:%S"),
            ip_address=generate_random_ip()
        )
        download_count += 1
    
    abnormal_info["repeated_download"] = {
        "student_name": repeated_student["name"],
        "student_id": repeated_student["code"],
        "resource_name": repeated_resource["name"],
        "download_count": 10
    }
    print(f"    学生: {repeated_student['name']} ({repeated_student['code']})")
    print(f"    资源: {repeated_resource['name']}")
    print(f"    下载次数: 10 次")
    
    print("\n  [TEST_CASE_3] 生成高下载量且独立学生占比低的异常数据（模拟刷量）...")
    high_volume_resource = resource_ids[5]
    
    small_student_group = student_ids[2:7]
    
    for i in range(250):
        student = random.choice(small_student_group)
        hours_offset = random.randint(0, 240)
        download_time = datetime.now() - timedelta(hours=hours_offset)
        add_download(
            resource_id=high_volume_resource["id"],
            student_id=student["id"],
            download_time=download_time.strftime("%Y-%m-%d %H:%M:%S"),
            ip_address=generate_random_ip()
        )
        download_count += 1
    
    abnormal_info["high_volume_anomaly"] = {
        "resource_name": high_volume_resource["name"],
        "total_downloads": 250,
        "unique_students": len(small_student_group),
        "uniqueness_ratio": len(small_student_group) / 250
    }
    print(f"    资源: {high_volume_resource['name']}")
    print(f"    总下载量: 250 次")
    print(f"    独立学生数: {len(small_student_group)} 人")
    print(f"    独立学生占比: {len(small_student_group)/250:.2%}")
    
    print("\n  [TEST_CASE_4] 生成大文件高频下载的异常数据...")
    large_file_course_id = course_ids["程序设计基础"]
    large_file_teacher_id = teacher_ids[3]["id"]
    
    large_file_size = 100 * 1024 * 1024
    large_rid = add_resource(
        resource_name="【测试专用】教学视频_第5章_完整录像",
        course_id=large_file_course_id,
        teacher_id=large_file_teacher_id,
        file_type="mp4",
        file_size=large_file_size,
        upload_time=(datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d %H:%M:%S")
    )
    
    large_file_students = student_ids[10:25]
    
    high_freq_start = datetime.now() - timedelta(hours=12)
    for i in range(15):
        student = random.choice(large_file_students)
        download_time = high_freq_start + timedelta(minutes=i * 30)
        add_download(
            resource_id=large_rid,
            student_id=student["id"],
            download_time=download_time.strftime("%Y-%m-%d %H:%M:%S"),
            ip_address=generate_random_ip()
        )
        download_count += 1
    
    abnormal_info["large_file_high_freq"] = {
        "resource_name": "【测试专用】教学视频_第5章_完整录像",
        "file_size_mb": large_file_size / (1024 * 1024),
        "download_count": 15,
        "time_window_hours": 24
    }
    print(f"    资源: 【测试专用】教学视频_第5章_完整录像")
    print(f"    文件大小: {large_file_size/(1024*1024):.0f} MB")
    print(f"    24小时内下载次数: 15 次")
    
    print(f"\n{'='*60}")
    print("数据生成完成！")
    print(f"{'='*60}")
    print(f"  - 课程: {len(course_ids)} 门")
    print(f"  - 教师: {len(teacher_ids)} 位")
    print(f"  - 学生: {len(student_ids)} 位")
    print(f"  - 资源: {len(resource_ids) + 1} 个 (含1个测试大文件)")
    print(f"  - 下载记录: {download_count} 条")
    print(f"\n测试用例摘要:")
    print("  [TEST_CASE_1] 短时间大量下载: 1个学生10分钟内下载20次")
    print("  [TEST_CASE_2] 重复下载: 1个学生对同一资源下载10次")
    print("  [TEST_CASE_3] 高下载量低独立性: 1个资源被250次下载，但只有5个独立学生")
    print("  [TEST_CASE_4] 大文件高频下载: 100MB视频24小时内被下载15次")
    
    return abnormal_info


def generate_test_data_for_unit_tests():
    random.seed(42)
    
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    
    init_db()
    
    course_id = add_course("测试课程", "测试系")
    teacher_id = add_teacher("测试老师", "测试系")
    
    student1_id = add_student("测试学生A", "S001", "测试班1")
    student2_id = add_student("测试学生B", "S002", "测试班1")
    student3_id = add_student("测试学生C", "S003", "测试班2")
    student4_id = add_student("测试学生D", "S004", "测试班2")
    
    resource1_id = add_resource("资料1", course_id, teacher_id, "pdf", 1 * 1024 * 1024)
    resource2_id = add_resource("资料2", course_id, teacher_id, "ppt", 2 * 1024 * 1024)
    resource3_id = add_resource("资料3", course_id, teacher_id, "docx", 500 * 1024)
    large_resource_id = add_resource("大文件视频", course_id, teacher_id, "mp4", 100 * 1024 * 1024)
    
    base_time = datetime.now()
    
    test_data = {
        "course_stats": {
            "expected": {
                "total_downloads": 0,
                "unique_students": 0
            }
        },
        "resource_ranking": {
            "expected": []
        },
        "student_activity": {
            "expected": []
        },
        "anomalies": {
            "short_time_burst": [],
            "repeated_download": [],
            "high_volume": [],
            "large_file_high_freq": []
        }
    }
    
    for s_id in [student1_id, student2_id, student3_id]:
        for r_id in [resource1_id, resource2_id]:
            for _ in range(2):
                days_offset = random.randint(0, 30)
                download_time = base_time - timedelta(days=days_offset)
                add_download(
                    resource_id=r_id,
                    student_id=s_id,
                    download_time=download_time.strftime("%Y-%m-%d %H:%M:%S")
                )
                test_data["course_stats"]["expected"]["total_downloads"] += 1
    
    test_data["course_stats"]["expected"]["unique_students"] = 3
    
    print("生成短时间大量下载测试数据...")
    burst_start = base_time - timedelta(minutes=5)
    for i in range(18):
        download_time = burst_start + timedelta(seconds=i * 20)
        add_download(
            resource_id=resource1_id if i % 2 == 0 else resource2_id,
            student_id=student4_id,
            download_time=download_time.strftime("%Y-%m-%d %H:%M:%S")
        )
    test_data["anomalies"]["short_time_burst"].append({
        "student_name": "测试学生D",
        "student_id": "S004",
        "expected_count": 18
    })
    
    print("生成重复下载测试数据...")
    for i in range(8):
        download_time = base_time - timedelta(days=i)
        add_download(
            resource_id=resource3_id,
            student_id=student1_id,
            download_time=download_time.strftime("%Y-%m-%d %H:%M:%S")
        )
    test_data["anomalies"]["repeated_download"].append({
        "student_name": "测试学生A",
        "student_id": "S001",
        "resource_name": "资料3",
        "expected_count": 8
    })
    
    print("生成高下载量低独立性测试数据...")
    for i in range(220):
        download_time = base_time - timedelta(hours=random.randint(0, 168))
        add_download(
            resource_id=resource1_id,
            student_id=student1_id if i % 3 == 0 else student2_id,
            download_time=download_time.strftime("%Y-%m-%d %H:%M:%S")
        )
    test_data["anomalies"]["high_volume"].append({
        "resource_name": "资料1",
        "total_downloads": 220,
        "unique_students": 2,
        "expected_uniqueness_ratio": 2 / 220
    })
    
    print("生成大文件高频下载测试数据...")
    high_freq_start = base_time - timedelta(hours=10)
    for i in range(12):
        download_time = high_freq_start + timedelta(minutes=i * 45)
        add_download(
            resource_id=large_resource_id,
            student_id=student1_id if i % 2 == 0 else student2_id,
            download_time=download_time.strftime("%Y-%m-%d %H:%M:%S")
        )
    test_data["anomalies"]["large_file_high_freq"].append({
        "resource_name": "大文件视频",
        "file_size_mb": 100,
        "download_count": 12
    })
    
    print("\n单元测试数据生成完成！")
    return test_data


if __name__ == "__main__":
    generate_sample_data(seed=42)
