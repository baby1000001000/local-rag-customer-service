"""切块逻辑自测：python -m tests.test_chunk"""
from app.rag import chunk


def main() -> None:
    text = "退换货政策。" * 200
    pieces = chunk(text, size=500, overlap=80)
    assert pieces, "切块结果不能为空"
    assert all(len(p) <= 500 for p in pieces), "每块不能超过设定字数"
    assert chunk("") == [], "空文本应返回空列表"
    print(f"✅ 切块自测通过，共 {len(pieces)} 块")


if __name__ == "__main__":
    main()
