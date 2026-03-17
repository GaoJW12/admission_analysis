#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
数据加载模块
从项目1的爬取数据中加载,支持多种格式
"""

import sys
sys.stdout.reconfigure(encoding='utf-8')

import pandas as pd
import sqlite3
import json
from pathlib import Path
import logging

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class DataLoader:
    def __init__(self, data_path='../'):
        """
        初始化数据加载器

        Args:
            data_path: 项目1的数据路径,默认是上一级目录
        """
        self.data_path = Path(data_path)

    def load_from_sqlite(self):
        """从SQLite数据库加载数据"""
        try:
            db_path = self.data_path / 'data' / 'grad_admission.db'

            if not db_path.exists():
                logger.warning(f"SQLite数据库不存在: {db_path}")
                return None

            conn = sqlite3.connect(db_path)
            df = pd.read_sql_query("SELECT * FROM admissions", conn)
            conn.close()

            logger.info(f"从SQLite加载了 {len(df)} 条记录")
            return df

        except Exception as e:
            logger.error(f"从SQLite加载数据失败: {e}")
            return None

    def load_from_csv(self):
        """从CSV文件加载数据"""
        try:
            csv_path = self.data_path / 'output' / 'grad_admission_data.csv'

            if not csv_path.exists():
                logger.warning(f"CSV文件不存在: {csv_path}")
                return None

            df = pd.read_csv(csv_path, encoding='utf-8-sig')

            logger.info(f"从CSV加载了 {len(df)} 条记录")
            return df

        except Exception as e:
            logger.error(f"从CSV加载数据失败: {e}")
            return None

    def load_from_json(self):
        """从JSON文件加载数据"""
        try:
            json_path = self.data_path / 'output' / 'grad_admission_data.json'

            if not json_path.exists():
                logger.warning(f"JSON文件不存在: {json_path}")
                return None

            with open(json_path, 'r', encoding='utf-8') as f:
                data = json.load(f)

            df = pd.DataFrame(data)

            logger.info(f"从JSON加载了 {len(df)} 条记录")
            return df

        except Exception as e:
            logger.error(f"从JSON加载数据失败: {e}")
            return None

    def load_data(self):
        """
        自动加载数据(按优先级: SQLite > CSV > JSON)

        Returns:
            DataFrame: 加载的数据
        """
        logger.info("=" * 50)
        logger.info("开始加载数据")
        logger.info("=" * 50)

        # 按优先级尝试加载
        df = self.load_from_sqlite()
        if df is not None:
            return df

        df = self.load_from_csv()
        if df is not None:
            return df

        df = self.load_from_json()
        if df is not None:
            return df

        logger.error("所有数据源加载失败!")
        return None

    def display_data_info(self, df):
        """显示数据基本信息"""
        if df is None:
            print("没有数据可显示")
            return

        print("\n" + "=" * 60)
        print("数据基本信息")
        print("=" * 60)

        print(f"\n数据形状: {df.shape[0]} 行 × {df.shape[1]} 列")
        print(f"\n列名: {list(df.columns)}")

        print("\n前5条数据:")
        print(df.head())

        print("\n数据类型:")
        print(df.dtypes)

        print("\n统计信息:")
        print(df.describe())

        print("\n缺失值统计:")
        print(df.isnull().sum())

if __name__ == '__main__':
    # 测试数据加载
    loader = DataLoader()
    df = loader.load_data()

    if df is not None:
        loader.display_data_info(df)
    else:
        print("数据加载失败!")
