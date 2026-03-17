#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
数据分析模块
进行各种统计分析,挖掘复试规律
"""

import sys
sys.stdout.reconfigure(encoding='utf-8')

import pandas as pd
import numpy as np
from scipy import stats
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class DataAnalyzer:
    def __init__(self, df):
        """
        初始化数据分析器

        Args:
            df: 清洗后的DataFrame
        """
        self.df = df.copy()
        self.analysis_results = {}

    def analyze_all(self):
        """
        执行完整的数据分析

        Returns:
            dict: 所有分析结果
        """
        logger.info("=" * 50)
        logger.info("开始数据分析")
        logger.info("=" * 50)

        # 基本统计
        self.analysis_results['basic_stats'] = self.basic_statistics()

        # 学校分析
        self.analysis_results['school_analysis'] = self.analyze_by_school()

        # 专业分析
        self.analysis_results['major_analysis'] = self.analyze_by_major()

        # 分数线分析
        self.analysis_results['score_analysis'] = self.analyze_score_line()

        # 录取名额分析
        self.analysis_results['quota_analysis'] = self.analyze_enrollment_quota()

        # 相关性分析
        self.analysis_results['correlation'] = self.analyze_correlation()

        # 学校层次分析
        self.analysis_results['level_analysis'] = self.analyze_by_level()

        logger.info("=" * 50)
        logger.info("数据分析完成")
        logger.info("=" * 50)

        return self.analysis_results

    def basic_statistics(self):
        """基本统计分析"""
        logger.info("执行基本统计分析")

        stats_data = {
            '总学校数': self.df['school'].nunique(),
            '总专业数': len(self.df),
            '总录取名额': self.df['enrollment_quota'].sum(),
            '平均录取名额': self.df['enrollment_quota'].mean(),
            '平均分数线': self.df['score_line'].mean(),
            '最高分数线': self.df['score_line'].max(),
            '最低分数线': self.df['score_line'].min(),
            '分数线标准差': self.df['score_line'].std()
        }

        return stats_data

    def analyze_by_school(self):
        """按学校分析"""
        logger.info("分析各学校情况")

        school_stats = self.df.groupby('school').agg({
            'major': 'count',
            'enrollment_quota': ['sum', 'mean', 'std'],
            'score_line': ['mean', 'min', 'max']
        }).round(2)

        school_stats.columns = [
            '专业数', '录取名额总计', '平均录取名额', '录取名额标准差',
            '平均分数线', '最低分数线', '最高分数线'
        ]

        return school_stats

    def analyze_by_major(self):
        """按专业类别分析"""
        logger.info("分析专业分布")

        # 提取专业类别(取专业名称前2-4个字)
        def extract_major_category(major):
            major = str(major)
            if '计算机' in major or '软件' in major or '人工智能' in major:
                return '计算机类'
            elif '医学' in major or '药学' in major or '护理' in major:
                return '医学类'
            elif '工程' in major or '机械' in major or '土木' in major:
                return '工程类'
            elif '管理' in major or '经济' in major or '金融' in major:
                return '经管类'
            elif '文学' in major or '语言' in major or '历史' in major:
                return '文史类'
            elif '教育' in major or '法学' in major or '社会' in major:
                return '社科类'
            else:
                return '其他'

        self.df['major_category'] = self.df['major'].apply(extract_major_category)

        major_category_stats = self.df.groupby('major_category').agg({
            'major': 'count',
            'enrollment_quota': 'sum',
            'score_line': 'mean'
        }).round(2)

        major_category_stats.columns = ['专业数', '录取名额总计', '平均分数线']

        return major_category_stats

    def analyze_score_line(self):
        """分数线分析"""
        logger.info("分析分数线分布")

        score_analysis = {
            '分数区间分布': self.df['score_level'].value_counts().sort_index().to_dict(),
            '分数统计': {
                '平均': self.df['score_line'].mean(),
                '中位数': self.df['score_line'].median(),
                '标准差': self.df['score_line'].std(),
                '25分位数': self.df['score_line'].quantile(0.25),
                '75分位数': self.df['score_line'].quantile(0.75)
            }
        }

        return score_analysis

    def analyze_enrollment_quota(self):
        """录取名额分析"""
        logger.info("分析录取名额分布")

        quota_analysis = {
            '名额区间分布': self.df['quota_level'].value_counts().sort_index().to_dict(),
            '名额统计': {
                '平均': self.df['enrollment_quota'].mean(),
                '中位数': self.df['enrollment_quota'].median(),
                '标准差': self.df['enrollment_quota'].std(),
                '25分位数': self.df['enrollment_quota'].quantile(0.25),
                '75分位数': self.df['enrollment_quota'].quantile(0.75)
            }
        }

        return quota_analysis

    def analyze_correlation(self):
        """相关性分析"""
        logger.info("分析分数线和录取名额的相关性")

        # 计算相关系数
        correlation = self.df[['score_line', 'enrollment_quota']].corr()

        # 计算录取率(这里用录取名额/(录取名额+100)作为近似)
        self.df['admission_rate_proxy'] = self.df['enrollment_quota'] / (self.df['enrollment_quota'] + 100)

        return {
            '相关系数矩阵': correlation,
            '分数线与录取名额相关性': correlation.iloc[0, 1]
        }

    def analyze_by_level(self):
        """按学校层次分析"""
        logger.info("分析不同层次学校")

        level_stats = self.df.groupby('school_level').agg({
            'school': 'nunique',
            'major': 'count',
            'enrollment_quota': 'mean',
            'score_line': 'mean'
        }).round(2)

        level_stats.columns = ['学校数', '专业数', '平均录取名额', '平均分数线']

        return level_stats

    def display_results(self):
        """显示分析结果"""
        print("\n" + "=" * 60)
        print("数据分析结果")
        print("=" * 60)

        # 基本统计
        print("\n【1】基本统计")
        print("-" * 60)
        for key, value in self.analysis_results['basic_stats'].items():
            print(f"  {key}: {value}")

        # 学校分析
        print("\n【2】学校分析")
        print("-" * 60)
        print(self.analysis_results['school_analysis'])

        # 专业分析
        print("\n【3】专业类别分析")
        print("-" * 60)
        print(self.analysis_results['major_analysis'])

        # 分数线分析
        print("\n【4】分数线分析")
        print("-" * 60)
        score_stats = self.analysis_results['score_analysis']['分数统计']
        print(f"  平均: {score_stats['平均']:.2f}")
        print(f"  中位数: {score_stats['中位数']:.2f}")
        print(f"  标准差: {score_stats['标准差']:.2f}")
        print(f"  25分位数: {score_stats['25分位数']:.2f}")
        print(f"  75分位数: {score_stats['75分位数']:.2f}")
        print(f"\n  分数区间分布:")
        for level, count in self.analysis_results['score_analysis']['分数区间分布'].items():
            print(f"    {level}: {count} 个专业")

        # 录取名额分析
        print("\n【5】录取名额分析")
        print("-" * 60)
        quota_stats = self.analysis_results['quota_analysis']['名额统计']
        print(f"  平均: {quota_stats['平均']:.2f}")
        print(f"  中位数: {quota_stats['中位数']:.2f}")
        print(f"  标准差: {quota_stats['标准差']:.2f}")
        print(f"\n  名额区间分布:")
        for level, count in self.analysis_results['quota_analysis']['名额区间分布'].items():
            print(f"    {level}: {count} 个专业")

        # 相关性分析
        print("\n【6】相关性分析")
        print("-" * 60)
        corr = self.analysis_results['correlation']['分数线与录取名额相关性']
        print(f"  分数线与录取名额相关系数: {corr:.4f}")
        if corr > 0.3:
            print(f"  → 正相关(分数线高的专业录取名额也多)")
        elif corr < -0.3:
            print(f"  → 负相关(分数线高的专业录取名额反而少)")
        else:
            print(f"  → 相关性较弱")

        # 学校层次分析
        print("\n【7】学校层次分析")
        print("-" * 60)
        print(self.analysis_results['level_analysis'])

        print("\n" + "=" * 60)

if __name__ == '__main__':
    # 测试数据分析
    from data_loader import DataLoader
    from data_cleaner import DataCleaner

    # 加载数据
    loader = DataLoader()
    df = loader.load_data()

    if df is not None:
        # 清洗数据
        cleaner = DataCleaner(df)
        cleaned_df = cleaner.clean_data()

        # 分析数据
        analyzer = DataAnalyzer(cleaned_df)
        results = analyzer.analyze_all()
        analyzer.display_results()
    else:
        print("数据加载失败,无法进行分析")
