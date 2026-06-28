"""
原子工具四件套实现示例 — Listing 10.1

纯标准库实现（仅 search_text 使用 subprocess 调 grep）。
"""
import os
import glob
import subprocess


def read_file(path: str, max_bytes: int = 4096) -> str:
    """读文件。max_bytes 防止大文件撑爆上下文。"""
    with open(path, "rb") as f:
        return f.read(max_bytes).decode("utf-8", errors="replace")


def write_file(path: str, content: str) -> str:
    """写文件。不检查目录存在性——让 Agent 先 list。"""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(content)
    return f"已写入 {len(content)} 字节到 {path}"


def list_dir(path: str = ".") -> list[str]:
    """列出目录内容。返回相对路径列表。"""
    return sorted(glob.glob(os.path.join(path, "*")))


def search_text(pattern: str, root: str = ".", ext: str = ".py") -> list[str]:
    """搜索匹配的文件。返回匹配行（简化实现，Linux-only）。"""
    result = subprocess.run(
        ["grep", "-rn", pattern, root, f"--include=*{ext}"],
        capture_output=True, text=True, timeout=5,
    )
    return result.stdout.splitlines()[:50]


if __name__ == "__main__":
    # 在当前目录下创建一个临时文件并读写测试
    test_path = "/tmp/harness_test.txt"
    write_file(test_path, "hello world")
    print(read_file(test_path))
    print(list_dir("/tmp")[:3])
    os.remove(test_path)