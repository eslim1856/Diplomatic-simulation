
import os
import requests
import streamlit as st

from data_manager import show_data_manager, load_data
from negotiation import run_negotiation
from chair import create_resolution
from voting import conduct_voting
from analysis import analyze_negotiation


st.set_page_config(
    page_title="AI Diplomatic Simulation",
    page_icon="🌐",
    layout="wide"
)

API_URL = "https://schoolorder.kr/v1/chat/completions"
MODEL = "google/gemma-3-27b-it"


# AI API 연결
def call_ai(prompt):
    api_key = os.environ.get("GEMINI_API_KEY", "")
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
        timeout=120
    )

    response.raise_for_status()
    data = response.json()

    return data["choices"][0]["message"]["content"]


# 화면 구성
st.title("🌐 AI Diplomatic Simulation")
st.subheader("다자외교 협상 시뮬레이션")

st.write(
    "국가별 AI 대표가 자국의 이해관계를 바탕으로 "
    "다자외교 협상을 진행하고 결의안과 투표 결과를 도출합니다."
)

st.divider()


# 국가별 자료 관리
with st.expander("국가별 외교 자료 관리", expanded=False):
    show_data_manager()


# 시뮬레이션 설정
st.header("시뮬레이션 설정")

countries = st.multiselect(
    "참여 국가 선택",
    ["대한민국", "미국", "중국", "러시아"],
    default=["대한민국", "미국", "중국", "러시아"],
    max_selections=4
)

agenda = st.text_input(
    "외교 의제",
    placeholder="예: 북한 인권 문제와 국제사회의 대응"
)


# 시뮬레이션 실행
if st.button("시뮬레이션 시작", type="primary"):

    if len(countries) < 2:
        st.error("최소 2개 국가를 선택해 주세요.")

    elif not agenda.strip():
        st.error("외교 의제를 입력해 주세요.")

    else:
        try:
            st.header("1. 다자외교 협상")

            with st.spinner("4라운드 협상을 진행하고 있습니다..."):
                results, history = run_negotiation(
                    call_ai,
                    countries,
                    agenda,
                    load_data
                )

            for round_data in results:
                st.subheader(
                    f"{round_data['round']}라운드: "
                    f"{round_data['stage']}"
                )

                for speech in round_data["speeches"]:
                    with st.expander(speech["country"]):
                        st.write(speech["content"])

            st.divider()

            # 의장 AI 결의안 작성
            st.header("2. 의장 AI 결의안")

            with st.spinner("의장 AI가 협상 결과를 분석하고 있습니다..."):
                resolution = create_resolution(
                    call_ai,
                    agenda,
                    history
                )

            st.write(resolution)

            st.divider()

            # 국가별 투표
            st.header("3. 국가별 투표")

            with st.spinner("각국 대표가 독립적으로 투표하고 있습니다..."):
                voting_result = conduct_voting(
                    call_ai,
                    countries,
                    agenda,
                    resolution,
                    history
                )

            for vote in voting_result["votes"]:
                with st.expander(
                    f"{vote['country']} - {vote['vote']}"
                ):
                    st.write(vote["reason"])

            st.subheader("최종 투표 집계")

            col1, col2, col3 = st.columns(3)

            col1.metric("찬성", voting_result["yes"])
            col2.metric("반대", voting_result["no"])
            col3.metric("기권", voting_result["abstain"])

            st.write(
                f"판정 불가: {voting_result['invalid']}개국"
            )

            if voting_result["result"] == "가결":
                st.success("결의안 가결")
            else:
                st.error("결의안 부결")

            st.divider()

            # 협상 결과 분석
            st.header("4. 최종 협상 분석")

            with st.spinner("국가별 입장 변화와 협상 결과를 분석하고 있습니다..."):
                analysis = analyze_negotiation(
                    call_ai,
                    agenda,
                    countries,
                    history,
                    resolution,
                    voting_result
                )

            st.write(analysis)

            st.success("시뮬레이션이 완료되었습니다.")

        except Exception as e:
            st.error(
                f"시뮬레이션 실행 중 오류가 발생했습니다: "
                f"{type(e).__name__}: {e}"
            )
