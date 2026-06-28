"""
ReAct 循环核心实现 — Listing 13.1 (基于 Ch9 最小 Harness)

依赖: openai>=1.0

使用前请设置环境变量:
  export OPENAI_API_KEY=sk-xxx          # API 密钥
  export OPENAI_BASE_URL=https://...    # API 地址（国内用户可设为 DeepSeek / 月之暗面 等兼容接口）
  export LLM_MODEL_NAME=gpt-4o-mini     # 模型名（可选，默认 gpt-4o-mini）

运行: python react_cycle.py
"""
import json
import os
import sys


def _get_client():
    """从环境变量创建 OpenAI 客户端"""
    import openai
    api_key = os.environ.get("OPENAI_API_KEY")
    base_url = os.environ.get("OPENAI_BASE_URL")
    if not api_key:
        print("错误: 未设置环境变量 OPENAI_API_KEY")
        print("请设置: export OPENAI_API_KEY=sk-xxx")
        sys.exit(1)
    if not base_url:
        print("错误: 未设置环境变量 OPENAI_BASE_URL")
        print('请设置: export OPENAI_BASE_URL=https://api.deepseek.com/v1')
        sys.exit(1)
    return openai.OpenAI(api_key=api_key, base_url=base_url)


def _get_model():
    """从环境变量获取模型名，未设置时使用默认值"""
    return os.environ.get("LLM_MODEL_NAME", "gpt-4o-mini")


def execute_tool(name: str, args: dict):
    """执行工具（需接入具体工具系统，此处仅作演示）"""
    raise NotImplementedError("需接入具体的工具系统，请参考 Ch10 工具系统设计")


def react_cycle(model, system_prompt, tools, user_input, max_steps=10, seed=42):
    """ReAct 循环: Thought -> Action -> Observation

    参数:
        model: 模型名称
        system_prompt: 系统提示词
        tools: 工具定义列表（OpenAI function calling 格式）
        user_input: 用户输入
        max_steps: 最大循环步数
        seed: 随机种子（部分模型支持）
    """
    import openai
    client = _get_client()
    history = [{"role": "user", "content": user_input}]
    for step in range(max_steps):
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "system", "content": system_prompt}, *history],
            tools=tools if tools else None,
            seed=seed,
        )
        msg = response.choices[0].message
        history.append(msg)
        if not msg.tool_calls:
            return msg.content
        for tc in msg.tool_calls:
            result = execute_tool(tc.function.name, json.loads(tc.function.arguments))
            history.append({
                "role": "tool",
                "tool_call_id": tc.id,
                "content": json.dumps(result),
            })
    return "达到最大步数，任务未完成"


if __name__ == "__main__":
    client = _get_client()
    model = _get_model()
    result = react_cycle(model, "你是一个助手。", [], "你好")
    print(f"结果: {result}")