"""
JSON 修复型重试循环 — Listing 3.2

依赖: openai>=1.0

使用前请设置环境变量:
  export OPENAI_API_KEY=sk-xxx          # API 密钥
  export OPENAI_BASE_URL=https://...    # API 地址（国内用户可设为 DeepSeek / 月之暗面 等兼容接口）
  export LLM_MODEL_NAME=gpt-4o-mini     # 模型名（可选，默认 gpt-4o-mini）

运行: python json_repair.py

原理: 当 LLM 输出非法 JSON 时，自动将错误信息回传并要求重新生成。
      演示 DeepSeek 等模型对 response_format=json_object 的支持差异。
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


def json_completion_with_retry(prompt, model, max_retries=3):
    """调用 LLM 输出 JSON，解析失败时自动修复重试

    注意: DeepSeek 等模型要求 prompt 中出现 "json" 关键字才能使用 json_object 格式。
    """
    import openai
    client = _get_client()
    messages = [{"role": "user", "content": prompt}]
    for attempt in range(max_retries):
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            response_format={"type": "json_object"},
        )
        content = response.choices[0].message.content
        try:
            return json.loads(content)
        except json.JSONDecodeError as e:
            messages.append({
                "role": "user",
                "content": f"格式错误: {e}\n输出: {content}\n请修正后重新输出合法 JSON。",
            })
    raise RuntimeError(f"经过 {max_retries} 次重试仍无法输出合法 JSON")


if __name__ == "__main__":
    client = _get_client()
    model = _get_model()
    # 注意: DeepSeek API 要求 prompt 包含 "json" 字样才能启用 json_object 格式
    result = json_completion_with_retry(
        '请输出 JSON，内容为: {"status": "ok", "message": "hello"}',
        model,
    )
    print(f"结果: {result}")