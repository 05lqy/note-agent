import os

SENSITIVE_WORDS = ["删除", "格式化", "密码", "转账", "rm -rf"]

def check_input_safety(user_input):
    if not user_input:
        return False, "输入为空"
    for word in SENSITIVE_WORDS:
        if word in user_input:
            return False, f"检测到敏感词: '{word}'"
    return True, "输入安全"

def check_path_safety(filepath, base_dir="data"):
    abs_path = os.path.abspath(filepath)
    abs_base = os.path.abspath(base_dir)
    if not abs_path.startswith(abs_base):
        return False, f"路径不在允许目录内"
    return True, "路径安全"
