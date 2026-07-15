import logging
from .tools import search_notes, summarize_notes
from .guardrails import check_input_safety, check_path_safety

logging.basicConfig(filename='logs/agent.log', level=logging.INFO, 
                    format='%(asctime)s - %(levelname)s - %(message)s')

class SimpleAgent:
    def __init__(self):
        self.goal = ""
        self.step_count = 0
        self.max_steps = 3
        self._last_search_result = ""
        logging.info("智能体初始化完成")

    def receive_goal(self, goal):
        is_safe, message = check_input_safety(goal)
        if not is_safe:
            print(f"🛑 目标被安全护栏拒绝: {message}")
            logging.warning(f"目标被拒绝: {message}")
            self.goal = ""
            return
        self.goal = goal
        logging.info(f"接收到新目标: {goal}")
        print(f"🎯 目标已接收: {goal}")

    def run(self):
        if not self.goal:
            print("❌ 没有有效目标，任务终止。")
            return
        logging.info("开始执行任务")
        print("🚀 智能体开始工作...")
        
        plan = self._plan()
        if not plan:
            print("❌ 无法制定计划，任务终止。")
            return
        
        for step in plan:
            self.step_count += 1
            if self.step_count > self.max_steps:
                print(f"⚠️ 达到最大执行步骤 {self.max_steps}，终止。")
                break
            print(f"📌 执行步骤 {self.step_count}: {step['action']}")
            result = self._execute_step(step)
            print(f"📋 执行结果: {result}")
            logging.info(f"步骤 {self.step_count} 结果: {result}")
        print("✅ 智能体工作结束。")

    def _plan(self):
        if "总结" in self.goal:
            # 提取关键词：去掉前缀和后缀
            query = self.goal.replace("请帮我总结一下关于", "").replace("的笔记", "").strip()
            return [
                {"action": "search_notes", "params": {"query": query}},
                {"action": "summarize_notes", "params": {"note_content": "{{search_result}}"}}
            ]
        else:
            return [{"action": "search_notes", "params": {"query": self.goal}}]

    def _execute_step(self, step):
        action = step["action"]
        params = step["params"].copy()
        
        if action == "search_notes":
            data_dir = params.get("data_dir", "data")
            is_safe, message = check_path_safety(data_dir, base_dir=".")
            if not is_safe:
                return {"error": "security_violation", "message": message}
            result = search_notes(params.get("query"), top_k=2, data_dir=data_dir)
            if "items" in result and result["items"]:
                self._last_search_result = result["items"][0]["content"]
            return result
        
        elif action == "summarize_notes":
            if params.get("note_content") == "{{search_result}}":
                params["note_content"] = getattr(self, '_last_search_result', "没有找到内容。")
            return summarize_notes(params["note_content"])
        else:
            return {"error": "未知动作"}

if __name__ == "__main__":
    agent = SimpleAgent()
    agent.receive_goal("请帮我总结一下关于AI编程的笔记")
    agent.run()