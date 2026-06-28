"""
Golden Set 回归测试脚本 (pytest) — Listing 4.2

依赖: openai>=1.0, jinja2>=3.0, pytest>=7.0

运行: pytest golden_set_tests.py -v
"""
import json
import pytest
from pathlib import Path
from jinja2 import Template

# Golden Set 路径基于脚本所在目录
GOLDEN_SET_PATH = Path(__file__).parent / "tests" / "golden_set.json"


@pytest.fixture
def golden_set():
    with open(GOLDEN_SET_PATH) as f:
        data = json.load(f)
    return data["test_cases"]


def render_prompt(template: str, variables: dict) -> str:
    """渲染提示词模板"""
    return Template(template).render(**variables)


def evaluate(test_cases: list, prompt_template: str) -> dict:
    """对 Golden Set 运行回归测试，返回聚合指标"""
    results = {"pass": 0, "fail": 0, "errors": []}
    for tc in test_cases:
        prompt = render_prompt(prompt_template, tc["variables"])
        # 演示模式: 模拟 LLM 返回
        output = {"answer": tc["expected"]["answer"]}
        if output.get("answer") == tc["expected"]["answer"]:
            results["pass"] += 1
        else:
            results["fail"] += 1
            results["errors"].append({
                "id": tc["id"],
                "expected": tc["expected"]["answer"],
                "actual": output.get("answer"),
            })
    results["accuracy"] = results["pass"] / len(test_cases)
    return results


def test_golden_set_pass_rate(
    golden_set,
    prompt_template: str = "你是一位Python专家。{{ query }}",
):
    """验收标准: Golden Set 通过率 >= 80%"""
    results = evaluate(golden_set, prompt_template)
    assert results["accuracy"] >= 0.8, (
        f"准确率 {results['accuracy']:.1%} 低于阈值 80%"
    )


def test_no_regression_after_change(golden_set):
    """提示词修改后不能导致已有通过案例失败（回归检测）"""
    new_template = "你是一位资深Python专家。{{ query }}"
    results = evaluate(golden_set, new_template)
    baseline_accuracy = 0.85
    assert results["accuracy"] >= baseline_accuracy - 0.05, (
        f"修改后准确率从 {baseline_accuracy:.0%} "
        f"降至 {results['accuracy']:.0%}，超出回归容忍度"
    )