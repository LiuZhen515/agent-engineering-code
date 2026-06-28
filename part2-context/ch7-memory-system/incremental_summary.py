"""
增量摘要函数 — Ch7 动手题 1

实现定义 7.1 的增量摘要函数 f(S_{t-1}, D_t)：
将旧摘要和新对话合并为更新后的摘要，摘要长度守恒。

依赖: openai>=1.0

使用前请设置环境变量:
  export OPENAI_API_KEY=***          # API 密钥
  export OPENAI_BASE_URL=https://...    # API 地址
  export LLM_MODEL_NAME=gpt-4o-mini     # 模型名（可选，默认 gpt-4o-mini）
"""
import os
import sys


def _get_client():
    """从环境变量创建 OpenAI 客户端"""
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
    """从环境变量获取模型名，未设置时使用默认值"""
    return os.environ.get("LLM_MODEL_NAME", "gpt-4o-mini")


def incremental_summarize(
    old_summary: str,
    new_dialogue: str,
    max_tokens: int = 500,
    model: str = "",
) -> str:
    """增量摘要函数 f(S_{t-1}, D_t) — 定义 7.1

    将旧摘要和新对话合并为一个更新后的摘要。
    摘要长度不超过 max_tokens Token。
    """
    if not model:
        model = _get_model()
    import openai
    client = _get_client()
    prompt = (
        f"你正在维护一份对话摘要。请基于之前的摘要和新的对话，"
        f"生成一个更新后的摘要，不超过 {max_tokens} Token。\n\n"
        f"之前的摘要：{old_summary}\n\n"
        f"新的对话：{new_dialogue}\n\n"
        f"更新后的摘要："
    )
    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=max_tokens,
    )
    return response.choices[0].message.content.strip()


def memory_score(
    importance: float,
    hours_ago: float,
    access_count: int,
    w_base: float = 0.3,
    w_recency: float = 0.4,
    w_frequency: float = 0.3,
    decay_lambda: float = 0.1,
) -> float:
    """Generative Agents 风格记忆评分模型 — Ch7 7.2.3 节

    S = w_base + w_recency * exp(-λ * Δt) + w_frequency * log(N)

    此函数无需 API 调用，仅依赖数学计算。
    """
    import math
    recency_score = w_recency * math.exp(-decay_lambda * hours_ago)
    frequency_score = w_frequency * math.log(max(access_count, 1))
    return w_base + recency_score + frequency_score


if __name__ == "__main__":
    # 记忆评分演示（无需 API key）
    score = memory_score(
        importance=0.8, hours_ago=2, access_count=5
    )
    print(f"记忆评分: {score:.3f}")