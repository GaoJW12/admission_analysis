# 项目二：复试信息数据分析系统

> 基于项目一爬取的宁夏4所高校研究生复试录取数据，进行全面的统计分析与可视化，挖掘复试规律，为考生提供数据支撑。

---

## 📋 目录

- [项目背景](#-项目背景)
- [功能概览](#-功能概览)
- [技术栈](#-技术栈)
- [项目结构](#-项目结构)
- [数据说明](#-数据说明)
- [模块详解](#-模块详解)
  - [data_loader.py — 数据加载](#1-data_loaderpy--数据加载)
  - [data_cleaner.py — 数据清洗](#2-data_cleanerpy--数据清洗)
  - [data_analyzer.py — 数据分析](#3-data_analyzerpy--数据分析)
  - [data_visualizer.py — 数据可视化](#4-data_visualizerpy--数据可视化)
  - [report_generator.py — 报告生成](#5-report_generatorpy--报告生成)
  - [main.py — 主程序](#6-mainpy--主程序)
- [快速开始](#-快速开始)
- [运行流程详解](#-运行流程详解)
- [输出结果说明](#-输出结果说明)
- [核心统计指标](#-核心统计指标)
- [数据可视化详解](#-数据可视化详解)
- [分析报告说明](#-分析报告说明)
- [常见问题](#-常见问题)
- [代码扩展指南](#-代码扩展指南)
- [与其他项目的关系](#-与其他项目的关系)
- [复试模拟问答](#-复试模拟问答)

---

## 🎯 项目背景

本项目是三个子项目中的**第二个**，承接项目一（爬虫系统）的输出数据，进行深度分析。

**项目定位：** 将原始的爬取数据转化为有价值的分析洞察，通过统计分析和可视化，帮助考生了解：

- 各高校录取规模和竞争程度
- 各专业分数线分布特征
- 不同层次高校的差异
- 报考策略参考

**分析对象：** 宁夏4所高校的研究生复试数据

- 宁夏大学（211/双一流）
- 北方民族大学（国家民委直属）
- 宁夏医科大学（省属重点）
- 宁夏师范学院（普通本科）

---

## ✨ 功能概览

| 功能模块  | 说明                | 输出        |
| ----- | ----------------- | --------- |
| 数据加载  | 自动识别并加载最佳数据源      | DataFrame |
| 数据清洗  | 去重、填补缺失值、修正异常值    | 干净数据      |
| 统计分析  | 7个维度的深度分析         | 分析结果字典    |
| 数据可视化 | 8张高清图表（DPI 300）   | PNG图片     |
| 报告生成  | 结构化Markdown格式分析报告 | .md文件     |

---

## 🔧 技术栈

| 库          | 版本要求    | 用途          |
| ---------- | ------- | ----------- |
| Python     | 3.7+    | 运行环境        |
| pandas     | ≥1.3.0  | 数据处理与分析     |
| numpy      | ≥1.21.0 | 数值计算        |
| matplotlib | ≥3.4.0  | 基础绘图        |
| seaborn    | ≥0.11.0 | 高级统计图表      |
| scipy      | ≥1.7.0  | 科学计算（相关性分析） |

---

## 📁 项目结构

```
admission_analysis/
├── main.py                    # 主程序入口（运行这个就够了）
│
├── data_loader.py             # 第1步：数据加载模块
├── data_cleaner.py            # 第2步：数据清洗模块
├── data_analyzer.py           # 第3步：数据分析模块
├── data_visualizer.py         # 第4步：数据可视化模块
├── report_generator.py        # 第5步：报告生成模块
│
├── requirements.txt           # 依赖包列表
├── README.md                  # 项目说明（本文件）
├── PROJECT_SUMMARY.md         # 项目总结
│
├── analysis_report.md         # 分析报告（运行后自动生成）
│
├── charts/                    # 图表目录（运行后自动生成）
│   ├── 01_学校录取名额对比.png
│   ├── 02_学校分数线分布.png
│   ├── 03_专业类别对比.png
│   ├── 04_分数线分布.png
│   ├── 05_录取名额分布.png
│   ├── 06_分数线与录取名额关系.png
│   ├── 07_学校层次对比.png
│   └── 08_学校专业分数热力图.png
│
└── logs/                      # 日志目录（运行后自动生成）
    └── analysis.log
```

---

## 📊 数据说明

### 数据来源

本项目直接读取项目一的输出数据，支持三种格式（按优先级自动选择）：

| 优先级    | 数据源       | 路径                                   |
| ------ | --------- | ------------------------------------ |
| 1（最优先） | SQLite数据库 | `../data/grad_admission.db`          |
| 2      | CSV文件     | `../output/grad_admission_data.csv`  |
| 3      | JSON文件    | `../output/grad_admission_data.json` |

### 数据字段说明

| 字段名                | 类型  | 说明       | 示例       |
| ------------------ | --- | -------- | -------- |
| `school`           | str | 学校名称     | 宁夏大学     |
| `category`         | str | 学校类别     | 211/双一流  |
| `major`            | str | 专业名称     | 计算机科学与技术 |
| `enrollment_quota` | int | 录取名额（人数） | 25       |
| `score_line`       | int | 复试分数线    | 320      |
| `remarks`          | str | 备注信息     | 含推免      |

### 清洗后新增字段

| 字段名                    | 类型       | 说明     | 取值          |
| ---------------------- | -------- | ------ | ----------- |
| `school_level`         | str      | 学校层次分类 | A类/B类/C类/D类 |
| `score_level`          | category | 分数线等级  | 低/中低/中/中高/高 |
| `quota_level`          | category | 录取名额等级 | 少/中/多/很多    |
| `major_category`       | str      | 专业大类   | 计算机类/医学类等   |
| `admission_rate_proxy` | float    | 录取率近似值 | 0.0~1.0     |

---

## 🔍 模块详解

### 1. `data_loader.py` — 数据加载

**职责：** 从项目一的输出中读取数据，统一转换为 pandas DataFrame。

#### 类：`DataLoader`

```python
loader = DataLoader(data_path='../')  # data_path 指向项目一的根目录
df = loader.load_data()               # 自动选择最佳数据源加载
loader.display_data_info(df)          # 打印数据基本信息
```

#### 核心方法

| 方法名                     | 功能                                         | 返回值              |
| ----------------------- | ------------------------------------------ | ---------------- |
| `load_from_sqlite()`    | 从SQLite数据库读取，执行 `SELECT * FROM admissions` | DataFrame 或 None |
| `load_from_csv()`       | 从CSV文件读取，使用 `utf-8-sig` 编码                 | DataFrame 或 None |
| `load_from_json()`      | 从JSON文件读取，解析为DataFrame                     | DataFrame 或 None |
| `load_data()`           | **主方法**，按优先级自动尝试三种来源                       | DataFrame 或 None |
| `display_data_info(df)` | 打印数据形状、列名、前5行、数据类型、缺失值等                    | 无返回              |

#### 加载优先级逻辑

```
尝试 SQLite → 成功则返回
     ↓ 失败
尝试 CSV → 成功则返回
     ↓ 失败
尝试 JSON → 成功则返回
     ↓ 失败
返回 None，程序终止
```

#### 关键实现：为什么优先用 SQLite？

SQLite 是结构化数据库，数据类型更准确、查询更快，而且项目一运行后首先更新的就是数据库。CSV/JSON 是备用方案，适合数据库文件不存在时的回退。

---

### 2. `data_cleaner.py` — 数据清洗

**职责：** 对原始数据进行质量处理，确保分析的准确性。

#### 类：`DataCleaner`

```python
cleaner = DataCleaner(df)       # 传入原始DataFrame（内部会做 copy，不影响原数据）
cleaned_df = cleaner.clean_data()  # 执行完整清洗，返回清洗后的数据
```

#### 清洗流程（按顺序执行）

```
原始数据
  │
  ▼
1. remove_duplicates()       → 删除完全重复的行
  │
  ▼
2. handle_missing_values()   → 填充缺失值（remarks字段填空字符串）
  │
  ▼
3. clean_enrollment_quota()  → 清洗录取名额（异常值用中位数替换）
  │
  ▼
4. clean_score_line()        → 清洗分数线（提取3-4位数字，异常值用均值替换）
  │
  ▼
5. standardize_data_types()  → 统一数据类型（str/int）
  │
  ▼
6. add_derived_fields()      → 添加衍生字段（school_level/score_level/quota_level）
  │
  ▼
清洗完成 → show_cleaning_summary() → 打印清洗摘要
```

#### 核心方法详解

**`clean_enrollment_quota()` — 录取名额清洗**

异常值判断标准：

- `enrollment_quota <= 0`（负数或零）
- `enrollment_quota > 1000`（超过1000明显异常）
- `enrollment_quota` 为 NaN（缺失）

处理方式：用有效数据的中位数填充异常值

**`clean_score_line()` — 分数线清洗**

```python
# 核心正则逻辑：提取3-4位数字
match = re.search(r'\d{3,4}', str(text))
```

异常值判断标准：

- `score_line < 200`（过低，不现实）
- `score_line > 450`（超过满分，异常）
- `score_line` 为 NaN（缺失）

处理方式：用有效数据的均值填充异常值

**`add_derived_fields()` — 衍生字段说明**

| 衍生字段           | 生成逻辑                         |
| -------------- | ---------------------------- |
| `school_level` | 将 `category` 字段映射为 A/B/C/D 类 |
| `score_level`  | 用 `pd.cut` 将分数切分为5个等级区间      |
| `quota_level`  | 用 `pd.cut` 将名额切分为4个等级区间      |

分数等级切分区间：

```
[0, 280)   → 低
[280, 300) → 中低
[300, 320) → 中
[320, 350) → 中高
[350, 400] → 高
```

名额等级切分区间：

```
[0, 15)   → 少
[15, 25)  → 中
[25, 35)  → 多
[35, 100] → 很多
```

---

### 3. `data_analyzer.py` — 数据分析

**职责：** 对清洗后的数据进行7个维度的统计分析，输出结构化分析结果。

#### 类：`DataAnalyzer`

```python
analyzer = DataAnalyzer(cleaned_df)
results = analyzer.analyze_all()   # 返回包含7个键的字典
analyzer.display_results()          # 在控制台打印分析结果
```

#### 分析结果字典结构

```python
{
    'basic_stats':      dict,       # 基本统计指标
    'school_analysis':  DataFrame,  # 学校维度分析
    'major_analysis':   DataFrame,  # 专业类别分析
    'score_analysis':   dict,       # 分数线分析
    'quota_analysis':   dict,       # 录取名额分析
    'correlation':      dict,       # 相关性分析
    'level_analysis':   DataFrame   # 学校层次分析
}
```

#### 7个分析维度详解

**① `basic_statistics()` — 基本统计**

| 指标          | 计算方式                            |
| ----------- | ------------------------------- |
| 总学校数        | `df['school'].nunique()`        |
| 总专业数        | `len(df)`                       |
| 总录取名额       | `df['enrollment_quota'].sum()`  |
| 平均录取名额      | `df['enrollment_quota'].mean()` |
| 平均/最高/最低分数线 | `mean()` / `max()` / `min()`    |
| 分数线标准差      | `df['score_line'].std()`        |

**② `analyze_by_school()` — 学校维度**

使用 `groupby('school').agg()` 聚合，计算每所学校的：

- 专业数（count）
- 录取名额总计/均值/标准差
- 分数线均值/最低/最高

**③ `analyze_by_major()` — 专业类别维度**

先通过关键词匹配将专业分为7个大类：

| 类别   | 匹配关键词       |
| ---- | ----------- |
| 计算机类 | 计算机、软件、人工智能 |
| 医学类  | 医学、药学、护理    |
| 工程类  | 工程、机械、土木    |
| 经管类  | 管理、经济、金融    |
| 文史类  | 文学、语言、历史    |
| 社科类  | 教育、法学、社会    |
| 其他   | 以上均不匹配      |

再按类别统计专业数、录取名额、平均分数线。

**④ `analyze_score_line()` — 分数线分析**

统计量：平均值、中位数、标准差、25分位数、75分位数

分布分析：统计每个分数等级区间（低/中低/中/中高/高）的专业数量

**⑤ `analyze_enrollment_quota()` — 录取名额分析**

统计量：平均值、中位数、标准差、25/75分位数

分布分析：统计每个名额等级（少/中/多/很多）的专业数量

**⑥ `analyze_correlation()` — 相关性分析**

```python
# 使用 pandas 计算皮尔逊相关系数矩阵
correlation = df[['score_line', 'enrollment_quota']].corr()
```

同时计算录取率近似值：

```python
df['admission_rate_proxy'] = df['enrollment_quota'] / (df['enrollment_quota'] + 100)
```

相关性解读标准：

- `r > 0.3`：正相关（分数高的专业名额也多）
- `r < -0.3`：负相关（分数高的专业名额反而少）
- 其他：相关性较弱

**⑦ `analyze_by_level()` — 学校层次分析**

按 `school_level`（A/B/C/D类）分组，对比不同层次的学校数、专业数、平均名额、平均分数线。

---

### 4. `data_visualizer.py` — 数据可视化

**职责：** 生成8张高清图表，每张图表保存为 DPI 300 的 PNG 文件。

#### 类：`DataVisualizer`

```python
visualizer = DataVisualizer(cleaned_df, output_dir='charts')
chart_paths = visualizer.visualize_all()  # 返回8个图表路径的列表
```

#### 全局绘图配置

```python
# 中文字体支持
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False  # 负号正常显示

# 绘图风格
sns.set_style("whitegrid")   # 白色背景+网格
sns.set_palette("husl")      # 色调均匀的配色方案
```

#### 8张图表详解

| 图表编号 | 文件名                 | 图表类型    | 核心内容                      |
| ---- | ------------------- | ------- | ------------------------- |
| 01   | `01_学校录取名额对比.png`   | 柱状图     | 各高校录取名额总量对比，柱顶标注数值        |
| 02   | `02_学校分数线分布.png`    | 箱线图     | 各高校分数线的中位数、四分位数、极值分布      |
| 03   | `03_专业类别对比.png`     | 双轴柱状图   | 左轴录取名额 + 右轴专业数，两组并排       |
| 04   | `04_分数线分布.png`      | 直方图+密度图 | 左图频率分布直方图（含均值线），右图KDE密度曲线 |
| 05   | `05_录取名额分布.png`     | 饼图      | 按名额等级（少/中/多/很多）的占比        |
| 06   | `06_分数线与录取名额关系.png` | 散点图     | 按学校分色，含线性趋势线              |
| 07   | `07_学校层次对比.png`     | 双子图柱状图  | 左：各层次平均名额；右：各层次平均分数线      |
| 08   | `08_学校专业分数热力图.png`  | 热力图     | 学校×专业类别的平均分数线，颜色深浅表示高低    |

#### 图表技术亮点

- **DPI 300** 高清输出，适合PPT和打印
- **双轴图表**（图03）：同时展示两个量纲不同的指标
- **趋势线**（图06）：使用 `np.polyfit` 拟合一次多项式
- **热力图**（图08）：用 `pivot_table` 构建学校×专业矩阵，再用 `seaborn.heatmap` 渲染

---

### 5. `report_generator.py` — 报告生成

**职责：** 将分析结果格式化为结构完整的 Markdown 报告，包含统计表格、分析解读和建议。

#### 类：`ReportGenerator`

```python
generator = ReportGenerator(
    analysis_results,          # DataAnalyzer.analyze_all() 的返回值
    cleaned_df,                # 清洗后的DataFrame
    output_file='analysis_report.md'
)
generator.generate_report()   # 生成并保存报告
```

#### 报告结构

```
宁夏高校研究生复试信息分析报告
    │
    ├── 目录（带锚点链接）
    ├── 执行摘要（核心指标 + 主要结论）
    ├── 数据概览（基本统计表格 + 数据质量说明）
    ├── 学校分析（各高校录取情况表格 + 文字分析）
    ├── 专业分析（各类别对比表格 + 文字分析）
    ├── 分数线分析（统计量表格 + 区间分布 + 文字分析）
    ├── 录取名额分析（统计量表格 + 区间分布 + 文字分析）
    ├── 相关性分析（相关系数 + 解读）
    ├── 主要发现与建议（发现列表 + 报考建议 + 后续方向）
    └── 可视化图表（图表列表）
```

#### 报告生成技术

报告采用**列表累加**方式构建内容：

```python
self.content = []              # 内容列表
self.content.append("## 标题\n")   # 逐步添加各部分
# ...
with open(output_file, 'w', encoding='utf-8') as f:
    f.writelines(self.content)    # 一次性写入文件
```

相关性自动解读逻辑：

```
r > 0.5   → 强正相关
r > 0.3   → 中等正相关
r > 0.1   → 弱正相关
r > -0.1  → 几乎无相关
r > -0.3  → 弱负相关
r > -0.5  → 中等负相关
其他       → 强负相关
```

---

### 6. `main.py` — 主程序

**职责：** 串联所有模块，按顺序执行完整的分析流程。

#### 执行流程

```python
def main():
    # 第1步：数据加载
    loader = DataLoader(data_path='../')
    df = loader.load_data()

    # 第2步：数据清洗
    cleaner = DataCleaner(df)
    cleaned_df = cleaner.clean_data()

    # 第3步：数据分析
    analyzer = DataAnalyzer(cleaned_df)
    analysis_results = analyzer.analyze_all()
    analyzer.display_results()

    # 第4步：数据可视化
    visualizer = DataVisualizer(cleaned_df, output_dir='charts')
    chart_paths = visualizer.visualize_all()

    # 第5步：生成报告
    generator = ReportGenerator(analysis_results, cleaned_df, output_file='analysis_report.md')
    generator.generate_report()
```

#### 日志配置

日志同时输出到两个地方：

```python
handlers=[
    logging.FileHandler('logs/analysis.log', encoding='utf-8'),  # 写入文件
    logging.StreamHandler()                                        # 打印到控制台
]
```

---

## 🚀 快速开始

### 前置条件

确保已经运行过**项目一**，生成了以下任意一个数据文件：

- `../data/grad_admission.db`
- `../output/grad_admission_data.csv`
- `../output/grad_admission_data.json`

### 第一步：安装依赖

在 PyCharm 的 Terminal 中执行（需在项目一的根目录或本目录都可）：

```bash
pip install -r requirements.txt
```

或直接安装：

```bash
pip install pandas numpy matplotlib seaborn scipy
```

### 第二步：进入分析目录

```bash
cd admission_analysis
```

### 第三步：运行主程序

```bash
python main.py
```

**PyCharm 中运行：** 打开 `main.py`，右键 → `Run 'main'`

### 第四步：查看结果

| 结果类型      | 位置                                      |
| --------- | --------------------------------------- |
| 数据分析报告    | `admission_analysis/analysis_report.md` |
| 可视化图表（8张） | `admission_analysis/charts/` 目录         |
| 运行日志      | `admission_analysis/logs/analysis.log`  |

---

## 📈 运行流程详解

运行 `main.py` 后，控制台输出如下：

```
======================================================================
宁夏高校研究生复试信息数据分析系统
======================================================================

【第1步】数据加载
----------------------------------------------------------------------
从SQLite加载了 XX 条记录

============================================================
数据基本信息
============================================================
数据形状: XX 行 × 6 列
列名: ['school', 'category', 'major', 'enrollment_quota', 'score_line', 'remarks']
...

【第2步】数据清洗
----------------------------------------------------------------------
============================================================
数据清洗摘要
============================================================
清洗操作记录:
  1. 添加了3个衍生字段: school_level, score_level, quota_level
清洗后数据:
  总记录数: XX
  缺失值: 0

【第3步】数据分析
----------------------------------------------------------------------
【1】基本统计
  总学校数: 4
  总专业数: XX
  总录取名额: XXX
  ...

【4步】数据可视化
----------------------------------------------------------------------
✅ 成功生成 8 张图表:
   1. 01_学校录取名额对比.png
   2. 02_学校分数线分布.png
   ...

【第5步】生成分析报告
----------------------------------------------------------------------
✅ 分析报告已生成: analysis_report.md

======================================================================
🎉 数据分析完成!
======================================================================
```

**运行时间：** 通常在 10-30 秒内完成（取决于数据量和机器配置）

---

## 📂 输出结果说明

### 1. 分析报告（`analysis_report.md`）

Markdown 格式，可用以下工具打开：

- **PyCharm**：直接打开，支持预览
- **Typora**：实时渲染预览效果最好
- **VS Code**：安装 Markdown Preview Enhanced 插件
- **记事本**：可查看原始文本

### 2. 可视化图表（`charts/` 目录）

8张 PNG 图表，分辨率 DPI 300，适合：

- PPT 演示直接插入
- 打印成报告附图
- 复试时展示成果

### 3. 运行日志（`logs/analysis.log`）

记录每一步的操作时间和结果，格式：

```
2026-03-13 20:27:10,123 - INFO - 开始加载数据
2026-03-13 20:27:10,456 - INFO - 从SQLite加载了 45 条记录
...
```

---

## 📊 核心统计指标

### 基本统计量

| 指标名称  | 含义         | 用途             |
| ----- | ---------- | -------------- |
| 平均值   | 所有数据的算术平均  | 了解整体水平         |
| 中位数   | 排序后中间的值    | 反映典型水平，不受极端值影响 |
| 标准差   | 数据离散程度     | 评估数据波动性        |
| 25分位数 | 25%的数据低于此值 | 了解低分段情况        |
| 75分位数 | 75%的数据低于此值 | 了解高分段情况        |

### 为什么同时看平均值和中位数？

- 如果**平均值 > 中位数**：数据右偏，存在几个高分数线专业把均值拉高
- 如果**平均值 ≈ 中位数**：数据分布对称，均值代表性强
- 如果**平均值 < 中位数**：数据左偏，存在低分数线的专业

---

## 🎨 数据可视化详解

### 为什么选这8种图表？

| 图表          | 选择原因               |
| ----------- | ------------------ |
| 柱状图（01）     | 直观对比各学校绝对数量差异，一目了然 |
| 箱线图（02）     | 同时展示分布中心、扩散程度和异常值  |
| 双轴柱状图（03）   | 同一图中对比两个量纲不同的指标    |
| 直方图+密度图（04） | 直方图看频率，密度图看整体分布形态  |
| 饼图（05）      | 展示各等级占比，适合有限分类     |
| 散点图（06）     | 探索两个连续变量之间的关系和趋势   |
| 子图对比（07）    | 多维度比较不同学校层次        |
| 热力图（08）     | 二维矩阵数据的可视化，颜色直观    |

### 图表技术要点

**箱线图（02）的读法：**

```
     ┌──────┐
 ─── │  箱体 │ ───  ← 须线延伸到最大/最小非异常值
     └──────┘
  中线 = 中位数
  箱体上边 = 75分位数
  箱体下边 = 25分位数
  ○ = 异常值（超过1.5倍IQR）
```

**热力图（08）的读法：**

- 颜色越深（红色）= 分数线越高
- 颜色越浅（黄色）= 分数线越低
- 空白格 = 该学校没有这类专业

---

## 📝 分析报告说明

### 报告各章节含义

| 章节     | 内容              | 适合谁看      |
| ------ | --------------- | --------- |
| 执行摘要   | 核心数字和主要结论，2分钟速览 | 时间紧的人     |
| 数据概览   | 完整统计表格          | 需要具体数字的人  |
| 学校分析   | 各校详细对比          | 在选目标学校的人  |
| 专业分析   | 各类专业对比          | 在选专业的人    |
| 分数线分析  | 分数分布详情          | 评估自己竞争力的人 |
| 录取名额分析 | 名额分布详情          | 评估报考机会的人  |
| 相关性分析  | 分数与名额的关系        | 想了解规律的人   |
| 发现与建议  | 报考策略建议          | 所有备考考生    |

---

## ❓ 常见问题

### Q1：运行报错 `ModuleNotFoundError: No module named 'pandas'`

**原因：** 依赖库未安装

**解决：**

```bash
pip install -r requirements.txt
```

或

```bash
pip install pandas numpy matplotlib seaborn scipy
```

---

### Q2：报错 `数据加载失败`

**原因：** 找不到项目一的数据文件

**检查步骤：**

1. 确认已运行项目一（`../main.py`）

2. 确认以下路径存在任意一个：
   
   - `../data/grad_admission.db`
   - `../output/grad_admission_data.csv`
   - `../output/grad_admission_data.json`

3. 如果路径不对，修改 `main.py` 中的 `data_path` 参数：
   
   ```python
   loader = DataLoader(data_path='你的项目一路径/')
   ```

---

### Q3：图表中文显示乱码（方块）

**原因：** 系统缺少中文字体

**解决：**

Windows 系统通常有 SimHei（黑体），一般不会出现问题。若出现，在 `data_visualizer.py` 开头添加：

```python
import matplotlib
matplotlib.rcParams['font.family'] = 'Microsoft YaHei'
```

或下载安装 SimHei 字体后重启 PyCharm。

---

### Q4：生成的图表是空白的

**原因：** 可能是 matplotlib 的后端问题

**解决：** 在 `data_visualizer.py` 开头添加：

```python
import matplotlib
matplotlib.use('Agg')  # 使用非交互式后端
import matplotlib.pyplot as plt
```

---

### Q5：`analysis_report.md` 在 PyCharm 里显示乱码

**原因：** 文件编码问题

**解决：**

- 在 PyCharm 中打开文件后，右下角点击编码（通常显示 `UTF-8`）
- 确认设置为 `UTF-8`，重新打开即可

---

### Q6：程序运行很慢

**原因：** 热力图（图08）计算量较大

**解决：** 数据量较少时不需要优化，通常 30 秒内完成。若需加速，可以注释掉 `main.py` 中的可视化步骤，单独调试。

---

### Q7：想单独测试某个模块怎么办？

每个模块的末尾都有 `if __name__ == '__main__':` 测试代码，直接运行对应文件即可：

```bash
python data_loader.py      # 测试数据加载
python data_cleaner.py     # 测试数据清洗
python data_analyzer.py    # 测试数据分析
python data_visualizer.py  # 测试图表生成
python report_generator.py # 测试报告生成
```

---

## 🔧 代码扩展指南

### 添加新的分析维度

在 `data_analyzer.py` 的 `DataAnalyzer` 类中添加新方法：

```python
def analyze_by_region(self):
    """按地区分析（示例：扩展功能）"""
    region_stats = self.df.groupby('region').agg({
        'enrollment_quota': 'sum',
        'score_line': 'mean'
    })
    return region_stats
```

然后在 `analyze_all()` 方法中调用：

```python
self.analysis_results['region_analysis'] = self.analyze_by_region()
```

---

### 添加新的图表

在 `data_visualizer.py` 的 `DataVisualizer` 类中添加新方法：

```python
def plot_trend_line(self):
    """分数线趋势图（示例）"""
    fig, ax = plt.subplots(figsize=(10, 6))
    # ... 绘图逻辑 ...
    save_path = self.output_dir / '09_新图表.png'
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    plt.close()
    return str(save_path)
```

然后在 `visualize_all()` 中调用：

```python
chart_paths.append(self.plot_trend_line())
```

---

### 支持更多学校的数据

项目一的爬虫增加学校后，本项目**无需修改任何代码**，因为：

- 数据加载直接读取数据库，自动包含新学校
- 所有分析都是动态分组，自动适应新数据
- 图表标题和标签都是从数据中读取的

---

### 导出 Excel 报告

在 `report_generator.py` 中添加 Excel 导出：

```python
def save_to_excel(self):
    """保存分析结果到Excel"""
    import openpyxl
    with pd.ExcelWriter('analysis_result.xlsx') as writer:
        self.results['school_analysis'].to_excel(writer, sheet_name='学校分析')
        self.results['major_analysis'].to_excel(writer, sheet_name='专业分析')
```

---

## 🔗 与其他项目的关系

```
项目一（爬虫系统）
    │
    │ 输出：grad_admission.db / .csv / .json
    ▼
项目二（数据分析）  ← 你在这里
    │
    │ 输出：analysis_report.md、8张图表
    ▼
项目三（AI预测系统）
    │ 使用项目二的数据，进一步构建预测模型
    ▼
    输出：录取成功率预测
```

**三个项目的数据流向：**

| 阶段      | 输入         | 处理       | 输出          |
| ------- | ---------- | -------- | ----------- |
| 项目一     | 学校官网网页     | 爬虫解析     | 结构化数据库      |
| **项目二** | **结构化数据库** | **统计分析** | **分析报告+图表** |
| 项目三     | 结构化数据库     | 机器学习     | 预测模型        |

---

## 🎓 复试模拟问答

### Q：你的项目二主要做了什么？

**A：** 项目二是一个数据分析系统，基于项目一爬取的宁夏4所高校的研究生复试数据，我实现了完整的数据分析流程：加载、清洗、分析、可视化、报告生成五个步骤，最终输出了8张高清统计图表和一份详细的 Markdown 格式分析报告。

---

### Q：你的数据清洗做了哪些处理，为什么这样做？

**A：** 我做了六步清洗：第一步去重，第二步填补缺失值（remarks 字段填空字符串），第三步清洗录取名额（用正则提取数字，异常值用中位数替换），第四步清洗分数线（有效范围200-450，异常值用均值替换），第五步统一数据类型，第六步添加衍生字段（学校层次、分数等级、名额等级）。

选择中位数替换录取名额异常值，是因为中位数不受极端值影响；分数线用均值替换，是因为分数线分布较对称，均值代表性更好。

---

### Q：你选择这几种可视化图表的原因是什么？

**A：** 我根据数据类型和分析目的选择了不同图表：箱线图展示分数分布特征（含中位数、四分位数、异常值），散点图+趋势线探索分数与名额的相关性，热力图直观展示二维矩阵（学校×专业类别），双轴柱状图同时对比两个量纲不同的指标。每种图表都有其最适合的数据类型和分析场景。

---

### Q：项目二中遇到了什么技术难点？

**A：** 主要有三个难点：一是中文字体问题，matplotlib 默认不支持中文，通过设置 `font.sans-serif` 和 `axes.unicode_minus` 解决；二是异常值处理的判断标准，如何界定"合理范围"需要结合业务理解（分数线200-450分，名额0-1000）；三是专业分类，由于专业名称不规范，用关键词匹配的方式进行了7类归类，但"其他"类占比较高，这也是项目的不足之处。

---

### Q：如果要改进这个项目，你会怎么做？

**A：** 有三个改进方向：第一，增加历年数据对比，分析分数线变化趋势，而不仅仅是单年数据；第二，改进专业分类逻辑，可以引入NLP或预定义分类表，提高分类准确率；第三，开发交互式可视化界面（如用 Dash 或 Streamlit），让用户能动态筛选学校、专业、分数范围，而不是静态图表。

---

## 📄 许可证

MIT License — 自由使用、修改和分发，请保留原始署名。
