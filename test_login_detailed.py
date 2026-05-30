#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试登录API - 详细版本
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
        print(f"Headers: {dict(response.headers)}")
        print(f"Response text: {response.text[:2000]}")
        print()
        
        if response.status_code == 200:
            try:
                result = response.json()
                print(f"Response JSON: {json.dumps(result, ensure_ascii=False, indent=2)}")
                
                if result.get('code') == 200:
                    token = result['data']['access_token']
                    print(f"\n✓ 登录成功! Token: {token[:50]}...")
                    return token
                else:
                    print(f"\n✗ 登录失败! Code: {result.get('code')}, Message: {result.get('message')}")
                    return None
            except Exception as e:
                print(f"JSON解析失败: {e}")
                return None
        else:
            print(f"\n✗ HTTP错误! Status: {response.status_code}")
            return None
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == '__main__':
    print("=" * 60)
    print("生鲜市场管理系统 - API 测试")
    print("=" * 60)
    print()
    
    test_login()
    
    print()
    print("=" * 60)
    print("测试完成")
    print("=" * 60)
