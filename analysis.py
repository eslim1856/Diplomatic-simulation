
def analyze_negotiation(call_ai, agenda, countries, history, resolution, voting_result):
    """
    협상 과정과 최종 결과를 종합적으로 분석한다.
    """

    history_text = "\n\n".join(
        f"[{item['round']}라운드 / {item['country']}]\n"
        f"{item['content']}"
        for item in history
    )

    voting_text = "\n\n".join(
        f"{item['country']}: {item['vote']}\n"
        f"투표 이유: {item['reason']}"
        for item in voting_result["votes"]
    )

    prompt = f"""
당신은 국제정치 및 외교협상 분석 전문가입니다.

외교 의제: {agenda}
참여 국가: {", ".join(countries)}

[전체 협상 기록]
{history_text}

[최종 결의안]
{resolution}

[국가별 투표 결과]
{voting_text}

[최종 집계]
찬성: {voting_result["yes"]}
반대: {voting_result["no"]}
기권: {voting_result["abstain"]}
판정 불가: {voting_result["invalid"]}
결과: {voting_result["result"]}

다음 항목을 분석하세요.

1. 국가별 초기 입장과 최종 입장의 차이
2. 국가별 양보 또는 입장 변화
3. 국가 간 주요 이해관계 충돌
4. 협상을 통해 합의한 사항
5. 끝내 해결하지 못한 쟁점
6. 결의안의 실현 가능성과 한계
7. 투표 결과가 보여주는 국가 간 협력 구조

분석 원칙:
- 실제 협상 기록에 나타난 내용만 근거로 삼으세요.
- 입장 변화가 확인되지 않으면 변화가 없다고 판단하세요.
- 단순히 발언이 길어진 것을 양보로 해석하지 마세요.
- 국가별 이해관계와 협상 전략을 구분하세요.
- 근거가 부족한 내용은 추측이라고 명시하세요.

한국어로 체계적으로 작성하세요.
"""

    return call_ai(prompt)
