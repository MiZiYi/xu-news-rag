#!/usr/bin/env python3
"""
简化的文本向量化工具 - 使用随机向量替代预训练模型
用于测试和开发环境
"""

import numpy as np
import hashlib

def text_to_vector(text: str, dim: int = 384) -> np.ndarray:
    """
    将文本转换为向量表示
    在生产环境中应使用预训练模型，这里使用基于哈希的随机向量作为替代
    
    Args:
        text: 输入文本
        dim: 向量维度
        
    Returns:
        numpy数组格式的向量
    """
    if not text:
        return np.zeros(dim, dtype=np.float32)
    
    # 使用文本的哈希值生成伪随机向量
    text_hash = hashlib.md5(text.encode('utf-8')).hexdigest()
    
    # 将哈希值转换为固定维度的向量
    vector = np.zeros(dim, dtype=np.float32)
    for i in range(dim):
        # 使用哈希值的不同部分生成向量元素
        hash_part = text_hash[i % len(text_hash)] + text_hash[(i + 1) % len(text_hash)]
        vector[i] = (int(hash_part, 16) % 1000) / 1000.0 - 0.5
    
    # 归一化向量
    norm = np.linalg.norm(vector)
    if norm > 0:
        vector = vector / norm
    
    return vector.astype(np.float32)

def vector_similarity(vec1: np.ndarray, vec2: np.ndarray) -> float:
    """
    计算两个向量的余弦相似度
    
    Args:
        vec1: 第一个向量
        vec2: 第二个向量
        
    Returns:
        余弦相似度 (-1 到 1)
    """
    if np.all(vec1 == 0) or np.all(vec2 == 0):
        return 0.0
    
    dot_product = np.dot(vec1, vec2)
    norm1 = np.linalg.norm(vec1)
    norm2 = np.linalg.norm(vec2)
    
    if norm1 == 0 or norm2 == 0:
        return 0.0
    
    return dot_product / (norm1 * norm2)

# 测试函数
if __name__ == "__main__":
    # 测试文本向量化
    test_texts = [
        "人工智能是未来的发展方向",
        "机器学习是人工智能的一个分支",
        "Python是一种编程语言"
    ]
    
    vectors = [text_to_vector(text) for text in test_texts]
    
    print("文本向量化测试:")
    for i, (text, vec) in enumerate(zip(test_texts, vectors)):
        print(f"文本 {i+1}: {text}")
        print(f"向量维度: {len(vec)}")
        print(f"向量范数: {np.linalg.norm(vec):.4f}")
        print()
    
    # 测试相似度计算
    print("相似度测试:")
    sim1 = vector_similarity(vectors[0], vectors[1])
    sim2 = vector_similarity(vectors[0], vectors[2])
    print(f"文本1和文本2的相似度: {sim1:.4f}")
    print(f"文本1和文本3的相似度: {sim2:.4f}")
