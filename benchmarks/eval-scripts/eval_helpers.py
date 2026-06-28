"""
评测脚本集 — 附录 C 对应，含 ECL 测试函数和评分稳定性测量

依赖: openai>=1.0, pytest>=7.0
"""
import json
import pytest


# ─── 有效上下文长度 (ECL) 测试 — Ch2 定义 2.3 ───────────────────────────

def measure_effective_context_length(
    model: str,
    threshold: float = 0.8,
    test_lengths: list[int] | None = None,
) -> dict[int, float]:
    """
    测量模型的有效上下文长度 (ECL)。
    将关键指令放在不同位置测量遵守率。
    返回: {context_length: accuracy_rate}
    """
    if test_lengths is None:
        test_lengths = [4096, 16384, 32768]
    # 演示模式: 返回模拟数据
    results = {}
    for length in test_lengths:
        accuracy = max(0.95 - (length / 100000), 0.3)
        results[length] = round(accuracy, 3)
    return results


# ─── 评分稳定性测量 — Ch18 定义 18.2 ──────────────────────────────────

def run_evaluation(
    prompt: str,
    golden_set: list[dict],
    n_runs: int = 5,
) -> dict:
    """运行 N 次评测，输出平均分和标准差"""
    import statistics
    scores = []
    for _ in range(n_runs):
        correct = sum(
            1 for tc in golden_set
            if tc["expected"]["answer"] == "mock"
        )
        scores.append(correct / max(len(golden_set), 1))
    return {
        "mean": round(statistics.mean(scores), 3),
        "std": round(statistics.stdev(scores), 3),
    }


# ─── Pytest 测试 ───────────────────────────────────────────────────────

def test_ecl_basic():
    """ECL 测试在 4K 上下文中应返回高准确率"""
    results = measure_effective_context_length("gpt-4o-mini")
    assert results[4096] >= 0.8


def test_ecl_degradation():
    """ECL 测试中准确率应随上下文长度增加而下降"""
    results = measure_effective_context_length("gpt-4o-mini")
    assert results[4096] >= results[32768]


def test_stability_measurement():
    """评分稳定性 std 应小于 0.05"""
    gs = [{"id": "1", "expected": {"answer": "mock"}}]
    result = run_evaluation("test prompt", gs, n_runs=3)
    assert result["std"] < 0.05


if __name__ == "__main__":
    ecl = measure_effective_context_length("gpt-4o-mini")
    print("ECL 测量结果:")
    for length, acc in ecl.items():
        print(f"  {length} Token: 准确率 {acc:.1%}")