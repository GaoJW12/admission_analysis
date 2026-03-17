#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
数据清洗模块
对加载的原始数据进行清洗和预处理
"""

import sys
sys.stdout.reconfigure(encoding='utf-8')

import pandas as pd
import numpy as np
import logging
import re

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class DataCleaner:
    def __init__(self, df):
        """
        初始化数据清洗器

        Args:
            df: 原始DataFrame
        """
        self.df = df.copy()
        self.cleaning_log = []

    def clean_data(self):
        """
        执行完整的数据清洗流程

        Returns:
            DataFrame: 清洗后的数据
        """
        logger.info("=" * 50)
        logger.info("开始数据清洗")
        logger.info("=" * 50)

        self.remove_duplicates()
        self.handle_missing_values()
        self.clean_enrollment_quota()
        self.clean_score_line()
        self.standardize_data_types()
        self.add_derived_fields()

        logger.info("=" * 50)
        logger.info("数据清洗完成")
        logger.info("=" * 50)

        self.show_cleaning_summary()

        return self.df

    def remove_duplicates(self):
        """删除重复记录"""
        original_count = len(self.df)
        self.df.drop_duplicates(inplace=True)
        removed = original_count - len(self.df)

        if removed > 0:
            self.cleaning_log.append(f"删除了 {removed} 条重复记录")
            logger.info(f"删除了 {removed} 条重复记录")

    def handle_missing_values(self):
        """处理缺失值"""
        # 检查缺失值
        missing = self.df.isnull().sum()

        if missing.sum() > 0:
            logger.info("发现缺失值:")
            for col, count in missing[missing > 0].items():
                logger.info(f"  {col}: {count} 条")

            # 填充缺失值
            self.df['remarks'].fillna('', inplace=True)
            self.cleaning_log.append("已填充remarks字段的缺失值")
        else:
            logger.info("没有发现缺失值")

    def clean_enrollment_quota(self):
        """清洗录取名额数据"""
        logger.info("清洗录取名额数据")

        # 转换为数字
        self.df['enrollment_quota'] = pd.to_numeric(
            self.df['enrollment_quota'],
            errors='coerce'
        )

        # 检查异常值
        invalid_quota = self.df[
            (self.df['enrollment_quota'].isna()) |
            (self.df['enrollment_quota'] <= 0) |
            (self.df['enrollment_quota'] > 1000)
        ]

        if len(invalid_quota) > 0:
            logger.warning(f"发现 {len(invalid_quota)} 条录取名额异常:")
            logger.warning(invalid_quota[['school', 'major', 'enrollment_quota']])

            # 将异常值设为中位数
            median_quota = self.df[
                (self.df['enrollment_quota'] > 0) &
                (self.df['enrollment_quota'] <= 1000)
            ]['enrollment_quota'].median()

            self.df.loc[self.df['enrollment_quota'] <= 0, 'enrollment_quota'] = median_quota
            self.df['enrollment_quota'].fillna(median_quota, inplace=True)

            self.cleaning_log.append(f"已修正 {len(invalid_quota)} 条录取名额异常值")

    def clean_score_line(self):
        """清洗分数线数据"""
        logger.info("清洗分数线数据")

        # 提取数字
        def extract_score(text):
            if pd.isna(text):
                return np.nan

            # 提取3-4位数字
            match = re.search(r'\d{3,4}', str(text))
            if match:
                return int(match.group())
            return np.nan

        self.df['score_line'] = self.df['score_line'].apply(extract_score)

        # 转换为数值
        self.df['score_line'] = pd.to_numeric(self.df['score_line'], errors='coerce')

        # 检查异常值
        invalid_score = self.df[
            (self.df['score_line'].isna()) |
            (self.df['score_line'] < 200) |
            (self.df['score_line'] > 450)
        ]

        if len(invalid_score) > 0:
            logger.warning(f"发现 {len(invalid_score)} 条分数线异常")
            # 使用平均值填充
            mean_score = self.df[
                (self.df['score_line'] >= 200) &
                (self.df['score_line'] <= 450)
            ]['score_line'].mean()

            self.df['score_line'].fillna(mean_score, inplace=True)
            self.cleaning_log.append(f"已修正 {len(invalid_score)} 条分数线异常值")

    def standardize_data_types(self):
        """标准化数据类型"""
        logger.info("标准化数据类型")

        # 确保数据类型正确
        self.df['school'] = self.df['school'].astype(str)
        self.df['category'] = self.df['category'].astype(str)
        self.df['major'] = self.df['major'].astype(str)
        self.df['enrollment_quota'] = self.df['enrollment_quota'].astype(int)
        self.df['score_line'] = self.df['score_line'].astype(int)
        self.df['remarks'] = self.df['remarks'].astype(str)

        logger.info("数据类型标准化完成")

    def add_derived_fields(self):
        """添加衍生字段"""
        logger.info("添加衍生字段")

        # 学校层次映射
        level_map = {
            '211/双一流': 'A类',
            '国家民委直属': 'B类',
            '省属重点': 'C类',
            '普通本科': 'D类'
        }

        self.df['school_level'] = self.df['category'].map(level_map)

        # 分数线等级
        self.df['score_level'] = pd.cut(
            self.df['score_line'],
            bins=[0, 280, 300, 320, 350, 400],
            labels=['低', '中低', '中', '中高', '高']
        )

        # 录取名额等级
        self.df['quota_level'] = pd.cut(
            self.df['enrollment_quota'],
            bins=[0, 15, 25, 35, 100],
            labels=['少', '中', '多', '很多']
        )

        self.cleaning_log.append("添加了3个衍生字段: school_level, score_level, quota_level")

    def show_cleaning_summary(self):
        """显示清洗摘要"""
        print("\n" + "=" * 60)
        print("数据清洗摘要")
        print("=" * 60)

        if self.cleaning_log:
            print("\n清洗操作记录:")
            for i, log in enumerate(self.cleaning_log, 1):
                print(f"  {i}. {log}")
        else:
            print("\n无需清洗操作")

        print(f"\n清洗后数据:")
        print(f"  总记录数: {len(self.df)}")
        print(f"  缺失值: {self.df.isnull().sum().sum()}")

        print("\n数据类型:")
        print(self.df.dtypes)

if __name__ == '__main__':
    # 测试数据清洗
    from data_loader import DataLoader

    # 加载数据
    loader = DataLoader()
    df = loader.load_data()

    if df is not None:
        # 清洗数据
        cleaner = DataCleaner(df)
        cleaned_df = cleaner.clean_data()

        print("\n清洗后的数据:")
        print(cleaned_df.head(10))
    else:
        print("数据加载失败,无法进行清洗")
