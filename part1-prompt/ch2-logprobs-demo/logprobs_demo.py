"""
logprobs 诊断脚本 — 检测提示词歧义 (Listing 2.1)

依赖: openai>=1.0

使用前请设置环境变量:
  export OPENAI_API_KEY=***          # API 密钥
  export OPENAI_BASE_URL=https://...    # API 地址
  export LLM_MODEL_NAME=gpt-4o-mini     # 模型名（可选，默认 gpt-4o-mini）

运行: python logprobs_demo.py

注意: logprobs 功能需要模型支持。已知支持 logprobs 的模型：
  - OpenAI: gpt-4o-mini, gpt-4o, gpt-4-turbo 等
  - Anthropic Claude 系列（通过 Anthropic API）
  不支持 logprobs 的模型：
  - DeepSeek 系列
  如果你使用的模型不支持 logprobs，脚本会给出明确的诊断提示。
"""
import os
import sys
import statistics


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


def probe_logprobs_support(client, model):
    import openai
    try:
        client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": "test"}],
            max_tokens=1,
            logprobs=True,
            top_logprobs=1,
        )
        return True
    except (openai.BadRequestError, openai.APIError):
        return False


def diagnose_prompt(prompt, client, model):
    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=50,
        logprobs=True,
        top_logprobs=5,
        seed=42,
    )
    lp_content = response.choices[0].logprobs
    if lp_content is None or lp_content.content is None:
        return {
            "mean_logprob": 0.0,
            "std_logprob": 0.0,
            "min_token": "<无数据>",
            "min_logprob": 0.0,
            "total_tokens": 0,
            "note": "当前模型未返回 logprobs 数据",
        }
    logprobs_list = [t.logprob for t in lp_content.content]
    mean = statistics.mean(logprobs_list)
    std = statistics.stdev(logprobs_list) if len(logprobs_list) > 1 else 0.0
    min_lp = min(logprobs_list)
    min_idx = logprobs_list.index(min_lp)
    return {
        "mean_logprob": round(mean, 3),
        "std_logprob": round(std, 3),
        "min_token": lp_content.content[min_idx].token,
        "min_logprob": round(min_lp, 3),
        "total_tokens": len(logprobs_list),
    }


if __name__ == "__main__":
    client = _get_client()
    model = _get_model()

    # 探测模型是否支持 logprobs
    if not probe_logprobs_support(client, model):
        print(f"当前模型 ({model}) 不支持 logprobs 参数。")
        print()
        print("本脚本需要模型支持 logprobs 才能分析提示词清晰度。")
        print("请更换为支持 logprobs 的模型，例如：")
        print("  - gpt-4o-mini (推荐，默认值)")
        print("  - gpt-4o")
        print("  - gpt-4-turbo")
        print()
        print("设置方式：")
        print("  export LLM_MODEL_NAME=gpt-4o-mini")
        print("  export OPENAI_BASE_URL=<你的 API 地址>")
        print("  export OPENAI_API_KEY=*** API 密钥>")
        print()
        print("如果你正在使用 DeepSeek 等国内 API，可以：")
        print("  1. 改用 OpenAI 兼容的 API 代理（需支持 gpt-4o-mini 及以上模型）")
        print("  2. 或部署支持 logprobs 的开源模型（如 vLLM 启动时加 --logprobs 参数）")
        sys.exit(0)

    # 执行实际诊断
    clear = "列出 Python 列表排序的三种方法并对比时间复杂度"
    vague = "给我讲一下排序的事情"
    r_clear = diagnose_prompt(clear, client, model)
    r_vague = diagnose_prompt(vague, client, model)
    print(f"清晰提示词 — 均值: {r_clear['mean_logprob']}, 标准差: {r_clear['std_logprob']}")
    print(f"模糊提示词 — 均值: {r_vague['mean_logprob']}, 标准差: {r_vague['std_logprob']}")