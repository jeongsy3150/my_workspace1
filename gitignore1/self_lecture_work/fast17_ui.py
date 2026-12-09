import requests
import streamlit as st

st.set_page_config(page_title="Todo", page_icon="✅")

API_URL = st.sidebar.text_input("API URL", "http://127.0.0.1:8001").rstrip("/")
TIMEOUT = 5


def call(method: str, path: str, **kwargs):
    """API 호출. 실패 시 화면에 오류를 표시하고 None 반환."""
    try:
        res = requests.request(method, f"{API_URL}{path}", timeout=TIMEOUT, **kwargs)
        res.raise_for_status()
        return res.json()
    except requests.HTTPError as e:
        detail = e.response.text if e.response is not None else str(e)
        st.error(f"요청 실패: {detail}")
    except requests.RequestException as e:
        st.error(f"서버 연결 실패: {e}")
    return None


st.title("✅ Todo")

order = st.sidebar.selectbox("정렬", ["ASC", "DESC"])
data = call("GET", "/todos", params={"order": order})
todos = data["todos"] if data else []

# 추가
with st.form("add_form", clear_on_submit=True):
    contents = st.text_input("할 일", placeholder="할 일을 입력하세요")
    if st.form_submit_button("추가") and contents.strip():
        if call("POST", "/todo", json={"contents": contents.strip()}):
            st.rerun()

# 목록
if data is not None and not todos:
    st.info("등록된 할 일이 없습니다.")

for t in todos:
    c1, c2, c3 = st.columns([0.08, 0.72, 0.2])
    done = c1.checkbox("완료", value=t["is_done"], key=f"done_{t['id']}", label_visibility="collapsed")
    c2.markdown(f"~~{t['contents']}~~" if t["is_done"] else t["contents"])
    if c3.button("삭제", key=f"del_{t['id']}"):
        if call("DELETE", f"/todo/{t['id']}") is not None:
            st.rerun()
    if done != t["is_done"]:
        if call("PATCH", f"/todo/{t['id']}", json={"is_done": done}) is not None:
            st.rerun()
