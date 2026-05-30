#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复数据库表结构，添加缺失的 updated_at 字段
"""

import pymysql

TABLES_NEED_UPDATE = [
    'permissions',
    'role_permissions',
    'user_coupons',
    'favorites',
    'points_logs',
]

SQL_ADD_UPDATED_AT = """
ALTER TABLE `{table}` 
ADD COLUMN `updated_at` TIMESTAMP NOT NULL 
DEFAULT CURRENT_TIMESTAMP 
ON UPDATE CURRENT_TIMESTAMP 
COMMENT '更新时间'
"""

def fix_database():
    """修复数据库"""
    
    try:
        conn = pymysql.connect(
            host='127.0.0.1',
            user='root',
            password='111111',
            database='fresh_market',
            charset='utf8mb4'
        )
        cursor = conn.cursor()
        
        # 检查所有表
        cursor.execute("SHOW TABLES")
        all_tables = [row[0] for row in cursor.fetchall()]
        print(f"数据库中共有 {len(all_tables)} 张表")
        print()
        
        # 检查哪些表缺少 updated_at 字段
        print("检查表结构:")
        print("-" * 60)
        
        tables_to_fix = []
        for table in all_tables:
            cursor.execute(f"DESCRIBE `{table}`")
            columns = [row[0] for row in cursor.fetchall()]
            has_updated = 'updated_at' in columns
            status = "✓" if has_updated else "✗"
            print(f"  {status} {table}: updated_at = {has_updated}")
            if not has_updated:
                tables_to_fix.append(table)
        
        print()
        
        # 修复缺少 updated_at 的表
        if tables_to_fix:
            print(f"需要修复 {len(tables_to_fix)} 张表:")
            for table in tables_to_fix:
                print(f"  - {table}")
            
            print()
            print("开始修复...")
            for table in tables_to_fix:
                try:
                    sql = SQL_ADD_UPDATED_AT.format(table=table)
                    cursor.execute(sql)
                    print(f"  ✓ {table} - 添加成功")
                except Exception as e:
                    print(f"  ✗ {table} - 失败: {e}")
            
            conn.commit()
            print()
            print("数据库表结构修复完成!")
        else:
            print("所有表都已包含 updated_at 字段，无需修复!")
        
        cursor.close()
        conn.close()
        
        return True
        
    except Exception as e:
        print(f"错误: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    print("=" * 60)
    print("生鲜市场管理系统 - 数据库表结构修复")
    print("=" * 60)
    print()
    
    success = fix_database()
    
    print()
    if success:
        print("✓ 修复完成!")
    else:
        print("✗ 修复失败!")
