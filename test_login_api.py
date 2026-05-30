#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试登录API
"""

import requests
import json

BASE_URL = 'http://localhost:5000/api/v1'

def test_login():
    """测试登录"""
    url = f'{BASE_URL}/auth/login'
    data = {
        'account': 'admin',
        'password': '123456'
    }
    
    print(f"POST {url}")
    print(f"Data: {json.dumps(data, ensure_ascii=False)}")
    print()
    
    try:
        response = requests.post(url, json=data, timeout=10)
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")
        
        if response.status_code == 200 and response.json().get('code') == 200:
            token = response.json()['data']['access_token']
            print(f"\n✓ 登录成功! Token: {token[:50]}...")
            return token
        else:
            print(f"\n✗ 登录失败!")
            return None
    except Exception as e:
        print(f"Error: {e}")
        return None

def test_register():
    """测试注册"""
    url = f'{BASE_URL}/auth/register'
    data = {
        'username': 'testuser',
        'phone': '13900000001',
        'email': 'test@example.com',
        'password': '123456',
        'confirm_password': '123456',
        'nickname': '测试用户'
    }
    
    print(f"\nPOST {url}")
    print(f"Data: {json.dumps(data, ensure_ascii=False)}")
    print()
    
    try:
        response = requests.post(url, json=data, timeout=10)
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")
        
        if response.status_code == 200 and response.json().get('code') == 201:
            print(f"\n✓ 注册成功!")
            return True
        else:
            print(f"\n✗ 注册失败!")
            return False
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_user_info(token):
    """测试获取用户信息"""
    url = f'{BASE_URL}/auth/userinfo'
    headers = {
        'Authorization': f'Bearer {token}'
    }
    
    print(f"\nGET {url}")
    print()
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")
        
        if response.status_code == 200 and response.json().get('code') == 200:
            user = response.json()['data']
            print(f"\n✓ 用户信息获取成功! 用户名: {user['username']}, 角色: {user['role']['name']}")
            return True
        else:
            print(f"\n✗ 获取用户信息失败!")
            return False
    except Exception as e:
        print(f"Error: {e}")
        return False

if __name__ == '__main__':
    print("=" * 60)
    print("生鲜市场管理系统 - API 测试")
    print("=" * 60)
    print()
    
    # 测试登录
    token = test_login()
    
    # 测试注册 (先删除已存在的测试用户)
    if token:
        test_register()
        
        # 测试获取用户信息
        test_user_info(token)
    
    print()
    print("=" * 60)
    print("测试完成")
    print("=" * 60)
