"""
双层评分流水线 (pytest) — Listing 4.3

依赖: openai>=1.0, pytest>=7.0

使用前请设置环境变量:
  export OPENAI_API_KEY=***          # API 密钥（LLM Judge 评分需要）
  export OPENAI_BASE_URL=https://...    # API 地址

运行: pytest double_layer_scoring.py -v
"""
import json
import os
import re
import sys
import pytest


def _get_client():
    """从环境变量创建 OpenAI 客户端"""
    import openai
    api_key = os.environ.get("OPENAI_API_KEY")
    base_url = os.environ.get("OPENAI_BASE_URL")
    if not api_key or not base_url:
        pytest.skip("需要设置 OPENAI_API_KEY 和 OPENAI_BASE_URL")
    return openai.OpenAI(api_key=api_key, base_url=base_url)


def _get_model():
    """从环境变量获取模型名，未设置时使用默认值"""
    return os.environ.get("LLM_MODEL_NAME", "gpt-4o-mini")


def rule_based_score(output: str) -> dict:
    """规则评分: 检查格式合规性"""
    result = {"format_valid": False, "issues": []}
    try:
        parsed = json.loads(output)
        result["format_valid"] = True
        result["parsed"] = parsed
    except json.JSONDecodeError as e:
        result["issues"].append(f"JSON 解析失败: {e}")
    return result


def llm_judge_score(output: str, expected: str) -> float:
    """LLM-as-Judge 评分: 检查语义质量

    使用 LLM 评估实际输出是否满足预期需求。
    需要配置 OPENAI_API_KEY 和 OPENAI_BASE_URL 环境变量。
    """
    client = _get_client()
    model = _get_model()
    judge_prompt = (
        f"请评估以下输出是否满足预期需求。\n"
        f"预期：{expected}\n"
        f"实际输出：{output}\n"
        f"请给出 0-1 之间的分数，仅输出数字。"
    )
    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": judge_prompt}],
    )
    text = response.choices[0].message.content
    match = re.search(r"(\d+\.?\d*)", text)
    score = float(match.group(1)) if match else 0.5
    return min(score, 1.0)


def test_evaluation_pipeline():
    """验收标准: 双层评分流水线可正确区分合格与不合格输出"""
    good_output = (
        '{"answer": "列表推导式是 Python 的一种语法糖。", "confidence": 0.95}'
    )
    bad_output = "我不知道这个问题的答案。"

    good_rules = rule_based_score(good_output)
    bad_rules = rule_based_score(bad_output)
    assert good_rules["format_valid"] is True
    assert bad_rules["format_valid"] is False


def test_llm_judge_self_consistency():
    """验收标准: 同一输出在 3 次评分中的标准差 <= 0.15"""
    output = '{"answer": "map() 返回一个迭代器。", "confidence": 0.9}'
    scores = [llm_judge_score(output, "解释 Python map 函数") for _ in range(3)]
    import statistics
    assert statistics.stdev(scores) <= 0.15, (
        f"评分标准差 {statistics.stdev(scores):.3f} 过大"
    )