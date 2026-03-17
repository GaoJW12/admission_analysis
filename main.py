#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
复试信息数据分析 - 主程序
执行完整的数据分析流程:加载→清洗→分析→可视化→报告
"""

import sys
sys.stdout.reconfigure(encoding='utf-8')

import logging
from pathlib import Path

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/analysis.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# 创建日志目录
Path('logs').mkdir(exist_ok=True)

# 导入各模块
from data_loader import DataLoader
from data_cleaner import DataCleaner
from data_analyzer import DataAnalyzer
from data_visualizer import DataVisualizer
from report_generator import ReportGenerator

def main():
    """主函数"""
    print("\n" + "=" * 70)
    print("宁夏高校研究生复试信息数据分析系统")
    print("=" * 70)

    # 第1步: 数据加载
    print("\n【第1步】数据加载")
    print("-" * 70)
    loader = DataLoader(data_path='../')
    df = loader.load_data()

    if df is None:
        logger.error("数据加载失败,程序终止")
        return

    loader.display_data_info(df)

    # 第2步: 数据清洗
    print("\n【第2步】数据清洗")
    print("-" * 70)
    cleaner = DataCleaner(df)
    cleaned_df = cleaner.clean_data()

    # 第3步: 数据分析
    print("\n【第3步】数据分析")
    print("-" * 70)
    analyzer = DataAnalyzer(cleaned_df)
    analysis_results = analyzer.analyze_all()
    analyzer.display_results()

    # 第4步: 数据可视化
    print("\n【第4步】数据可视化")
    print("-" * 70)
    visualizer = DataVisualizer(cleaned_df, output_dir='charts')
    chart_paths = visualizer.visualize_all()

    print(f"\n✅ 成功生成 {len(chart_paths)} 张图表:")
    for i, path in enumerate(chart_paths, 1):
        print(f"   {i}. {Path(path).name}")

    # 第5步: 生成报告
    print("\n【第5步】生成分析报告")
    print("-" * 70)
    generator = ReportGenerator(analysis_results, cleaned_df, output_file='analysis_report.md')
    generator.generate_report()

    print(f"\n✅ 分析报告已生成: {generator.output_file}")

    # 完成
    print("\n" + "=" * 70)
    print("🎉 数据分析完成!")
    print("=" * 70)

    print("\n📊 生成文件汇总:")
    print(f"  - 分析报告: analysis_report.md")
    print(f"  - 可视化图表: charts/ 目录(共{len(chart_paths)}张)")
    print(f"  - 日志文件: logs/analysis.log")

    print("\n💡 使用建议:")
    print("  1. 查看 analysis_report.md 了解详细分析结果")
    print("  2. 查看 charts/ 目录中的高清图表")
    print("  3. 图表可用于PPT演示和报告展示")

if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        logger.error(f"程序运行出错: {e}", exc_info=True)
        print(f"\n❌ 程序运行出错: {e}")
        import traceback
        traceback.print_exc()
