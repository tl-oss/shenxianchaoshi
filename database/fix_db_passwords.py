#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复数据库用户密码
"""

import pymysql

# 正确的密码哈希（密码：123456）
PASSWORD_HASH = '$2b$12$yUwJXJgp0M8u9lPYg50vLu7lZ4snW8Eqdh87erCgN7rEyiFzLkdE.'

try:
    conn = pymysql.connect(
        host='127.0.0.1',
        user='root',
        password='111111',
        database='fresh_market',
        charset='utf8mb4'
    )
    cursor = conn.cursor()
    
    # 删除测试用户
    cursor.execute("DELETE FROM users WHERE username = 'tt'")
    print(f"删除测试用户，影响行数: {cursor.rowcount}")
    
    # 更新所有用户密码
    cursor.execute("UPDATE users SET password = %s", (PASSWORD_HASH,))
    print(f"更新用户密码，影响行数: {cursor.rowcount}")
    
    # 验证更新
    cursor.execute("SELECT id, username, password, status FROM users")
    print("\n验证用户数据:")
    for row in cursor.fetchall():
        print(f"  ID: {row[0]}, 用户名: {row[1]}, 密码哈希: {row[2][:30]}..., 状态: {row[3]}")
    
    conn.commit()
    cursor.close()
    conn.close()
    
    print("\n✓ 数据库密码修复完成!")
    
except Exception as e:
    print(f"错误: {e}")
    import traceback
    traceback.print_exc()
