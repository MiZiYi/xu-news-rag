import os
from dotenv import load_dotenv

load_dotenv()  # 加载环境变量

# 开发环境使用SQLite配置（无需MySQL）
SQLITE_CONFIG = {
    "database": "xu_news_rag.db",  # SQLite数据库文件
    "check_same_thread": False  # 允许多线程访问
}

# 生产环境MySQL配置（修改成你的密码）
MYSQL_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "123456",  # 你安装MySQL时设的密码
    "db": "xu_news_rag",  # 后续要创建的数据库名
    "charset": "utf8mb4"
}

# JWT配置（密钥随便写，比如"my_secret_key_123"）
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "my_secret_key_123")

# 邮箱配置（用QQ邮箱举例，先去QQ邮箱开启SMTP）
EMAIL_CONFIG = {
    "sender": "1741274322@qq.com",  # 发件人邮箱
    "password": "kxfhmvbydpkwchha",  # 不是QQ密码！需在QQ邮箱"设置→账户"开启SMTP获取
    "receiver": "sukeforever@163.com"
}

# 大模型配置（Ollama本地地址）
OLLAMA_CONFIG = {
    "url": "http://localhost:11434/api/generate",
    "model": "qwen2.5:3b"
}

# 百度搜索API配置（后续申请后填）
BAIDU_SEARCH_CONFIG = {
    "api_key": "你的百度API Key",
    "secret_key": "你的百度Secret Key"
}
