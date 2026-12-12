from data_manager import show_data_manager, load_data

import os
import requests
import streamlit as st

st.set_page_config(
    page_title="AI Diplomatic Simulation",
    page_icon="🌐",
    layout="wide"
)

API_URL = "https://schoolorder.kr/v1/chat/completions"
MODEL = "google/gemma-3-27b-it"


def call_ai(prompt):
    api_key = os.environ.get("GEMINI_API_KEY", "")

    # API 키의 줄바꿈 및 불필요한 공백 제거
    api_key = api_key.replace("\n", "").replace("\r", "").strip()

    if not api_key:
        raise ValueError("API 키를 찾을 수 없습니다.")

    response = requests.post(
        API_URL,
        headers={
            "Authorization": "Bearer " + api_key,
            "Content-Type": "application/json"
        },
        json={
            "model": MODEL,
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "max_tokens": 8000
        },
        timeout=60
    )

    response.raise_for_status()

    data = response.json()
    return data["choices"][0]["message"]["content"]



show_data_manager()
st.title("🌐 AI Diplomatic Simulation")
st.subheader("다자외교 협상 시뮬레이션")

st.write(
    "국가별 AI 대표가 자국의 이해관계를 바탕으로 "
    "외교 협상을 진행하는 시뮬레이션입니다."
)

st.divider()

st.header("시뮬레이션 설정")

countries = st.multiselect(
    "참여 국가 선택",
    ["대한민국", "미국", "중국", "러시아"],
    default=["대한민국", "미국", "중국", "러시아"],
    max_selections=4
)

agenda = st.text_input(
    "외교 의제",
    placeholder="예: 동북아시아 안보 협력"
)

if st.button("시뮬레이션 시작", type="primary"):

    if len(countries) < 2:
        st.error("최소 2개 국가를 선택해 주세요.")

    elif not agenda.strip():
        st.error("외교 의제를 입력해 주세요.")

    else:
        st.header("국가별 AI 대표 입장")

        for country in countries:
            st.subheader(country)
            materials = load_data(country)
            materials_text = "\n\n".join(
                f"[자료 제목: {item.get('title', '제목 없음')}]\n{item.get('content', '')}"
                for item in materials
            )
            prompt = f"""
당신은 {country}의 외교 대표입니다.

외교 의제: {agenda}
[해당 국가의 저장 자료]
{materials_text if materials_text else "등록된 자료가 없습니다."}

위 자료를 우선적으로 참고하여 국가의 입장을 분석하세요.
자료에 없는 사실은 임의로 만들어내지 마세요.
자국의 국가 이익과 외교적 관점을 고려하여
다자 협상 개회 발언을 작성하세요.

다음 내용을 포함하세요.
1. 의제에 대한 기본 입장
2. 자국이 중요하게 여기는 국가 이익
3. 협상에서 요구하는 사항
4. 다른 국가와 협력할 수 있는 조건

확인되지 않은 사실을 단정하지 말고,
국가의 공식 입장과 분석적 추론을 구분하세요.
한국어로 작성하세요.
"""

            try:
                with st.spinner(f"{country} 대표가 발언을 준비하고 있습니다..."):
                    answer = call_ai(prompt)

                st.write(answer)

            except Exception as e:
                st.error(f"{country} 대표 응답 실패: {type(e).__name__}: {e}")
