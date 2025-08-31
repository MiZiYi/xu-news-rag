import pymysql
from config import MYSQL_CONFIG

def get_db_connection():
    """获取MySQL连接（每次操作数据库都要调用）"""
    conn = pymysql.connect(
        host=MYSQL_CONFIG["host"],
        user=MYSQL_CONFIG["user"],
        password=MYSQL_CONFIG["password"],
        db=MYSQL_CONFIG["db"],
        charset=MYSQL_CONFIG["charset"],
        cursorclass=pymysql.cursors.DictCursor  # 返回字典格式结果，方便用
    )
    return conn

def close_db_connection(conn):
    """关闭数据库连接"""
    if conn:
        conn.close()

# 测试：运行该文件，看是否能连接数据库
if __name__ == "__main__":
    try:
        conn = get_db_connection()
        print("数据库连接成功！")
        close_db_connection(conn)
    except Exception as e:
        print(f"连接失败：{e}")  # 若失败，检查密码是否正确、MySQL是否启动