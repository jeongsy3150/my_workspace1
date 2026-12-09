import requests
import streamlit as st

st.set_page_config(page_title="연락처 관리", page_icon="📇")
st.title("📇 연락처 관리")

api_url = st.sidebar.text_input(
    "API 주소", "http://127.0.0.1:8002"
).rstrip("/")


def api(method: str, path: str, **kwargs):
    try:
        response = requests.request(
            method, f"{api_url}{path}", timeout=5, **kwargs
        )
        response.raise_for_status()
        return response.json() if response.content else True
    except requests.RequestException as exc:
        st.error(f"API 요청 실패: {exc}")
        return None


list_tab, add_tab, edit_tab, delete_tab = st.tabs(
    ["목록", "등록", "수정", "삭제"]
)

with list_tab:
    st.subheader("검색 · 전체 조회")
    keyword = st.text_input(
        "검색어",
        placeholder="이름·이메일·전화번호 검색",
    )

    contacts = api("GET", "/contacts")

    if contacts is not None:
        filtered = [
            contact
            for contact in contacts
            if keyword.casefold()
            in (
                f"{contact['name']} "
                f"{contact['email']} "
                f"{contact['phone']}"
            ).casefold()
        ]

        st.caption(f"전체 {len(contacts)}건 · 표시 {len(filtered)}건")

        if filtered:
            st.dataframe(
                filtered,
                hide_index=True,
                column_order=("id", "name", "email", "phone"),
                column_config={
                    "id": "ID",
                    "name": "이름",
                    "email": "이메일",
                    "phone": "전화번호",
                },
            )
        else:
            st.info("표시할 연락처가 없습니다.")

    if st.button("새로고침"):
        st.rerun()

with add_tab:
    with st.form("add_contact"):
        name = st.text_input("이름")
        phone = st.text_input("전화번호")
        email = st.text_input("이메일")
        submitted = st.form_submit_button("등록")

    if submitted:
        if not all((name.strip(), phone.strip(), email.strip())):
            st.warning("이름, 전화번호, 이메일을 모두 입력하세요.")
        else:
            result = api(
                "POST",
                "/contacts",
                json={
                    "name": name.strip(),
                    "phone": phone.strip(),
                    "email": email.strip(),
                },
            )
            if result is not None:
                st.success(f"등록 완료: ID {result['id']}")

with edit_tab:
    with st.form("edit_contact"):
        edit_id = st.number_input("수정할 ID", min_value=1, step=1)
        edit_name = st.text_input("새 이름")
        edit_phone = st.text_input("새 전화번호")
        edit_email = st.text_input("새 이메일")
        submitted = st.form_submit_button("수정")

    if submitted:
        if not all((edit_name.strip(), edit_phone.strip(), edit_email.strip())):
            st.warning("새 정보를 모두 입력하세요.")
        else:
            result = api(
                "PUT",
                f"/contacts/{int(edit_id)}",
                json={
                    "name": edit_name.strip(),
                    "phone": edit_phone.strip(),
                    "email": edit_email.strip(),
                },
            )
            if result is not None:
                st.success("수정 완료")

with delete_tab:
    with st.form("delete_contact"):
        delete_id = st.number_input("삭제할 ID", min_value=1, step=1)
        submitted = st.form_submit_button("삭제")

    if submitted:
        if api("DELETE", f"/contacts/{int(delete_id)}") is not None:
            st.success("삭제 완료")