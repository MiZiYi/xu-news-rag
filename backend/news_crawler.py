import feedparser
import requests
from bs4 import BeautifulSoup
import schedule
import time
import numpy as np
import faiss

# 导入自定义工具（确保这些文件存在于utils文件夹中）
from utils.db import get_db_connection, close_db_connection
from utils.embedding import text_to_vector
from utils.email import send_notify_email

# ---------------------- 初始化FAISS向量库 ----------------------
dimension = 768  # 与嵌入模型维度一致
try:
    # 尝试加载已存在的索引
    faiss_index = faiss.read_index("news_index.faiss")
    print("成功加载已有的FAISS索引")
except:
    # 新建索引（L2距离计算）
    faiss_index = faiss.IndexFlatL2(dimension)
    faiss.write_index(faiss_index, "news_index.faiss")
    print("创建新的FAISS索引")

# ---------------------- 新闻抓取函数 ----------------------
def crawl_rss_news(rss_url, news_type):
    """
    从RSS源抓取新闻
    rss_url: RSS订阅地址
    news_type: 新闻类型（如"科技新闻"、"体育新闻"）
    """
    try:
        # 1. 抓取RSS内容
        feed = feedparser.parse(rss_url)
        if feed.bozo != 0:
            print(f"RSS抓取失败: {feed.bozo_exception}")
            return 0
        
        success_count = 0
        conn = get_db_connection()
        cursor = conn.cursor()

        # 2. 处理每条新闻
        for entry in feed.entries:
            # 提取新闻信息（处理可能缺失的字段）
            title = entry.get("title", "无标题")
            content = entry.get("summary", "无内容")
            source = entry.get("link", "未知来源")
            tags = f"RSS,{news_type}"

            # 3. 文本转向量
            vector = text_to_vector(f"{title}\n{content}")
            if not vector:
                continue

            # 4. 存储向量到FAISS
            vector_np = np.array([vector], dtype=np.float32)
            faiss_index.add(vector_np)
            vector_id = faiss_index.ntotal - 1  # 获取最新添加的向量ID

            # 5. 存储元数据到MySQL
            try:
                sql = """
                INSERT INTO knowledge 
                (title, content, type, source, tags, vector_id)
                VALUES (%s, %s, %s, %s, %s, %s)
                """
                cursor.execute(sql, (title, content, news_type, source, tags, vector_id))
                conn.commit()
                success_count += 1
            except Exception as e:
                print(f"MySQL存储失败: {e}")
                conn.rollback()

        # 6. 保存索引并清理资源
        faiss.write_index(faiss_index, "news_index.faiss")
        close_db_connection(conn)

        # 7. 发送通知
        if success_count > 0:
            send_notify_email(
                title=f"RSS新闻抓取成功",
                content=f"从{rss_url}抓取到{success_count}条{news_type}，已存入知识库"
            )
        return success_count

    except Exception as e:
        print(f"RSS抓取异常: {e}")
        return 0

def crawl_web_news(web_url, news_type):
    """
    从单网页抓取新闻
    web_url: 网页地址
    news_type: 新闻类型（如"财经新闻"）
    """
    try:
        # 1. 抓取网页内容
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
        response = requests.get(web_url, headers=headers, timeout=10)
        response.encoding = "utf-8"  # 确保中文显示正常
        
        if response.status_code != 200:
            print(f"网页抓取失败: 状态码{response.status_code}")
            return 0

        # 2. 解析网页内容（以通用结构为例，可根据目标网站调整）
        soup = BeautifulSoup(response.text, "html.parser")
        
        # 提取标题（处理可能找不到标签的情况）
        title_tag = soup.find("h1", class_="main-title")  # 可替换为目标网站的标题标签
        if title_tag:
            title = title_tag.get_text(strip=True)
        else:
            title = "无标题"  # 找不到时用默认值
        
        # 提取正文内容
        content_tags = soup.find_all("p")  # 可替换为目标网站的内容标签
        if content_tags:
            content = "\n".join([p.get_text(strip=True) for p in content_tags])
        else:
            content = "无内容"  # 找不到时用默认值

        source = web_url  # 来源设为网页地址

        # 3. 文本转向量
        vector = text_to_vector(f"{title}\n{content}")
        if not vector:
            return 0

        # 4. 存储到FAISS和MySQL
        conn = get_db_connection()
        cursor = conn.cursor()
        
        try:
            # 存储向量
            vector_np = np.array([vector], dtype=np.float32)
            faiss_index.add(vector_np)
            vector_id = faiss_index.ntotal - 1
            
            # 存储元数据
            sql = """
            INSERT INTO knowledge 
            (title, content, type, source, tags, vector_id)
            VALUES (%s, %s, %s, %s, %s, %s)
            """
            cursor.execute(sql, (title, content, news_type, source, news_type, vector_id))
            conn.commit()
            faiss.write_index(faiss_index, "news_index.faiss")
            
            # 发送通知
            send_notify_email(
                title=f"网页新闻抓取成功",
                content=f"从{web_url}抓取到1条{news_type}，标题: {title}"
            )
            return 1
            
        except Exception as e:
            print(f"存储失败: {e}")
            conn.rollback()
            return 0
        finally:
            close_db_connection(conn)

    except Exception as e:
        print(f"网页抓取异常: {e}")
        return 0

# ---------------------- 定时任务配置 ----------------------
def start_scheduled_tasks():
    """启动定时抓取任务"""
    # 1. RSS新闻配置（每小时抓取一次）
    rss_sources = [
        ("http://rss.sina.com.cn/news/marquee/tech.xml", "科技新闻"),
        ("http://rss.sina.com.cn/news/marquee/sports.xml", "体育新闻")
    ]
    for url, news_type in rss_sources:
        schedule.every().hour.do(crawl_rss_news, rss_url=url, news_type=news_type)
        print(f"已设置: 每小时抓取 {news_type} ({url})")

    # 2. 网页新闻配置（每天10点抓取一次）
    web_sources = [
        ("https://finance.qq.com/", "财经新闻")
    ]
    for url, news_type in web_sources:
        schedule.every().day.at("10:00").do(crawl_web_news, web_url=url, news_type=news_type)
        print(f"已设置: 每天10点抓取 {news_type} ({url})")

    # 3. 启动任务调度
    print("定时任务已启动，等待执行...")
    while True:
        schedule.run_pending()  # 检查并执行到期任务
        time.sleep(60)  # 每分钟检查一次

# ---------------------- 测试与启动 ----------------------
if __name__ == "__main__":
    # 先手动测试一次抓取（避免等待定时）
    print("开始手动测试抓取...")
    crawl_rss_news("http://rss.sina.com.cn/news/marquee/tech.xml", "科技新闻")
    # 启动定时任务
    start_scheduled_tasks()
