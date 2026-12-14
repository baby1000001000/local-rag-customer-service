"""
简易自测：用固定题库跑一遍，检查回答是否包含期望关键词。

运行：python -m scripts.eval
用途：每次调参数（切块、top-k、温度、换模型）后跑一遍，
用同一套题对比分数，才知道改动是变好还是变坏。不要只靠感觉。

正式评估可用 RAGAS 四项指标（召回/精度/忠实度/相关性），
调优方法见 README 的「RAGAS 四项调优清单」。

调整方法：把 QUESTIONS 换成你的真实客户问题，
每题配一个回答里必须出现的关键词（数字、时限等最能验真伪）。
题库建议 20 题起，包含 2~3 道资料里没有的问题，验它会不会老实转人工。
"""
from app.rag import answer

# (客户问题, 回答必须包含的关键词)
QUESTIONS = [
    ("你们几点关门？", "21:00"),
    ("买的东西能退吗？", "7 天"),
    ("下单后多久发货？", "48 小时"),
    ("积分怎么抵扣？", "100 分抵 1 元"),
    ("你们卖手机吗？", "转人工"),   # 资料里没有，应老实说转人工，不许编
]


def main() -> None:
    passed = 0
    for question, keyword in QUESTIONS:
        result = answer(question)
        ok = keyword in result["answer"]   # 关键词命中算过，简单但有效
        passed += ok
        print(f"{'✅' if ok else '❌'} {question}")
        print(f"   回答：{result['answer'][:120]}")
        print(f"   出处：{result['sources']}")
    # 达标线：20 题答对 17 题以上、编造 0 次，可先内部试用
    print(f"\n通过 {passed}/{len(QUESTIONS)}。"
          "达标参考：真实题库 20 题答对 17 题以上、编造 0 次。")


if __name__ == "__main__":
    main()
