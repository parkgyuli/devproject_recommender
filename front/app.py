"""
개발자 사이드 프로젝트 아이디어 추천 앱 (Streamlit 프론트엔드)
- 사용자 입력을 받아 FastAPI(/recommend)에 요청을 보내고,
- 돌아온 추천 결과를 화면에 표시한다.
- 추천 계산은 절대 Streamlit 안에서 하지 않고, 반드시 FastAPI에 맡긴다.
"""
import os
import requests
import streamlit as st

# 백엔드 주소: docker-compose 에서는 서비스 이름(backend)으로 접근
BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")

st.set_page_config(page_title="사이드 프로젝트 추천", page_icon="🧩", layout="centered")

st.title("🧩 개발자 사이드 프로젝트 추천")
st.caption("관심 분야와 실력, 가능한 시간을 알려주면 딱 맞는 사이드 프로젝트를 추천해드려요.")

# ---------- 사용자 입력 ----------
st.subheader("1. 정보를 입력하세요")

col1, col2 = st.columns(2)
with col1:
    field = st.selectbox("관심 분야", ["웹", "AI·데이터", "모바일", "게임"])
    level = st.selectbox("실력 수준", ["입문", "중급", "고급"])
with col2:
    goal = st.selectbox("목표", ["포트폴리오", "학습", "창업", "취미"])
    hours = st.slider("주당 투자 가능 시간", min_value=1, max_value=20, value=8)

# ---------- 추천 요청 ----------
st.subheader("2. 추천받기")

if st.button("🚀 추천 받기", type="primary", use_container_width=True):
    payload = {"field": field, "level": level, "hours": hours, "goal": goal}
    try:
        res = requests.post(f"{BACKEND_URL}/recommend", json=payload, timeout=10)
        res.raise_for_status()
        data = res.json()

        st.success(data["summary"])
        st.metric("사이드 프로젝트 적합도", f"{data['fit_score']} / 100")

        st.subheader("3. 추천 프로젝트")
        for i, idea in enumerate(data["ideas"], start=1):
            with st.container(border=True):
                st.markdown(f"### {i}. {idea['title']}")
                st.write(idea["description"])
                c1, c2 = st.columns(2)
                c1.write(f"**난이도** : {idea['difficulty']}")
                c2.write(f"**예상 기간** : 약 {idea['weeks']}주")
                st.write("**추천 스택** : " + ", ".join(idea["stack"]))

        st.info("💡 " + data["tip"])

    except requests.exceptions.ConnectionError:
        st.error("백엔드(FastAPI)에 연결할 수 없습니다. 서버가 켜져 있는지 확인하세요.")
    except Exception as e:
        st.error(f"오류가 발생했습니다: {e}")

st.divider()
st.caption(f"백엔드 주소: {BACKEND_URL}")
