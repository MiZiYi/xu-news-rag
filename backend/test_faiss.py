#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试FAISS索引和搜索功能
"""

import faiss
import numpy as np
from utils.embedding_simple import text_to_vector

def test_faiss_index():
    """测试FAISS索引"""
    try:
        # 加载FAISS索引
        print("正在加载FAISS索引...")
        faiss_index = faiss.read_index("news_index.faiss")
        print(f"FAISS索引加载成功！")
        print(f"索引中的向量数量: {faiss_index.ntotal}")
        print(f"向量维度: {faiss_index.d}")
        
        # 测试搜索
        test_query = "什么是人工智能"
        print(f"\n测试查询: {test_query}")
        
        # 生成查询向量
        query_vector = text_to_vector(test_query)
        if query_vector is None:
            print("查询向量生成失败")
            return False
        
        print(f"查询向量维度: {len(query_vector)}")
        
        # 执行搜索
        query_np = np.array([query_vector], dtype=np.float32)
        print("执行FAISS搜索...")
        
        try:
            distances, indices = faiss_index.search(query_np, 3)
            print(f"搜索成功！")
            print(f"距离: {distances[0]}")
            print(f"索引: {indices[0]}")
            
            # 检查结果
            valid_indices = [indices[0][i] for i in range(3) if distances[0][i] < 100]
            print(f"有效结果数量: {len(valid_indices)}")
            
            return True
            
        except Exception as e:
            print(f"FAISS搜索失败: {e}")
            return False
            
    except Exception as e:
        print(f"加载FAISS索引失败: {e}")
        return False

def test_embedding():
    """测试向量生成"""
    test_texts = [
        "什么是人工智能",
        "机器学习算法",
        "区块链技术"
    ]
    
    print("测试向量生成:")
    for text in test_texts:
        vector = text_to_vector(text)
        if vector is not None:
            print(f"文本: {text}")
            print(f"向量维度: {len(vector)}")
            print(f"向量范数: {np.linalg.norm(vector):.4f}")
            print(f"向量范围: [{np.min(vector):.4f}, {np.max(vector):.4f}]")
            print()
        else:
            print(f"文本 '{text}' 向量生成失败")
            print()

if __name__ == "__main__":
    print("=== FAISS索引和搜索功能测试 ===")
    
    print("\n1. 测试向量生成:")
    test_embedding()
    
    print("\n2. 测试FAISS索引:")
    if test_faiss_index():
        print("✅ 所有测试通过！")
    else:
        print("❌ 测试失败！")

