#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
密码哈希生成和修复脚本
"""

import bcrypt

# 生成密码哈希
password = '123456'
salt = bcrypt.gensalt(rounds=12)
hashed_password = bcrypt.hashpw(password.encode('utf-8'), salt)
hashed_password_str = hashed_password.decode('utf-8')

print(f"密码: {password}")
print(f"哈希: {hashed_password_str}")
print(f"验证: {bcrypt.checkpw(password.encode('utf-8'), hashed_password)}")

# 写入到临时文件供 SQL 使用
with open('password_hash.txt', 'w') as f:
    f.write(hashed_password_str)

print("\n密码哈希已保存到 password_hash.txt")
