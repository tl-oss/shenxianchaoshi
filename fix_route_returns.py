#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
批量修复路由文件中的返回语句
将 return error_response(...), 400 改为 return error_response(...)
"""

import re
import os

def fix_file(file_path):
    """修复单个文件"""
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    original_content = content
    
    # 匹配模式: return error_response(...), 数字
    # 例如: return error_response('xxx', code=xxx), 400
    pattern = r'return\s+(error_response|success_response|created_response|paginate_response)\([^)]+\)\s*,\s*\d+'
    
    def fix_match(match):
        full_match = match.group(0)
        # 找到最后一个逗号和数字的位置
        last_comma_idx = full_match.rfind(',')
        if last_comma_idx != -1:
            # 返回去掉逗号和状态码的部分
            return full_match[:last_comma_idx].rstrip()
    
    new_content = re.sub(pattern, fix_match, content)
    
    if new_content != original_content:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        count = len(re.findall(pattern, original_content))
        print(f"Fixed {count} places in: {file_path}")
        return True
    return False

# 扫描 routes 目录
routes_dir = os.path.join(os.path.dirname(__file__), 'backend', 'routes')

print(f"Scanning: {routes_dir}")
print()

total_fixed = 0
for filename in os.listdir(routes_dir):
    if filename.endswith('.py'):
        filepath = os.path.join(routes_dir, filename)
        if fix_file(filepath):
            total_fixed += 1

print()
print(f"Done! Fixed {total_fixed} files.")
