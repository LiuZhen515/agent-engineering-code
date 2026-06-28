"""
最小 Harness 核心循环 — Listing 9.2

依赖: openai>=1.0

使用前请设置环境变量:
  export OPENAI_API_KEY=***          # API 密钥
  export OPENAI_BASE_URL=https://...    # API 地址
  export LLM_MODEL_NAME=gpt-4o-mini     # 模型名（可选，默认 gpt-4o-mini）

运行: python harness.py
"""
import json
import os
import sys
from typing import Callable, Optional


def _get_client():
    import openai
    api_key = os.environ.get("OPENAI_API_KEY")
    base_url = os.environ.get("OPENAI_BASE_URL")
    if not api_key:
        print("错误: 未设置环境变量 OPENAI_API_KEY")
        print("请设置: export OPENAI_API_KEY=***")
        sys.exit(1)
    if not base_url:
        print("错误: 未设置环境变量 OPENAI_BASE_URL")
        print("请设置: export OPENAI_BASE_URL=https://api.deepseek.com/v1")
        sys.exit(1)
    return openai.OpenAI(api_key=api_key, base_url=base_url)


def _get_model():
    return os.environ.get("LLM_MODEL_NAME", "gpt-4o-mini")


class Tool:
    """工具定义"""
    def __init__(self, name: str, fn: Callable, schema: dict):
        self.name = name
        self.fn = fn
        self.schema = schema


class Harness:
    """最小 Harness 核心循环

    通过环境变量自动获取客户端和模型名。
    """
    def __init__(self):
        self.client = _get_client()
        self.model = _get_model()
        self.tools: list[Tool] = []
        self.history: list[dict] = []
        self.system_prompt = ""
        self.max_steps = 20
        self.on_step: Optional[Callable] = None

    def register_tool(self, tool: Tool):
        self.tools.append(tool)

    def run(self, user_input: str) -> str:
        self.history.append({"role": "user", "content": user_input})
        for step in range(self.max_steps):
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": self.system_prompt},
                    *self.history,
                ],
                tools=[t.schema for t in self.tools],
            )
            msg = response.choices[0].message
            self.history.append(msg)
            if self.on_step:
                self.on_step(step, msg)
            if msg.tool_calls:
                for tc in msg.tool_calls:
                    tool = self._find_tool(tc.function.name)
                    if tool:
                        args = json.loads(tc.function.arguments)
                        result = tool.fn(**args)
                        self.history.append({
                            "role": "tool",
                            "tool_call_id": tc.id,
                            "content": str(result),
                        })
            else:
                return msg.content
        return "达到最大步数，任务未完成"

    def _find_tool(self, name: str) -> Optional[Tool]:
        for t in self.tools:
            if t.name == name:
                return t
        return None


if __name__ == "__main__":
    # 演示：创建 Harness 并运行一个简单请求
    h = Harness()
    h.system_prompt = "你是一个助手。"
    result = h.run("你好")
    print(f"结果: {result}")