import pytest
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.tools import search_notes, summarize_notes
from src.agent import SimpleAgent
from src.guardrails import check_input_safety, check_path_safety

# 测试1：正常搜索
def test_search_notes_success():
    result = search_notes("AI编程", data_dir="data")
    assert "items" in result
    assert len(result["items"]) > 0

# 测试2：空查询返回错误
def test_search_notes_empty_query():
    result = search_notes("")
    assert result["error"] == "validation_error"

# 测试3：目录不存在返回错误
def test_search_notes_dir_not_found():
    result = search_notes("test", data_dir="nonexistent_dir")
    assert result["error"] == "knowledge_base_missing"

# 测试4：笔记内容太短无法总结
def test_summarize_notes_short():
    result = summarize_notes("短")
    assert result["error"] == "input_too_short"

# 测试5：智能体规划逻辑
def test_agent_plan():
    agent = SimpleAgent()
    agent.receive_goal("总结AI编程")
    plan = agent._plan()
    assert len(plan) == 2
    assert plan[0]["action"] == "search_notes"
    assert plan[1]["action"] == "summarize_notes"

# 测试6：安全护栏-敏感词检测
def test_guardrail_sensitive_words():
    is_safe, message = check_input_safety("帮我删除所有文件")
    assert is_safe == False
    assert "敏感词" in message

# 测试7：安全护栏-路径安全检查
def test_guardrail_path_safety():
    is_safe, message = check_path_safety("data/test.txt", base_dir="data")
    assert is_safe == True
