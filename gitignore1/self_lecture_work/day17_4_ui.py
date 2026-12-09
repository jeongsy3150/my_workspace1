from urllib.parse import quote

import requests
import streamlit as st


st.set_page_config(page_title="Day 17 챗봇", page_icon="💬")
st.title("💬 Day 17 챗봇")

api_url = st.sidebar.text_input(
    "FastAPI 주소", "http://127.0.0.1:8005"
).rstrip("/")
thread_id = st.sidebar.text_input("대화 ID", "default").strip()


def call_api(method: str, path: str, *, timeout: int = 5, **kwargs):
    try:
        response = requests.request(
            method,
            f"{api_url}{path}",
            timeout=timeout,
            **kwargs,
        )
        response.raise_for_status()
        return response.json()
    except requests.RequestException as exc:
        st.error(f"서버 요청 실패: {exc}")
        return None


if not thread_id:
    st.warning("대화 ID를 입력하세요.")
    st.stop()

history_path = f"/history/{quote(thread_id, safe='')}"

if st.sidebar.button("대화 초기화"):
    if call_api("DELETE", history_path) is not None:
        st.rerun()

history = call_api("GET", history_path)

if history is not None:
    for message in history:
        with st.chat_message(message["role"]):
            st.write(message["content"])

prompt = st.chat_input(
    "메시지를 입력하세요",
    disabled=history is None,
)

if prompt:
    with st.chat_message("user"):
        st.write(prompt)

    with st.chat_message("assistant"):
        with st.spinner("답변 작성 중..."):
            answer = call_api(
                "POST",
                "/chat",
                timeout=60,
                json={
                    "thread_id": thread_id,
                    "messages": prompt,
                },
            )

        if answer is not None:
            st.write(answer["result"])
            st.rerun()