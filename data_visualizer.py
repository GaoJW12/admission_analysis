#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
数据可视化模块
生成各种图表,展示分析结果
"""

import sys
sys.stdout.reconfigure(encoding='utf-8')

import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
from pathlib import Path
import logging

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False

# 设置绘图风格
sns.set_style("whitegrid")
sns.set_palette("husl")

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class DataVisualizer:
    def __init__(self, df, output_dir='charts'):
        """
        初始化可视化器

        Args:
            df: 分析后的DataFrame
            output_dir: 图表输出目录
        """
        self.df = df.copy()
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)

    def visualize_all(self):
        """
        生成所有图表

        Returns:
            list: 生成的图表路径
        """
        logger.info("=" * 50)
        logger.info("开始生成可视化图表")
        logger.info("=" * 50)

        chart_paths = []

        # 生成各种图表
        chart_paths.append(self.plot_school_quota_bar())
        chart_paths.append(self.plot_school_score_boxplot())
        chart_paths.append(self.plot_major_category_quota())
        chart_paths.append(self.plot_score_distribution())
        chart_paths.append(self.plot_quota_distribution())
        chart_paths.append(self.plot_score_quota_scatter())
        chart_paths.append(self.plot_level_comparison())
        chart_paths.append(self.plot_score_heatmap())

        logger.info("=" * 50)
        logger.info(f"共生成 {len(chart_paths)} 张图表")
        logger.info(f"图表保存位置: {self.output_dir}")
        logger.info("=" * 50)

        return chart_paths

    def plot_school_quota_bar(self):
        """学校录取名额柱状图"""
        logger.info("生成学校录取名额柱状图")

        fig, ax = plt.subplots(figsize=(12, 6))

        # 按学校分组求和
        school_quota = self.df.groupby('school')['enrollment_quota'].sum().sort_values(ascending=False)

        # 绘制柱状图
        bars = ax.bar(range(len(school_quota)), school_quota.values, color='steelblue', alpha=0.8)

        # 设置标签
        ax.set_xticks(range(len(school_quota)))
        ax.set_xticklabels(school_quota.index, rotation=15, ha='right')
        ax.set_ylabel('录取名额(人)', fontsize=12)
        ax.set_title('各高校录取名额对比', fontsize=14, fontweight='bold')

        # 添加数值标签
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{int(height)}',
                   ha='center', va='bottom', fontsize=10)

        plt.tight_layout()
        save_path = self.output_dir / '01_学校录取名额对比.png'
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close()

        logger.info(f"已保存: {save_path}")
        return str(save_path)

    def plot_school_score_boxplot(self):
        """学校分数线箱线图"""
        logger.info("生成学校分数线箱线图")

        fig, ax = plt.subplots(figsize=(12, 6))

        # 按学校排序
        schools = self.df.groupby('school')['score_line'].median().sort_values(ascending=False).index

        # 绘制箱线图
        box_data = [self.df[self.df['school'] == school]['score_line'] for school in schools]
        bp = ax.boxplot(box_data, labels=schools, patch_artist=True)

        # 设置颜色
        colors = ['lightblue', 'lightgreen', 'lightcoral', 'lightyellow']
        for patch, color in zip(bp['boxes'], colors):
            patch.set_facecolor(color)
            patch.set_alpha(0.7)

        ax.set_ylabel('分数线', fontsize=12)
        ax.set_title('各高校分数线分布(箱线图)', fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3)

        plt.tight_layout()
        save_path = self.output_dir / '02_学校分数线分布.png'
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close()

        logger.info(f"已保存: {save_path}")
        return str(save_path)

    def plot_major_category_quota(self):
        """专业类别录取名额对比"""
        logger.info("生成专业类别录取名额对比图")

        fig, ax = plt.subplots(figsize=(12, 6))

        # 如果没有major_category字段,则创建
        if 'major_category' not in self.df.columns:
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

        # 按专业类别统计
        major_quota = self.df.groupby('major_category').agg({
            'enrollment_quota': 'sum',
            'major': 'count'
        }).sort_values('enrollment_quota', ascending=False)

        # 绘制柱状图
        x = np.arange(len(major_quota))
        width = 0.35

        fig, ax1 = plt.subplots(figsize=(12, 6))
        ax2 = ax1.twinx()

        # 录取名额
        bars1 = ax1.bar(x - width/2, major_quota['enrollment_quota'], width,
                       label='录取名额', color='steelblue', alpha=0.8)

        # 专业数
        bars2 = ax2.bar(x + width/2, major_quota['major'], width,
                       label='专业数', color='coral', alpha=0.8)

        ax1.set_xlabel('专业类别', fontsize=12)
        ax1.set_ylabel('录取名额(人)', fontsize=12, color='steelblue')
        ax2.set_ylabel('专业数', fontsize=12, color='coral')

        ax1.set_xticks(x)
        ax1.set_xticklabels(major_quota.index, rotation=15, ha='right')

        ax1.tick_params(axis='y', labelcolor='steelblue')
        ax2.tick_params(axis='y', labelcolor='coral')

        ax1.legend(loc='upper left')
        ax2.legend(loc='upper right')

        ax1.set_title('各专业类别录取名额和专业数对比', fontsize=14, fontweight='bold')

        plt.tight_layout()
        save_path = self.output_dir / '03_专业类别对比.png'
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close()

        logger.info(f"已保存: {save_path}")
        return str(save_path)

    def plot_score_distribution(self):
        """分数线分布直方图"""
        logger.info("生成分数线分布直方图")

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

        # 直方图
        ax1.hist(self.df['score_line'], bins=15, edgecolor='black', alpha=0.7, color='skyblue')
        ax1.set_xlabel('分数线', fontsize=12)
        ax1.set_ylabel('专业数量', fontsize=12)
        ax1.set_title('分数线分布直方图', fontsize=12, fontweight='bold')
        ax1.grid(True, alpha=0.3)

        # 添加均值线
        mean_score = self.df['score_line'].mean()
        ax1.axvline(mean_score, color='red', linestyle='--', linewidth=2, label=f'平均值: {mean_score:.1f}')
        ax1.legend()

        # 密度图
        self.df['score_line'].plot(kind='kde', ax=ax2, color='green', linewidth=2)
        ax2.set_xlabel('分数线', fontsize=12)
        ax2.set_ylabel('密度', fontsize=12)
        ax2.set_title('分数线密度图', fontsize=12, fontweight='bold')
        ax2.grid(True, alpha=0.3)

        plt.tight_layout()
        save_path = self.output_dir / '04_分数线分布.png'
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close()

        logger.info(f"已保存: {save_path}")
        return str(save_path)

    def plot_quota_distribution(self):
        """录取名额分布图"""
        logger.info("生成录取名额分布图")

        fig, ax = plt.subplots(figsize=(10, 6))

        # 饼图
        quota_levels = self.df['quota_level'].value_counts().sort_index()
        colors = ['#ff9999', '#66b3ff', '#99ff99', '#ffcc99']

        wedges, texts, autotexts = ax.pie(quota_levels.values, labels=quota_levels.index,
                                          autopct='%1.1f%%', colors=colors, startangle=90)

        # 美化文本
        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontweight('bold')

        ax.set_title('录取名额分布(按名额等级)', fontsize=14, fontweight='bold')
        ax.legend(title='名额等级', loc='center left', bbox_to_anchor=(1, 0, 0.5, 1))

        plt.tight_layout()
        save_path = self.output_dir / '05_录取名额分布.png'
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close()

        logger.info(f"已保存: {save_path}")
        return str(save_path)

    def plot_score_quota_scatter(self):
        """分数线与录取名额散点图"""
        logger.info("生成分数线与录取名额散点图")

        fig, ax = plt.subplots(figsize=(10, 6))

        # 按学校绘制散点
        schools = self.df['school'].unique()
        colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728']

        for school, color in zip(schools, colors):
            school_data = self.df[self.df['school'] == school]
            ax.scatter(school_data['score_line'], school_data['enrollment_quota'],
                      c=color, label=school, alpha=0.6, s=100)

        # 添加趋势线
        z = np.polyfit(self.df['score_line'], self.df['enrollment_quota'], 1)
        p = np.poly1d(z)
        ax.plot(self.df['score_line'], p(self.df['score_line']), "r--", alpha=0.8, linewidth=2, label='趋势线')

        ax.set_xlabel('分数线', fontsize=12)
        ax.set_ylabel('录取名额(人)', fontsize=12)
        ax.set_title('分数线与录取名额关系', fontsize=14, fontweight='bold')
        ax.legend()
        ax.grid(True, alpha=0.3)

        plt.tight_layout()
        save_path = self.output_dir / '06_分数线与录取名额关系.png'
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close()

        logger.info(f"已保存: {save_path}")
        return str(save_path)

    def plot_level_comparison(self):
        """学校层次对比图"""
        logger.info("生成学校层次对比图")

        if 'school_level' not in self.df.columns:
            level_map = {
                '211/双一流': 'A类',
                '国家民委直属': 'B类',
                '省属重点': 'C类',
                '普通本科': 'D类'
            }
            self.df['school_level'] = self.df['category'].map(level_map)

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

        # 录取名额对比
        level_quota = self.df.groupby('school_level')['enrollment_quota'].mean().sort_values(ascending=False)
        ax1.bar(level_quota.index, level_quota.values, color='steelblue', alpha=0.8)
        ax1.set_ylabel('平均录取名额(人)', fontsize=12)
        ax1.set_title('不同层次学校平均录取名额', fontsize=12, fontweight='bold')
        ax1.grid(True, alpha=0.3, axis='y')

        # 分数线对比
        level_score = self.df.groupby('school_level')['score_line'].mean().sort_values(ascending=False)
        ax2.bar(level_score.index, level_score.values, color='coral', alpha=0.8)
        ax2.set_ylabel('平均分数线', fontsize=12)
        ax2.set_title('不同层次学校平均分数线', fontsize=12, fontweight='bold')
        ax2.grid(True, alpha=0.3, axis='y')

        plt.tight_layout()
        save_path = self.output_dir / '07_学校层次对比.png'
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close()

        logger.info(f"已保存: {save_path}")
        return str(save_path)

    def plot_score_heatmap(self):
        """学校-专业分数热力图"""
        logger.info("生成学校-专业分数热力图")

        # 创建数据透视表
        if 'major_category' not in self.df.columns:
            def extract_major_category(major):
                major = str(major)
                if '计算机' in major or '软件' in major or '人工智能' in major:
                    return '计算机'
                elif '医学' in major or '药学' in major or '护理' in major:
                    return '医学'
                elif '工程' in major or '机械' in major or '土木' in major:
                    return '工程'
                elif '管理' in major or '经济' in major or '金融' in major:
                    return '经管'
                elif '文学' in major or '语言' in major or '历史' in major:
                    return '文史'
                elif '教育' in major or '法学' in major or '社会' in major:
                    return '社科'
                else:
                    return '其他'

            self.df['major_category'] = self.df['major'].apply(extract_major_category)

        pivot_table = self.df.pivot_table(
            values='score_line',
            index='school',
            columns='major_category',
            aggfunc='mean'
        )

        fig, ax = plt.subplots(figsize=(12, 6))

        # 绘制热力图
        sns.heatmap(pivot_table, annot=True, fmt='.1f', cmap='YlOrRd',
                   cbar_kws={'label': '平均分数线'}, ax=ax)

        ax.set_title('各学校不同专业类别平均分数线热力图', fontsize=14, fontweight='bold')
        ax.set_xlabel('专业类别', fontsize=12)
        ax.set_ylabel('学校', fontsize=12)

        plt.tight_layout()
        save_path = self.output_dir / '08_学校专业分数热力图.png'
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close()

        logger.info(f"已保存: {save_path}")
        return str(save_path)

if __name__ == '__main__':
    # 测试可视化
    from data_loader import DataLoader
    from data_cleaner import DataCleaner

    # 加载和清洗数据
    loader = DataLoader()
    df = loader.load_data()

    if df is not None:
        cleaner = DataCleaner(df)
        cleaned_df = cleaner.clean_data()

        # 生成图表
        visualizer = DataVisualizer(cleaned_df)
        chart_paths = visualizer.visualize_all()

        print(f"\n共生成 {len(chart_paths)} 张图表:")
        for i, path in enumerate(chart_paths, 1):
            print(f"  {i}. {path}")
    else:
        print("数据加载失败,无法生成图表")
