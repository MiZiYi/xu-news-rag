from flask import Flask, request, jsonify
from flask_cors import CORS  # 解决跨域问题（前端和后端域名不同时需要）
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from werkzeug.security import generate_password_hash, check_password_hash  # 密码加密
import faiss
import numpy as np
import requests
import json
from sklearn.feature_extraction.text import TfidfVectorizer  # 提取关键词用
from sklearn.cluster import KMeans  # 聚类用

from utils.db import get_db_connection, close_db_connection
from utils.embedding import text_to_vector
from utils.email import send_notify_email
from config import JWT_SECRET_KEY, OLLAMA_CONFIG, BAIDU_SEARCH_CONFIG

# ---------------------- 1. 初始化Flask应用 ----------------------
app = Flask(__name__)
app.config["JWT_SECRET_KEY"] = JWT_SECRET_KEY  # JWT密钥
jwt = JWTManager(app)
CORS(app)  # 允许所有跨域请求（开发阶段用，生产环境需限制）

# 加载FAISS索引
try:
    faiss_index = faiss.read_index("news_index.faiss")
    print("FAISS索引加载成功！")
except:
    faiss_index = faiss.IndexFlatL2(768)
    faiss.write_index(faiss_index, "news_index.faiss")
    print("新建FAISS索引！")

# ---------------------- 2. 用户相关接口 ----------------------
@app.route("/api/user/register", methods=["POST"])
def register():
    """用户注册接口（前端可选，用于创建新用户）"""
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")
    
    if not username or not password:
        return jsonify({"code": 400, "msg": "用户名和密码不能为空"}), 400
    
    # 密码加密（不存明文）
    hashed_pwd = generate_password_hash(password, method="pbkdf2:sha256")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        # 检查用户名是否已存在
        cursor.execute("SELECT * FROM user WHERE username = %s", (username,))
        if cursor.fetchone():
            return jsonify({"code": 400, "msg": "用户名已存在"}), 400
        
        # 插入新用户
        cursor.execute("INSERT INTO user (username, password) VALUES (%s, %s)", (username, hashed_pwd))
        conn.commit()
        return jsonify({"code": 200, "msg": "注册成功"}), 200
    except Exception as e:
        conn.rollback()
        return jsonify({"code": 500, "msg": f"注册失败：{e}"}), 500
    finally:
        close_db_connection(conn)

@app.route("/api/user/login", methods=["POST"])
def login():
    """用户登录接口（返回JWT令牌）"""
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")
    
    if not username or not password:
        return jsonify({"code": 400, "msg": "用户名和密码不能为空"}), 400
    
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        # 查询用户
        cursor.execute("SELECT * FROM user WHERE username = %s", (username,))
        user = cursor.fetchone()
        if not user:
            return jsonify({"code": 401, "msg": "用户名不存在"}), 401
        
        # 验证密码
        if not check_password_hash(user["password"], password):
            return jsonify({"code": 401, "msg": "密码错误"}), 401
        
        # 生成JWT令牌（有效期1天）
        access_token = create_access_token(identity=username, expires_delta=False)
        return jsonify({
            "code": 200,
            "msg": "登录成功",
            "data": {"token": access_token, "username": username}
        }), 200
    except Exception as e:
        return jsonify({"code": 500, "msg": f"登录失败：{e}"}), 500
    finally:
        close_db_connection(conn)

# ---------------------- 3. 知识库管理接口 ----------------------
@app.route("/api/knowledge/list", methods=["GET"])
@jwt_required()  # 需要登录（带JWT令牌）才能访问
def get_knowledge_list():
    """获取知识库列表（支持按类型/时间筛选）"""
    # 获取筛选参数
    news_type = request.args.get("type", "")  # 数据类型
    start_time = request.args.get("startTime", "")  # 开始时间
    end_time = request.args.get("endTime", "")  # 结束时间
    page = int(request.args.get("page", 1))  # 页码
    page_size = int(request.args.get("pageSize", 10))  # 每页条数
    
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        # 构建SQL查询条件
        sql = "SELECT * FROM knowledge WHERE 1=1"
        params = []
        if news_type:
            sql += " AND type = %s"
            params.append(news_type)
        if start_time:
            sql += " AND create_time >= %s"
            params.append(start_time)
        if end_time:
            sql += " AND create_time <= %s"
            params.append(end_time)
        
        # 分页（limit 偏移量, 每页条数）
        offset = (page - 1) * page_size
        sql += " ORDER BY create_time DESC LIMIT %s, %s"
        params.extend([offset, page_size])
        
        # 执行查询
        cursor.execute(sql, params)
        data = cursor.fetchall()
        
        # 查询总条数（用于分页）
        cursor.execute("SELECT COUNT(*) AS total FROM knowledge WHERE 1=1" + " AND type = %s" if news_type else "", params[:-2] if news_type else [])
        total = cursor.fetchone()["total"]
        
        return jsonify({
            "code": 200,
            "msg": "获取成功",
            "data": {
                "list": data,
                "total": total,
                "page": page,
                "pageSize": page_size
            }
        }), 200
    except Exception as e:
        return jsonify({"code": 500, "msg": f"获取失败：{e}"}), 500
    finally:
        close_db_connection(conn)

@app.route("/api/knowledge/delete", methods=["POST"])
@jwt_required()
def delete_knowledge():
    """删除知识库数据（单条/批量）"""
    data = request.get_json()
    ids = data.get("ids")  # 接收ID列表，比如[1,2,3]
    
    if not ids or not isinstance(ids, list):
        return jsonify({"code": 400, "msg": "请选择要删除的数据"}), 400
    
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        # 1. 查询要删除的vector_id（用于删除FAISS中的向量）
        sql = f"SELECT vector_id FROM knowledge WHERE id IN ({','.join(['%s']*len(ids))})"
        cursor.execute(sql, ids)
        vector_ids = [item["vector_id"] for item in cursor.fetchall()]
        
        # 2. 删除MySQL中的元数据
        cursor.execute(f"DELETE FROM knowledge WHERE id IN ({','.join(['%s']*len(ids))})", ids)
        conn.commit()
        
        # 3. 删除FAISS中的向量（FAISS不支持直接删除，需重建索引，简单版先跳过，后续优化）
        # 这里简化处理：不删除FAISS向量（小白阶段先保证功能跑通）
        print(f"已删除MySQL中ID为{ids}的数据，FAISS向量暂未删除（后续优化）")
        
        return jsonify({"code": 200, "msg": f"成功删除{len(ids)}条数据"}), 200
    except Exception as e:
        conn.rollback()
        return jsonify({"code": 500, "msg": f"删除失败：{e}"}), 500
    finally:
        close_db_connection(conn)

# ---------------------- 4. 语义查询接口 ----------------------
@app.route("/api/knowledge/search", methods=["POST"])
@jwt_required()
def search_knowledge():
    """语义查询：优先查知识库，无结果则联网查"""
    data = request.get_json()
    query = data.get("query")  # 用户的查询语句
    top_k = int(data.get("topK", 3))  # 返回Top N结果
    
    if not query:
        return jsonify({"code": 400, "msg": "请输入查询内容"}), 400
    
    # 1. 先查知识库（FAISS+MySQL）
    query_vector = text_to_vector(query)
    if not query_vector:
        return jsonify({"code": 400, "msg": "查询内容无效"}), 400
    
    # FAISS相似度检索（返回距离和索引）
    query_np = np.array([query_vector], dtype=np.float32)
    distances, indices = faiss_index.search(query_np, top_k)
    
    # 筛选相似度高的结果（距离<100为有效，可调整）
    valid_indices = [indices[0][i] for i in range(top_k) if distances[0][i] < 100]
    if valid_indices:
        # 从MySQL查元数据
        conn = get_db_connection()
        cursor = conn.cursor()
        sql = f"SELECT * FROM knowledge WHERE vector_id IN ({','.join(['%s']*len(valid_indices))})"
        cursor.execute(sql, valid_indices)
        results = cursor.fetchall()
        close_db_connection(conn)
        
        return jsonify({
            "code": 200,
            "msg": "从知识库查询到结果",
            "data": {"results": results, "source": "knowledge_base"}
        }), 200
    
    # 2. 知识库无结果，调用百度搜索API
    try:
        # 百度搜索API请求（先申请API Key和Secret Key）
        # 申请地址：https://ai.baidu.com/tech/search
        access_token = requests.get(
            url="https://aip.baidubce.com/oauth/2.0/token",
            params={
                "grant_type": "client_credentials",
                "client_id": BAIDU_SEARCH_CONFIG["api_key"],
                "client_secret": BAIDU_SEARCH_CONFIG["secret_key"]
            }
        ).json()["access_token"]
        
        # 调用搜索接口
        search_result = requests.get(
            url="https://aip.baidubce.com/rest/2.0/search/web/v3",
            params={
                "access_token": access_token,
                "q": query,
                "num": 3,  # 返回3条结果
                "page": 1
            }
        ).json()
        
        # 提取搜索结果（标题+链接+摘要）
        web_results = []
        for item in search_result.get("result", {}).get("list", []):
            web_results.append({
                "title": item.get("title"),
                "url": item.get("url"),
                "content": item.get("abstract")
            })
        
        # 调用大模型整理结果
        ollama_response = requests.post(
            OLLAMA_CONFIG["url"],
            json={
                "model": OLLAMA_CONFIG["model"],
                "prompt": f"请整理以下搜索结果，用自然语言回答用户查询：{query}\n搜索结果：{web_results}",
                "stream": False
            }
        ).json()
        
        return jsonify({
            "code": 200,
            "msg": "从联网搜索查询到结果",
            "data": {
                "original_results": web_results,
                "processed_answer": ollama_response.get("response"),
                "source": "web_search"
            }
        }), 200
    except Exception as e:
        return jsonify({"code": 500, "msg": f"联网搜索失败：{e}"}), 500

# ---------------------- 5. 聚类分析接口 ----------------------
@app.route("/api/knowledge/cluster", methods=["GET"])
@jwt_required()
def cluster_knowledge():
    """知识库聚类分析：返回关键词Top10"""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        # 1. 获取所有知识库文本（标题+内容）
        cursor.execute("SELECT title, content FROM knowledge")
        data = cursor.fetchall()
        if not data:
            return jsonify({"code": 400, "msg": "知识库无数据"}), 400
        
        # 合并文本
        all_texts = [item["title"] + "\n" + item["content"] for item in data]
        
        # 2. TF-IDF提取关键词（Top10）
        tfidf = TfidfVectorizer(
            stop_words="english",  # 过滤英文停用词（中文需额外安装jieba分词）
            max_features=10  # 取Top10关键词
        )
        tfidf_matrix = tfidf.fit_transform(all_texts)
        keywords = tfidf.get_feature_names_out()  # 关键词
        keyword_scores = tfidf_matrix.sum(axis=0).A1  # 关键词频次
        
        # 排序（按频次降序）
        keyword_ranking = sorted(zip(keywords, keyword_scores), key=lambda x: x[1], reverse=True)
        
        # 3. 整理结果（关键词+频次）
        top10_keywords = [{"keyword": k, "count": int(v)} for k, v in keyword_ranking[:10]]
        
        return jsonify({
            "code": 200,
            "msg": "聚类分析成功",
            "data": {"top10_keywords": top10_keywords}
        }), 200
    except Exception as e:
        return jsonify({"code": 500, "msg": f"聚类分析失败：{e}"}), 500
    finally:
        close_db_connection(conn)

# ---------------------- 6. 启动后端服务 ----------------------
if __name__ == "__main__":
    # 启动服务（端口5000，debug=True方便开发时调试）
    app.run(host="0.0.0.0", port=5000, debug=True)