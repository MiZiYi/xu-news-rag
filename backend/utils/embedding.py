from sentence_transformers import SentenceTransformer

# 加载推荐的嵌入模型（第一次运行会自动下载，约100MB）
embedding_model = SentenceTransformer('all-MiniLM-L6-v2')

def text_to_vector(text):
    """文本转向量：输入文本，返回向量（列表格式）"""
    if not text:
        return None
    # 模型生成向量（默认是768维的列表）
    vector = embedding_model.encode(text, convert_to_tensor=False)
    return vector.tolist()  # 转成列表，方便后续存储

# 测试：运行该文件，看是否能生成向量
if __name__ == "__main__":
    test_text = "今天天气很好，适合去公园玩。"
    vector = text_to_vector(test_text)
    print(f"文本向量长度：{len(vector)}")  # 应该输出768
    print(f"向量前5个值：{vector[:5]}")  # 输出前5个数字，证明成功