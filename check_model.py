import sys
import time
from src.model_client import call_model

def main():
    print("开始测试模型连通性...")
    start_time = time.time()
    
    test_messages = [{"role": "user", "content": "你好，请用一句话介绍你自己。"}]
    result = call_model(test_messages)
    
    end_time = time.time()
    duration = end_time - start_time
    
    if result and "choices" in result:
        content = result["choices"][0]["message"]["content"]
        print(f"✅ 模型连通成功！")
        print(f"模型名称: student-qwen")
        print(f"响应内容: {content}")
        print(f"耗时: {duration:.2f} 秒")
        usage = result.get("usage", {})
        if usage:
            print(f"词元统计: {usage}")
    else:
        print("❌ 模型连通失败，请检查API配置和网络。")
        sys.exit(1)

if __name__ == "__main__":
    main()
