
def conduct_voting(call_ai, countries, agenda, resolution, history):
    """
    국가별 AI 대표의 독립적인 투표와 결과 집계
    """

    votes = []

    history_text = "\n\n".join(
        f"[{item['country']}]\n{item['content']}"
        for item in history
    )

    for country in countries:

        prompt = f"""
당신은 {country}의 외교 대표입니다.

외교 의제: {agenda}

[협상 과정]
{history_text}

[최종 결의안]
{resolution}

지금까지의 협상 과정과 자국의 국가 이익을 고려하여
결의안에 대한 최종 투표를 결정하세요.

반드시 다음 세 가지 중 하나를 선택하세요.

- 찬성
- 반대
- 기권

다음 형식으로 답변하세요.

투표: 찬성 / 반대 / 기권
투표 이유: 자국의 이해관계와 결의안의 내용을 근거로 설명

주의:
- 다른 국가의 투표 결과에 영향을 받지 말고 독립적으로 판단하세요.
- 협상 중 유지한 자국의 입장과 일관성을 유지하세요.
- 실제 결의안에 포함된 내용만 근거로 판단하세요.
- 투표 결과를 임의로 조정하지 마세요.
- 한국어로 작성하세요.
"""

        answer = call_ai(prompt)

        if "투표: 찬성" in answer:
            vote = "찬성"
        elif "투표: 반대" in answer:
            vote = "반대"
        elif "투표: 기권" in answer:
            vote = "기권"
        else:
            vote = "판정 불가"

        votes.append({
            "country": country,
            "vote": vote,
            "reason": answer
        })

    yes = sum(1 for v in votes if v["vote"] == "찬성")
    no = sum(1 for v in votes if v["vote"] == "반대")
    abstain = sum(1 for v in votes if v["vote"] == "기권")
    invalid = sum(1 for v in votes if v["vote"] == "판정 불가")

    return {
        "votes": votes,
        "yes": yes,
        "no": no,
        "abstain": abstain,
        "invalid": invalid,
        "result": (
            "가결" if yes > no + abstain
            else "부결"
        )
    }
