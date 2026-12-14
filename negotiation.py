
def run_negotiation(call_ai, countries, agenda, load_data):
    """
    4개국이 4라운드에 걸쳐 협상하는 기능
    """

    history = []
    results = []

    round_names = {
        1: "개회 발언",
        2: "상호 반박",
        3: "본격적인 협상과 타협안 제시",
        4: "최종 입장 발표"
    }

    for round_num in range(1, 5):

        round_results = []

        for country in countries:

            # 해당 국가의 저장 자료 불러오기
            materials = load_data(country)

            materials_text = "\n\n".join(
                f"[자료 제목: {item.get('title', '제목 없음')}]\n"
                f"{item.get('content', '')}"
                for item in materials
            )

            # 이전 협상 기록 구성
            previous_history = "\n\n".join(
                f"[{item['round']}라운드 - {item['country']}]\n"
                f"{item['content']}"
                for item in history
            )

            # 라운드별 역할 설정
            if round_num == 1:
                task = """
                협상의 개회 발언을 작성하세요.
                기본 입장, 국가 이익, 협상 요구 사항,
                협력 조건을 포함하세요.
                """

            elif round_num == 2:
                task = """
                다른 국가들의 개회 발언을 검토하세요.
                자국의 입장과 충돌하는 주장을 구체적으로 반박하고,
                반박의 근거와 이유를 제시하세요.
                """

            elif round_num == 3:
                task = """
                이전 라운드의 발언과 반박을 검토하세요.
                다른 국가의 요구를 고려하여 협상 가능한 조건과
                타협안을 제시하세요.
                자국의 핵심 이익은 유지하되 조정 가능한 부분을 구분하세요.
                """

            else:
                task = """
                지금까지의 협상 전체를 검토하고 최종 입장을 발표하세요.
                수용한 조건, 끝까지 유지하는 요구,
                최종적으로 동의할 수 있는 사항을 구분하세요.
                """

            prompt = f"""
당신은 다자외교 협상에 참여하는 {country}의 독립적인 외교 대표입니다.

외교 의제: {agenda}

[자국의 참고 자료]
{materials_text if materials_text else "등록된 자료가 없습니다."}

[이전 협상 기록]
{previous_history if previous_history else "이전 협상 기록이 없습니다."}

현재 라운드: {round_num}
협상 단계: {round_names[round_num]}

[수행 과제]
{task}

다음 원칙을 지키세요.

1. 자국의 국가 이익과 기본 입장을 일관되게 유지하세요.
2. 다른 국가의 발언을 실제로 검토하고 대응하세요.
3. 이전에 제시한 주장과 모순되는 발언을 피하세요.
4. 타협할 때는 양보하는 조건과 유지하는 조건을 구분하세요.
5. 공식 자료에 없는 사실을 임의로 만들어내지 마세요.
6. 자료에 근거한 사실과 분석적 추론을 구분하세요.

한국어로 작성하세요.
"""

            answer = call_ai(prompt)

            record = {
                "round": round_num,
                "stage": round_names[round_num],
                "country": country,
                "content": answer
            }

            round_results.append(record)
            history.append(record)

        results.append({
            "round": round_num,
            "stage": round_names[round_num],
            "speeches": round_results
        })

    return results, history
