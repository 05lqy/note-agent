"""
个人学习笔记助手 - Web UI 入口
基于 Gradio 提供网页交互界面
"""

import gradio as gr
import logging
import os
import sys
from src.agent import SimpleAgent
from src.tools import search_notes, summarize_notes
from src.guardrails import check_input_safety, check_path_safety

# 确保日志目录存在
os.makedirs("logs", exist_ok=True)

# 配置日志
logging.basicConfig(
    filename='logs/agent.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def run_agent_task(user_goal, history):
    """
    执行智能体任务，返回对话历史和执行日志
    history: list of {"role": "user"/"assistant", "content": "..."} dicts
    """
    if not user_goal or not user_goal.strip():
        history = history or []
        history.append({"role": "user", "content": user_goal})
        history.append({"role": "assistant", "content": "请输入一个有效的目标。"})
        return history, ""

    if history is None:
        history = []

    # 创建新的智能体实例
    agent = SimpleAgent()

    # 安全检查
    is_safe, message = check_input_safety(user_goal)
    if not is_safe:
        warning_msg = f"🛑 目标被安全护栏拒绝: {message}"
        history.append({"role": "user", "content": user_goal})
        history.append({"role": "assistant", "content": warning_msg})
        logger.warning(f"目标被拒绝: {message}")
        return history, warning_msg

    # 接收目标
    agent.receive_goal(user_goal)

    # 生成计划
    plan = agent._plan()
    if not plan:
        error_msg = "❌ 无法制定计划，任务终止。"
        history.append({"role": "user", "content": user_goal})
        history.append({"role": "assistant", "content": error_msg})
        return history, error_msg

    # 展示计划
    plan_text = "📋 执行计划:\n"
    for i, step in enumerate(plan, 1):
        plan_text += f"  步骤{i}: {step['action']}\n"
    logger.info(f"计划生成: {plan}")

    # 逐步执行
    execution_log = []
    all_results = []

    for i, step in enumerate(plan, 1):
        step_header = f"\n📌 步骤 {i}: {step['action']}"
        execution_log.append(step_header)

        result = agent._execute_step(step)
        logger.info(f"步骤 {i} 结果: {result}")

        if "error" in result:
            result_text = f"❌ 错误: {result.get('message', result['error'])}"
        elif "items" in result:
            items = result["items"]
            if items:
                result_text = f"找到 {len(items)} 条结果:\n"
                for j, item in enumerate(items, 1):
                    result_text += f"  [{j}] 来源: {item['source']}\n"
                    result_text += f"      内容: {item['content']}\n"
            else:
                result_text = "未找到匹配的笔记。"
        elif "summary" in result:
            result_text = f"📝 总结:\n{result['summary']}"
        else:
            result_text = str(result)

        execution_log.append(result_text)
        all_results.append(result_text)

    final_text = plan_text + "\n".join(all_results) + "\n\n✅ 任务执行完毕。"
    execution_log.append("\n✅ 任务执行完毕。")

    history.append({"role": "user", "content": user_goal})
    history.append({"role": "assistant", "content": final_text})

    log_text = "\n".join(execution_log)
    return history, log_text


def search_notes_only(query):
    """
    单独搜索笔记（快捷功能）
    """
    if not query or not query.strip():
        return "请输入搜索关键词。"

    is_safe, message = check_input_safety(query)
    if not is_safe:
        return f"🛑 输入被安全护栏拒绝: {message}"

    is_safe, message = check_path_safety("data", base_dir=".")
    if not is_safe:
        return f"🛑 路径不安全: {message}"

    result = search_notes(query.strip(), top_k=3, data_dir="data")
    if "error" in result:
        return f"❌ 搜索出错: {result.get('message', result['error'])}"

    items = result.get("items", [])
    if not items:
        return "未找到匹配的笔记。"

    output = f"找到 {len(items)} 条结果:\n\n"
    for i, item in enumerate(items, 1):
        output += f"【结果 {i}】来源: {item['source']}\n"
        output += f"{item['content']}\n\n"

    logger.info(f"笔记搜索: query={query}, results={len(items)}")
    return output


def check_model_status():
    """
    检测模型连通性
    """
    import time
    from src.model_client import call_model

    start_time = time.time()
    test_messages = [{"role": "user", "content": "你好，请用一句话介绍你自己。"}]

    try:
        result = call_model(test_messages, max_tokens=100)
        duration = time.time() - start_time

        if result and "choices" in result:
            content = result["choices"][0]["message"]["content"]
            usage = result.get("usage", {})
            token_info = f"prompt_tokens={usage.get('prompt_tokens', 'N/A')}, completion_tokens={usage.get('completion_tokens', 'N/A')}, total_tokens={usage.get('total_tokens', 'N/A')}"

            status = (
                f"✅ 模型连通成功！\n\n"
                f"模型名称: {os.getenv('MODEL_NAME', 'N/A')}\n"
                f"响应内容: {content}\n"
                f"耗时: {duration:.2f} 秒\n"
                f"词元统计: {token_info}"
            )
            logger.info(f"模型连通测试成功: duration={duration:.2f}s")
            return status
        else:
            msg = "❌ 模型连通失败，请检查API配置和网络。"
            logger.error("模型连通测试失败")
            return msg
    except Exception as e:
        msg = f"❌ 模型连通异常: {str(e)}"
        logger.error(f"模型连通异常: {e}")
        return msg


# ===== 构建Gradio界面 =====
with gr.Blocks(
    title="个人学习笔记助手",
) as demo:

    gr.Markdown(
        """
        # 📚 个人学习笔记助手

        基于AI智能体的个人学习笔记管理与检索工具。你可以：
        - 输入目标让智能体帮你 **搜索** 和 **总结** 笔记
        - 使用快捷搜索直接查找笔记内容
        - 检测模型连通性
        """
    )

    with gr.Tabs():
        # ===== Tab 1: 智能体对话 =====
        with gr.Tab("🤖 智能体对话"):
            with gr.Row():
                with gr.Column(scale=3):
                    chatbot = gr.Chatbot(
                        label="对话记录",
                        height=450,
                    )
                    with gr.Row():
                        goal_input = gr.Textbox(
                            placeholder="输入你的目标，例如：请帮我总结一下关于AI编程的笔记",
                            label="目标输入",
                            scale=4
                        )
                        submit_btn = gr.Button("🚀 执行", variant="primary", scale=1)
                    clear_btn = gr.Button("🗑️ 清空对话")

                with gr.Column(scale=1):
                    exec_log = gr.Textbox(
                        label="执行日志",
                        lines=20,
                        interactive=False,
                        max_lines=30
                    )

            # 示例输入
            gr.Examples(
                examples=[
                    "请帮我总结一下关于AI编程的笔记",
                    "搜索Python相关笔记",
                    "帮我查找关于机器学习的内容",
                ],
                inputs=goal_input,
            )

            # 事件绑定
            submit_btn.click(
                fn=run_agent_task,
                inputs=[goal_input, chatbot],
                outputs=[chatbot, exec_log]
            )
            goal_input.submit(
                fn=run_agent_task,
                inputs=[goal_input, chatbot],
                outputs=[chatbot, exec_log]
            )
            clear_btn.click(
                fn=lambda: ([], ""),
                outputs=[chatbot, exec_log]
            )

        # ===== Tab 2: 快捷搜索 =====
        with gr.Tab("🔍 快捷搜索"):
            search_input = gr.Textbox(
                placeholder="输入搜索关键词...",
                label="搜索笔记"
            )
            search_btn = gr.Button("搜索", variant="secondary")
            search_output = gr.Textbox(
                label="搜索结果",
                lines=15,
                interactive=False
            )

            search_btn.click(
                fn=search_notes_only,
                inputs=search_input,
                outputs=search_output
            )
            search_input.submit(
                fn=search_notes_only,
                inputs=search_input,
                outputs=search_output
            )

        # ===== Tab 3: 模型检测 =====
        with gr.Tab("🔧 模型检测"):
            check_btn = gr.Button("检测模型连通性", variant="secondary")
            check_output = gr.Textbox(
                label="检测结果",
                lines=10,
                interactive=False
            )
            check_btn.click(
                fn=check_model_status,
                outputs=check_output
            )

    gr.Markdown(
        """
        ---
        **提示**: 
        - 智能体会自动搜索和总结你的笔记
        - 敏感词（如"删除"、"格式化"等）会被安全护栏拦截
        - 模型检测用于验证API配置是否正确
        """
    )


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="个人学习笔记助手 Web UI")
    parser.add_argument("--host", type=str, default="127.0.0.1", help="监听地址")
    parser.add_argument("--port", type=int, default=7860, help="监听端口")
    parser.add_argument("--share", action="store_true", help="创建公开分享链接")
    args = parser.parse_args()

    logger.info(f"启动Web UI: host={args.host}, port={args.port}")
    print(f"🌐 个人学习笔记助手 Web UI 启动中...")
    print(f"   访问地址: http://{args.host}:{args.port}")
    if args.share:
        print("   公开分享链接已启用")

    demo.launch(
        server_name=args.host,
        server_port=args.port,
        share=args.share,
        inbrowser=True,
        theme=gr.themes.Soft(primary_hue="blue")
    )
