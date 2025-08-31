#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试JWT认证功能
"""

import requests
import json

def test_jwt_auth():
    """测试JWT认证"""
    
    base_url = "http://localhost:5000"
    
    # 1. 测试登录
    print("1. 测试登录...")
    login_data = {
        "username": "admin",
        "password": "123456"
    }
    
    try:
        response = requests.post(f"{base_url}/api/user/login", json=login_data)
        print(f"登录响应状态码: {response.status_code}")
        print(f"登录响应内容: {response.text}")
        
        if response.status_code == 200:
            login_result = response.json()
            if login_result.get("code") == 200:
                token = login_result["data"]["token"]
                print(f"获取到token: {token[:20]}...")
                
                # 2. 测试搜索接口
                print("\n2. 测试搜索接口...")
                search_data = {
                    "query": "什么是人工智能",
                    "topK": 3
                }
                
                headers = {
                    "Authorization": f"Bearer {token}",
                    "Content-Type": "application/json"
                }
                
                search_response = requests.post(
                    f"{base_url}/api/knowledge/search", 
                    json=search_data, 
                    headers=headers
                )
                
                print(f"搜索响应状态码: {search_response.status_code}")
                print(f"搜索响应内容: {search_response.text}")
                
                if search_response.status_code == 200:
                    print("✅ 搜索测试成功！")
                else:
                    print("❌ 搜索测试失败！")
                    
            else:
                print(f"登录失败: {login_result.get('msg')}")
        else:
            print(f"登录请求失败: {response.status_code}")
            
    except Exception as e:
        print(f"测试异常: {e}")

def test_without_auth():
    """测试无认证的搜索请求"""
    print("\n3. 测试无认证的搜索请求...")
    
    base_url = "http://localhost:5000"
    search_data = {
        "query": "什么是人工智能",
        "topK": 3
    }
    
    try:
        response = requests.post(f"{base_url}/api/knowledge/search", json=search_data)
        print(f"无认证搜索响应状态码: {response.status_code}")
        print(f"无认证搜索响应内容: {response.text}")
        
    except Exception as e:
        print(f"无认证测试异常: {e}")

if __name__ == "__main__":
    print("=== JWT认证测试 ===")
    test_jwt_auth()
    test_without_auth()
