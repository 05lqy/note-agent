import os

def search_notes(query, top_k=3, data_dir="data"):
    """
    MCP风格工具契约:
    工具名称: search_notes
    用途: 在指定的本地笔记目录中搜索与查询匹配的笔记片段
    输入: query: 字符串, top_k: 整数(1-5), data_dir: 字符串
    输出: {"items": [{"content": "匹配文本", "source": "文件名"}]}
    失败: query为空返回 validation_error, 目录不存在返回 knowledge_base_missing
    安全边界: 只读取项目 data_dir 目录下的 .txt 文件
    """
    if not query or not query.strip():
        return {"error": "validation_error", "message": "查询关键词不能为空"}
    
    if not os.path.exists(data_dir):
        return {"error": "knowledge_base_missing", "message": f"目录 '{data_dir}' 不存在"}

    results = []
    for filename in os.listdir(data_dir):
        if filename.endswith(".txt"):
            filepath = os.path.join(data_dir, filename)
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    content = f.read()
                    if query.lower() in content.lower():
                        results.append({
                            "content": content.strip()[:200] + "...",
                            "source": filename
                        })
            except Exception as e:
                print(f"读取文件 {filename} 出错: {e}")
    
    return {"items": results[:top_k]}

def summarize_notes(note_content):
    if not note_content or len(note_content) < 10:
        return {"error": "input_too_short", "message": "笔记内容太短"}
    
    from .model_client import call_model
    prompt = f"请总结以下笔记内容：\n\n{note_content[:1000]}"
    messages = [{"role": "user", "content": prompt}]
    result = call_model(messages, max_tokens=200)
    
    if result and "choices" in result:
        return {"summary": result["choices"][0]["message"]["content"]}
    else:
        return {"error": "summarization_failed", "message": "调用模型失败"}
