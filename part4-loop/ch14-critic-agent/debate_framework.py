"""
多 Agent 辩论框架 — Listing 14.1

使用 LLM 实现提议-质疑-仲裁的三轮辩论循环。

依赖: openai>=1.0

使用前请设置环境变量:
  export OPENAI_API_KEY=***          # API 密钥
  export OPENAI_BASE_URL=https://...    # API 地址（国内用户可设为 DeepSeek / 月之暗面 等兼容接口）
  export LLM_MODEL_NAME=gpt-4o-mini     # 模型名（可选，默认 gpt-4o-mini）

运行: python debate_framework.py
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


def llm_call(client, model: str, prompt: str) -> str:
    """调用 LLM 获取回复"""
    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=200,
    )
    return response.choices[0].message.content.strip()


def debate(client, model, topic: str, rounds: int = 3, verbose: bool = True) -> str:
    """多 Agent 辩论循环：提议 → 质疑 → 仲裁

    用一个 LLM 依次扮演提议者、质疑者、仲裁者三个角色，
    在每轮辩论中逐步收敛到更完善的结论。
    """
    def _proposer(ctx: str) -> str:
        return llm_call(client, model,
            f"你是一位严谨的技术提议者。请基于以下上下文提出你的方案。\n\n上下文: {ctx}")

    def _critic(ctx: str) -> str:
        return llm_call(client, model,
            f"你是一位挑剔的质疑者。请对以下方案提出尖锐但建设性的质疑。\n\n上下文: {ctx}")

    def _moderator(proposal: str, critique: str) -> str:
        return llm_call(client, model,
            f"你是一位公正的仲裁者。请综合以下提议和质疑，给出最终判断。\n\n"
            f"提议: {proposal}\n质疑: {critique}")

    context = f"主题: {topic}"
    for r in range(rounds):
        proposal = _proposer(context)
        critique = _critic(f"{context}\n提议: {proposal}")
        verdict = _moderator(proposal, critique)
        context += f"\n第 {r+1} 轮裁定: {verdict}"
        if verbose:
            print(f"--- 第 {r+1} 轮 ---")
            print(f"提议: {proposal}")
            print(f"质疑: {critique}")
            print(f"裁定: {verdict}")
            print()
    return verdict


if __name__ == "__main__":
    client = _get_client()
    model = _get_model()
    final = debate(client, model, "这段代码的时间复杂度是否可接受？")
    print(f"最终结论: {final}")