"""简易自测：用固定题库跑一遍，人工核对答案和出处。

正式评估可用 RAGAS 四项指标（召回/精度/忠实度/相关性），
调优方法见 README 的「RAGAS 四项调优清单」。
先把 QUESTIONS 换成你的真实客户问题和期望关键词。
"""
from app.rag import answer

QUESTIONS = [
    ("你们几点关门？", "21:00"),
    ("买的东西能退吗？", "7 天"),
    ("下单后多久发货？", "48 小时"),
    ("积分怎么抵扣？", "100 分抵 1 元"),
    ("你们卖手机吗？", "转人工"),   # 资料里没有，应老实说转人工
]


def main() -> None:
    passed = 0
    for question, keyword in QUESTIONS:
        result = answer(question)
        ok = keyword in result["answer"]
        passed += ok
        print(f"{'✅' if ok else '❌'} {question}")
        print(f"   回答：{result['answer'][:120]}")
        print(f"   出处：{result['sources']}")
    print(f"\n通过 {passed}/{len(QUESTIONS)}。"
          "达标参考：真实题库 20 题答对 17 题以上、编造 0 次。")


if __name__ == "__main__":
    main()
