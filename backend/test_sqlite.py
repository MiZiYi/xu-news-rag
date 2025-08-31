#!/usr/bin/env python3
"""
测试SQLite数据库连接和基本功能
"""

from utils.db_sqlite import init_database, get_db_connection, close_db_connection
import sqlite3

def test_database():
    """测试数据库初始化"""
    print("正在初始化数据库...")
    init_database()
    print("数据库初始化完成！")
    
    # 测试连接
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 检查表是否存在
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()
    print("存在的表:", [table['name'] for table in tables])
    
    # 检查users表结构
    cursor.execute("PRAGMA table_info(users)")
    users_columns = cursor.fetchall()
    print("users表结构:")
    for col in users_columns:
        print(f"  {col['name']}: {col['type']}")
    
    # 检查knowledge表结构
    cursor.execute("PRAGMA table_info(knowledge)")
    knowledge_columns = cursor.fetchall()
    print("knowledge表结构:")
    for col in knowledge_columns:
        print(f"  {col['name']}: {col['type']}")
    
    # 插入测试数据
    try:
        cursor.execute("INSERT INTO users (username, password_hash, email) VALUES (?, ?, ?)",
                      ("test_user", "hashed_password", "test@example.com"))
        conn.commit()
        print("测试用户插入成功！")
        
        # 查询测试用户
        cursor.execute("SELECT * FROM users WHERE username = ?", ("test_user",))
        user = cursor.fetchone()
        print("查询到的测试用户:", dict(user))
        
        # 清理测试数据
        cursor.execute("DELETE FROM users WHERE username = ?", ("test_user",))
        conn.commit()
        print("测试数据已清理！")
        
    except Exception as e:
        print("测试数据操作失败:", e)
        conn.rollback()
    
    close_db_connection(conn)
    print("数据库测试完成！")

if __name__ == "__main__":
    test_database()
