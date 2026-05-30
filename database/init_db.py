#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据库初始化脚本
用于可靠地执行 init.sql 文件，解决 PowerShell 编码问题
"""

import subprocess
import sys
import os

def init_database():
    """初始化数据库"""
    
    sql_file = os.path.join(os.path.dirname(__file__), 'init.sql')
    
    if not os.path.exists(sql_file):
        print(f"错误: 找不到 SQL 文件: {sql_file}")
        return False
    
    print(f"正在读取 SQL 文件: {sql_file}")
    
    try:
        with open(sql_file, 'r', encoding='utf-8') as f:
            sql_content = f.read()
        print(f"SQL 文件读取成功，共 {len(sql_content)} 字符")
    except Exception as e:
        print(f"读取 SQL 文件失败: {e}")
        return False
    
    print("正在连接 MySQL 并执行初始化...")
    
    try:
        # 先删除现有数据库
        subprocess.run(
            ['mysql', '-u', 'root', '-p111111', '-e', 'DROP DATABASE IF EXISTS fresh_market;'],
            check=True,
            capture_output=True,
            text=True
        )
        print("已清理旧数据库")
    except subprocess.CalledProcessError as e:
        print(f"清理数据库警告: {e.stderr.strip()}")
    
    try:
        # 执行 SQL 文件
        result = subprocess.run(
            ['mysql', '-u', 'root', '-p111111'],
            input=sql_content,
            capture_output=True,
            text=True,
            encoding='utf-8'
        )
        
        if result.returncode != 0:
            print(f"执行 SQL 出错:")
            print(result.stderr)
            return False
        
        print("数据库初始化成功!")
        
        # 验证数据
        verify_result = subprocess.run(
            ['mysql', '-u', 'root', '-p111111', '-e', 
             'USE fresh_market; '
             'SELECT "roles" as table_name, COUNT(*) as count FROM roles '
             'UNION ALL SELECT "permissions", COUNT(*) FROM permissions '
             'UNION ALL SELECT "users", COUNT(*) FROM users '
             'UNION ALL SELECT "categories", COUNT(*) FROM categories '
             'UNION ALL SELECT "products", COUNT(*) FROM products '
             'UNION ALL SELECT "coupons", COUNT(*) FROM coupons;'],
            capture_output=True,
            text=True
        )
        
        print("\n数据验证:")
        print(verify_result.stdout)
        
        return True
        
    except Exception as e:
        print(f"执行失败: {e}")
        return False

if __name__ == '__main__':
    print("=" * 50)
    print("生鲜市场管理系统 - 数据库初始化")
    print("=" * 50)
    print()
    
    success = init_database()
    
    print()
    if success:
        print("✓ 数据库初始化完成!")
        sys.exit(0)
    else:
        print("✗ 数据库初始化失败!")
        sys.exit(1)
