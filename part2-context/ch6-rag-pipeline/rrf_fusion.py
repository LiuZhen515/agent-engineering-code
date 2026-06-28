"""
RRF (Reciprocal Rank Fusion) 融合函数 — Listing 6.1

不依赖外部 API，纯标准库即可运行。
"""


def reciprocal_rank_fusion(
    ranked_lists: list[list[str]],
    k: int = 60,
) -> list[tuple[str, float]]:
    """
    对多个检索结果列表执行 RRF 融合。
    ranked_lists: 每个元素是一个文档 ID 排名列表（从高到低）。
    返回按融合得分降序排列的 (doc_id, score) 列表。
    """
    scores: dict[str, float] = {}
    for rank_list in ranked_lists:
        for rank, doc_id in enumerate(rank_list, start=1):
            scores[doc_id] = scores.get(doc_id, 0.0) + 1.0 / (k + rank)
    return sorted(scores.items(), key=lambda x: x[1], reverse=True)


if __name__ == "__main__":
    vec_ranked = ["doc1", "doc3", "doc2"]
    bm25_ranked = ["doc2", "doc1", "doc4"]
    fused = reciprocal_rank_fusion([vec_ranked, bm25_ranked])
    for doc_id, score in fused[:3]:
        print(f"{doc_id}: {score:.4f}")
    # Expected: doc1 appears in top of both lists -> highest score