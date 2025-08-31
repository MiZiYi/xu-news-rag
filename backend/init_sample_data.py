#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
初始化示例数据并重建FAISS索引
"""

import sqlite3
import faiss
import numpy as np
from utils.db_sqlite import get_db_connection, close_db_connection
from utils.embedding_simple import text_to_vector

def init_sample_data():
    """初始化示例数据"""
    
    # 示例数据
    sample_data = [
        {
            "title": "人工智能技术发展概述",
            "content": "人工智能（AI）是计算机科学的一个分支，旨在创建能够执行通常需要人类智能的任务的系统。近年来，AI技术在机器学习、深度学习、自然语言处理等领域取得了重大突破。主要应用包括语音识别、图像识别、自动驾驶、医疗诊断等。",
            "tags": "AI,机器学习,深度学习",
            "type": "科技"
        },
        {
            "title": "机器学习算法基础",
            "content": "机器学习是人工智能的核心技术之一，通过算法让计算机从数据中学习模式。主要算法包括监督学习（如线性回归、决策树、支持向量机）、无监督学习（如聚类、降维）和强化学习。深度学习是机器学习的一个子集，使用神经网络模拟人脑的工作方式。",
            "tags": "机器学习,算法,神经网络",
            "type": "科技"
        },
        {
            "title": "区块链技术应用前景",
            "content": "区块链是一种分布式账本技术，具有去中心化、不可篡改、透明性等特点。主要应用领域包括加密货币、供应链管理、数字身份、智能合约等。比特币是区块链技术的第一个成功应用，以太坊则引入了智能合约概念。",
            "tags": "区块链,加密货币,智能合约",
            "type": "科技"
        },
        {
            "title": "云计算发展趋势",
            "content": "云计算是一种通过互联网提供计算资源的服务模式，包括基础设施即服务（IaaS）、平台即服务（PaaS）和软件即服务（SaaS）。主要优势包括成本效益、可扩展性、灵活性等。主要提供商包括AWS、Azure、Google Cloud等。",
            "tags": "云计算,IaaS,PaaS,SaaS",
            "type": "科技"
        },
        {
            "title": "大数据分析技术",
            "content": "大数据是指规模庞大、复杂多样、高速增长的数据集合。大数据分析技术包括数据采集、存储、处理、分析和可视化。主要技术栈包括Hadoop、Spark、Kafka、Elasticsearch等。应用领域包括商业智能、科学研究、政府决策等。",
            "tags": "大数据,Hadoop,Spark,数据分析",
            "type": "科技"
        },
        {
            "title": "股票市场投资策略",
            "content": "股票投资是个人和机构参与资本市场的重要方式。投资策略包括价值投资、成长投资、技术分析、量化投资等。风险管理是投资成功的关键，包括分散投资、止损策略、定期再平衡等。",
            "tags": "股票,投资,风险管理",
            "type": "财经"
        },
        {
            "title": "数字货币市场分析",
            "content": "数字货币是基于区块链技术的虚拟货币，比特币是最著名的代表。数字货币市场具有高波动性、24小时交易、全球化等特点。投资数字货币需要考虑技术风险、监管风险、市场风险等因素。",
            "tags": "数字货币,比特币,区块链",
            "type": "财经"
        },
        {
            "title": "新能源汽车产业发展",
            "content": "新能源汽车是汽车产业的重要发展方向，包括纯电动汽车、混合动力汽车、燃料电池汽车等。主要优势包括环保、节能、智能化等。特斯拉、比亚迪、蔚来等是行业领先企业。",
            "tags": "新能源汽车,电动汽车,环保",
            "type": "财经"
        },
        {
            "title": "世界杯足球赛历史",
            "content": "世界杯足球赛是国际足联主办的最高级别足球赛事，每四年举办一次。首届世界杯于1930年在乌拉圭举办，巴西队是历史上获得冠军最多的球队。世界杯不仅是体育盛事，也是全球文化交流的重要平台。",
            "tags": "世界杯,足球,体育",
            "type": "体育"
        },
        {
            "title": "奥运会精神与价值",
            "content": "奥运会是国际奥委会主办的综合性体育赛事，包括夏季奥运会和冬季奥运会。奥运会精神包括友谊、团结、公平竞争等。奥运会不仅是体育竞技，也是促进世界和平与发展的重要平台。",
            "tags": "奥运会,体育,和平",
            "type": "体育"
        }
    ]
    
    # 连接数据库
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # 清空现有数据
        cursor.execute("DELETE FROM knowledge")
        print("已清空现有知识库数据")
        
        # 插入示例数据
        for i, item in enumerate(sample_data, 1):
            cursor.execute("""
                INSERT INTO knowledge (title, content, tags, created_at, updated_at)
                VALUES (?, ?, ?, datetime('now'), datetime('now'))
            """, (item["title"], item["content"], item["tags"]))
            print(f"已添加示例数据 {i}: {item['title']}")
        
        conn.commit()
        print(f"成功添加 {len(sample_data)} 条示例数据")
        
    except Exception as e:
        conn.rollback()
        print(f"添加数据失败: {e}")
        return False
    finally:
        close_db_connection(conn)
    
    return True

def rebuild_faiss_index():
    """重建FAISS索引"""
    
    try:
        # 获取所有知识库数据
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, title, content FROM knowledge")
        data = cursor.fetchall()
        close_db_connection(conn)
        
        if not data:
            print("知识库中没有数据，无法构建索引")
            return False
        
        print(f"开始为 {len(data)} 条数据构建FAISS索引...")
        
        # 为每条数据生成向量
        vectors = []
        for i, row in enumerate(data):
            # 将标题和内容合并作为文本
            text = f"{row['title']} {row['content']}"
            print(f"处理第 {i+1} 条数据: {row['title'][:30]}...")
            
            try:
                vector = text_to_vector(text)
                if vector is not None and len(vector) > 0:
                    vectors.append(vector)
                    print(f"  向量生成成功，维度: {len(vector)}")
                else:
                    print(f"  向量生成失败: 返回None或空向量")
            except Exception as e:
                print(f"  向量生成异常: {e}")
                continue
        
        if not vectors:
            print("无法生成向量，索引构建失败")
            return False
        
        # 转换为numpy数组
        vectors_np = np.array(vectors, dtype=np.float32)
        print(f"生成了 {len(vectors_np)} 个向量，维度: {vectors_np.shape}")
        
        # 检查向量是否包含NaN或无穷大值
        if np.any(np.isnan(vectors_np)) or np.any(np.isinf(vectors_np)):
            print("警告: 向量中包含NaN或无穷大值，正在清理...")
            vectors_np = np.nan_to_num(vectors_np, nan=0.0, posinf=1.0, neginf=-1.0)
        
        # 创建新的FAISS索引
        dimension = vectors_np.shape[1]  # 向量维度
        print(f"创建FAISS索引，维度: {dimension}")
        faiss_index = faiss.IndexFlatL2(dimension)
        
        # 添加向量到索引
        print("正在添加向量到FAISS索引...")
        faiss_index.add(vectors_np)
        
        # 保存索引
        faiss.write_index(faiss_index, "news_index.faiss")
        print(f"FAISS索引构建成功，包含 {faiss_index.ntotal} 个向量")
        
        return True
        
    except Exception as e:
        print(f"构建FAISS索引失败: {e}")
        return False

def main():
    """主函数"""
    print("=== 初始化示例数据和FAISS索引 ===")
    
    # 1. 初始化示例数据
    print("\n1. 初始化示例数据...")
    if not init_sample_data():
        print("初始化示例数据失败")
        return
    
    # 2. 重建FAISS索引
    print("\n2. 重建FAISS索引...")
    if not rebuild_faiss_index():
        print("重建FAISS索引失败")
        return
    
    print("\n=== 初始化完成 ===")
    print("现在可以正常使用搜索功能了！")

if __name__ == "__main__":
    main()
