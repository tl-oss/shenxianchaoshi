#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
批量修复 init.sql 中缺少 updated_at 字段的表
"""

import re

# 需要添加 updated_at 的表
TABLES_TO_FIX = [
    'coupons',
    'order_items', 
    'inventory_logs',
    'user_coupons',
    'points_logs',
    'favorites',
]

def fix_init_sql(file_path):
    """修复 init.sql 文件"""
    
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    original_content = content
    
    for table_name in TABLES_TO_FIX:
        # 匹配 CREATE TABLE 语句，找到 created_at 后面的位置
        pattern = rf"(CREATE TABLE IF NOT EXISTS `?{table_name}`?\s*\([^)]+created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP[^,]*)(,?\s*INDEX|\s*\) ENGINE)"
        
        def add_updated_at(match):
            before = match.group(1)
            after = match.group(2)
            updated_at = ",\n    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'"
            return before + updated_at + after
        
        content = re.sub(pattern, add_updated_at, content, flags=re.DOTALL)
    
    if content != original_content:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"✓ 已修复 init.sql 中的 {len(TABLES_TO_FIX)} 张表")
        return True
    else:
        print("init.sql 无需修复")
        return False

if __name__ == '__main__':
    import os
    script_dir = os.path.dirname(__file__)
    init_sql_path = os.path.join(script_dir, 'init.sql')
    
    print("=" * 60)
    print("修复 init.sql 表结构")
    print("=" * 60)
    print()
    
    if fix_init_sql(init_sql_path):
        print()
        print("修复完成!")
    else:
        print()
        print("所有表都已包含 updated_at 字段")
