# 课程资料下载统计工具

一个用于统计和分析课程资料下载情况的本地命令行工具，帮助老师了解哪些课件资料被学生下载得比较多，并能识别异常下载行为。

## 功能特性

### 数据记录字段
系统记录以下完整信息：

| 字段 | 说明 | 示例 |
|------|------|------|
| 资料名称 | 下载的课件/资料名称 | 第一章 函数与极限课件 |
| 课程名 | 所属课程名称 | 高等数学 |
| 上传老师 | 上传该资料的教师 | 张教授 |
| 下载学生 | 下载的学生姓名 | 张三 |
| 下载时间 | 具体下载时间 | 2026-04-15 14:30:25 |
| 文件类型 | 资料文件格式 | pdf |
| 文件大小 | 资料文件大小 | 2.5 MB |
| IP地址 | 下载来源IP | 192.168.1.100 |

### 统计功能

#### 1. 课程维度下载量统计
按课程统计下载情况，帮助了解各课程资源的受欢迎程度：

**统计口径：**
- **总下载次数**：该课程下所有资源的累计下载次数
- **独立学生数**：下载过该课程资源的不同学生数量
- **资源数**：该课程下被下载过的资源总数
- **人均下载次数**：总下载次数 / 独立学生数
- **总下载流量**：所有下载记录的文件大小总和

#### 2. 资料热度排行榜
按下载次数对所有资料进行排名，识别最受欢迎的课件：

**统计口径：**
- **下载次数**：该资源被下载的总次数
- **独立学生数**：下载过该资源的不同学生数量
- **热度评分**：下载次数 * 0.7 + 独立学生数 * 0.3

#### 3. 学生下载活跃度
统计每个学生的下载行为，识别活跃学生：

**统计口径：**
- **总下载次数**：该学生累计下载次数
- **下载资源数**：下载过的不同资源数量
- **涉及课程数**：下载资源所属的不同课程数量
- **活跃天数跨度**：第一次下载到最后一次下载的天数
- **日均下载次数**：总下载次数 / 活跃天数

#### 4. 文件类型统计
按文件类型统计下载分布：

**统计口径：**
- **下载次数**：该类型文件的累计下载次数
- **资源数**：该类型的不同资源数量
- **总大小**：该类型文件的总下载流量
- **占比**：该类型下载次数占总下载次数的百分比

#### 5. 每日下载趋势
近30天的下载量变化趋势：

**统计口径：**
- **按日期分组**：统计每天的下载次数
- **独立学生数**：当天下载的不同学生数量
- **资源数**：当天被下载的不同资源数量

### 异常检测功能

异常检测帮助识别潜在的异常下载行为，如脚本批量下载、恶意刷量等。

---

#### 异常类型 1：短时间内大量下载

**检测规则：**
- 时间窗口：10分钟
- 阈值：同一学生在时间窗口内下载超过15次

**说明：**
正常情况下，学生不会在短时间内大量下载不同资源。这种行为可能表示：
- 使用脚本/爬虫批量下载
- 账号被盗用
- 恶意下载行为

**数据结构：**
```python
{
    'type': 'short_time_burst',
    'severity': 'high',
    'student_name': '学生姓名',
    'student_id_code': '学号',
    'class_name': '班级',
    'time_window_minutes': 10,
    'download_count': 检测到的下载次数,
    'unique_resources_count': 涉及的不同资源数,
    'time_window_start': '时间窗口开始时间',
    'time_window_end': '时间窗口结束时间',
    'threshold': 15,
    'downloads': [...]  # 具体的下载记录
}
```

---

#### 异常类型 2：重复下载同一资源

**检测规则：**
- 阈值：同一学生对同一资源下载超过5次

**说明：**
正常情况下，学生下载一次资源即可。重复下载可能表示：
- 网络问题导致重复下载
- 学生频繁查看同一资料
- 测试/调试行为
- 异常脚本行为

**数据结构：**
```python
{
    'type': 'repeated_download',
    'severity': 'medium',
    'student_name': '学生姓名',
    'student_id_code': '学号',
    'class_name': '班级',
    'resource_name': '资源名称',
    'course_name': '课程名称',
    'teacher_name': '上传教师',
    'file_type': '文件类型',
    'file_size': 文件大小(字节),
    'download_count': 下载次数,
    'threshold': 5,
    'first_download': '第一次下载时间',
    'last_download': '最后一次下载时间',
    'days_span': 时间跨度(天),
    'avg_days_between': 平均间隔天数
}
```

---

#### 异常类型 3：高下载量且独立学生占比低

**检测规则：**
- 条件1：总下载次数 >= 200次
- 条件2：独立学生占比 < 30%（独立学生数 / 总下载次数）

**说明：**
正常热门资源应该有大量不同的学生下载。如果下载量很高但独立学生很少，可能表示：
- 少数学生使用脚本反复下载（刷量）
- 账号共享或恶意行为
- 测试数据异常

**重要说明：**
- 只满足"下载量>=200"但"独立学生占比>=30%"的资源会被标记为**正常热门资源**，不会报警
- 只有同时满足两个条件才会被标记为异常

**数据结构：**
```python
{
    'type': 'high_volume_resource',
    'severity': 'medium',
    'resource_name': '资源名称',
    'course_name': '课程名称',
    'teacher_name': '上传教师',
    'file_type': '文件类型',
    'file_size': 文件大小(字节),
    'download_count': 总下载次数,
    'unique_students': 独立学生数,
    'uniqueness_ratio': 独立学生占比(0.0-1.0),
    'download_ratio': 占总下载量比例,
    'threshold_downloads': 200,
    'threshold_uniqueness': 0.3,
    'is_anomaly': True/False,  # 关键判断
    'anomaly_reason': '异常原因说明'
}
```

---

#### 异常类型 4：大文件高频下载

**检测规则：**
- 条件1：文件大小 >= 50MB
- 条件2：24小时内下载次数 >= 10次

**说明：**
大视频文件、压缩包等通常不会被频繁下载。高频下载可能表示：
- 异常流量消耗
- 脚本批量下载
- 账号异常行为

**数据结构：**
```python
{
    'type': 'large_file_high_frequency',
    'severity': 'high',
    'resource_name': '资源名称',
    'course_name': '课程名称',
    'teacher_name': '上传教师',
    'file_type': '文件类型',
    'file_size_mb': 文件大小(MB),
    'large_file_threshold_mb': 50,
    'time_window_hours': 24,
    'download_count': 下载次数,
    'threshold_downloads': 10,
    'unique_students_count': 独立学生数,
    'total_data_transferred_mb': 总流量(MB),
    'time_window_start': '时间窗口开始',
    'time_window_end': '时间窗口结束',
    'downloads': [...]  # 具体下载记录
}
```

---

### 异常等级说明

| 等级 | 说明 | 建议动作 |
|------|------|----------|
| high（高） | 明显异常行为 | 立即核查，可能涉及账号安全或恶意行为 |
| medium（中） | 潜在异常或需关注 | 进一步观察，确认是否为正常行为 |
| low（低） | 轻微异常 | 记录日志，定期回顾 |

---

## 项目结构

```
course_resource_download_monitor/
├── config.py              # 配置文件（阈值、统计口径定义）
├── database.py            # 数据库连接和初始化
├── models.py              # 数据模型（增删改查操作）
├── statistics.py          # 统计功能模块
├── anomaly_detection.py   # 异常检测模块
├── sample_data.py         # 示例数据生成器
├── test_verification.py   # 可复现测试脚本
├── main.py                # 交互式命令行入口
├── run_report.py          # 非交互式完整报告
└── course_downloads.db    # SQLite 数据库文件（运行后生成）
```

## 快速开始

### 环境要求
- Python 3.7+
- 无需额外依赖（使用标准库 sqlite3）

### 启动命令

#### 1. 生成示例数据
```bash
cd course_resource_download_monitor
python sample_data.py
```
这会生成包含4个预设测试用例的完整数据集。

#### 2. 交互式使用
```bash
python main.py
```
菜单选项：
- 1. 生成示例数据
- 2. 查看课程维度下载量统计
- 3. 查看资料热度排行榜
- 4. 查看学生下载活跃度
- 5. 查看文件类型统计
- 6. 查看近30天下载趋势
- 7. 异常检测报告
- 8. 查看最近下载记录
- 9. 运行完整统计报告
- 0. 退出

#### 3. 直接生成完整报告
```bash
python run_report.py
```

#### 4. 运行验证测试
```bash
python test_verification.py
```
这会运行所有可复现的测试用例，输出通过/失败结果。

## 数据库文件位置

默认数据库文件：
```
./course_downloads.db
```

可以在 `config.py` 中修改：
```python
DB_PATH = "course_downloads.db"
```

## 配置说明

### 异常阈值配置（config.py）

```python
ANOMALY_THRESHOLDS = {
    "short_time_burst": {
        "description": "同一学生短时间内大量下载",
        "time_window_minutes": 10,      # 时间窗口：10分钟
        "max_downloads": 15,             # 超过15次视为异常
        "severity": "high"
    },
    "repeated_download": {
        "description": "同一学生对同一资源重复下载",
        "max_repeats": 5,                # 超过5次视为异常
        "severity": "medium"
    },
    "high_volume_resource": {
        "description": "单个资源整体下载量异常高",
        "min_downloads": 200,            # 下载量>=200才检查
        "uniqueness_ratio_threshold": 0.3, # 独立学生占比<30%视为异常
        "severity": "medium"
    },
    "large_file_high_frequency": {
        "description": "大文件被高频下载",
        "large_file_threshold_mb": 50,   # 大于50MB视为大文件
        "min_downloads_in_window": 10,   # 24小时内超过10次视为异常
        "time_window_hours": 24,
        "severity": "high"
    }
}
```

## 测试用例

### 预设测试用例（sample_data.py）

运行 `python sample_data.py` 会自动生成以下4个测试用例：

| 测试用例 | 描述 | 预期检测结果 |
|---------|------|-------------|
| TEST_CASE_1 | 1个学生10分钟内下载20次 | 应检测为 short_time_burst 异常 |
| TEST_CASE_2 | 1个学生对同一资源下载10次 | 应检测为 repeated_download 异常 |
| TEST_CASE_3 | 1个资源被250次下载，但只有5个独立学生 | 应检测为 high_volume_resource 异常（独立学生占比2% < 30%） |
| TEST_CASE_4 | 100MB视频24小时内被下载15次 | 应检测为 large_file_high_frequency 异常 |

### 运行验证测试

```bash
python test_verification.py
```

测试脚本会：
1. 生成可复现的测试数据（固定随机种子）
2. 验证课程统计结果
3. 验证资料热度排行
4. 验证学生活跃度统计
5. 验证文件类型统计
6. 验证所有4种异常检测类型

测试输出示例：
```
================================================================================
                    课程资料下载统计工具 - 验证测试
================================================================================

[TEST_01] 生成可复现测试数据
--------------------------------------------------------------------------------
- 创建课程: 测试课程
- 创建教师: 测试老师
- 创建学生: 4人
- 创建资源: 4个
- 生成下载记录: 300+条

[TEST_02] 验证课程统计
--------------------------------------------------------------------------------
✓ 课程统计数量正确
✓ 课程下载次数正确
✓ 独立学生数正确

[TEST_03] 验证资料热度排行
--------------------------------------------------------------------------------
✓ 资料排行按下载次数降序排列
✓ 热门资源排名正确

[TEST_04] 验证学生活跃度
--------------------------------------------------------------------------------
✓ 学生活跃度按下载次数降序排列
✓ 活跃学生排名正确

[TEST_05] 验证文件类型统计
--------------------------------------------------------------------------------
✓ 文件类型统计数量正确
✓ PDF类型下载统计正确

[TEST_06] 验证异常检测 - 短时间大量下载
--------------------------------------------------------------------------------
✓ 检测到短时间大量下载异常
✓ 异常学生正确: 测试学生D
✓ 下载次数 >= 阈值 (18 >= 15)

[TEST_07] 验证异常检测 - 重复下载
--------------------------------------------------------------------------------
✓ 检测到重复下载异常
✓ 异常学生正确: 测试学生A
✓ 下载次数 >= 阈值 (8 >= 5)

[TEST_08] 验证异常检测 - 高下载量低独立性
--------------------------------------------------------------------------------
✓ 检测到高下载量资源
✓ 资源名称正确: 资料1
✓ 独立学生占比异常 (0.89% < 30%)
✓ is_anomaly 标记为 True

[TEST_09] 验证异常检测 - 大文件高频下载
--------------------------------------------------------------------------------
✓ 检测到大文件高频下载异常
✓ 文件大小 >= 阈值 (100.00 MB >= 50 MB)
✓ 下载次数 >= 阈值 (12 >= 10)

================================================================================
                              测试结果汇总
================================================================================

[PASS] TEST_01: 生成可复现测试数据
[PASS] TEST_02: 验证课程统计
[PASS] TEST_03: 验证资料热度排行
[PASS] TEST_04: 验证学生活跃度
[PASS] TEST_05: 验证文件类型统计
[PASS] TEST_06: 验证异常检测 - 短时间大量下载
[PASS] TEST_07: 验证异常检测 - 重复下载
[PASS] TEST_08: 验证异常检测 - 高下载量低独立性
[PASS] TEST_09: 验证异常检测 - 大文件高频下载

================================================================================
                           全部 9 个测试通过 ✓
================================================================================
```

## 扩展开发

### 添加新的统计指标
在 `statistics.py` 中添加新函数，遵循现有模式。

### 调整异常检测规则
在 `config.py` 中修改阈值，或在 `anomaly_detection.py` 中添加新的检测函数。

### 集成到现有系统
1. 修改 `models.py` 中的数据插入逻辑
2. 保持数据库表结构不变，或根据需要扩展
3. 统计和异常检测模块可以直接复用

## 数据库表结构

```sql
-- 课程表
CREATE TABLE courses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    course_name TEXT NOT NULL UNIQUE,
    department TEXT
);

-- 教师表
CREATE TABLE teachers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    teacher_name TEXT NOT NULL,
    department TEXT
);

-- 学生表
CREATE TABLE students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_name TEXT NOT NULL,
    student_id TEXT UNIQUE,
    class_name TEXT
);

-- 资源表
CREATE TABLE resources (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    resource_name TEXT NOT NULL,
    course_id INTEGER,
    teacher_id INTEGER,
    file_type TEXT,
    file_size INTEGER,
    upload_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (course_id) REFERENCES courses (id),
    FOREIGN KEY (teacher_id) REFERENCES teachers (id)
);

-- 下载记录表
CREATE TABLE download_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    resource_id INTEGER,
    student_id INTEGER,
    download_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    ip_address TEXT,
    FOREIGN KEY (resource_id) REFERENCES resources (id),
    FOREIGN KEY (student_id) REFERENCES students (id)
);
```

## 许可证

本工具仅供学习和内部使用。
