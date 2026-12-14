import json
import uuid
from pathlib import Path
import streamlit as st
from pypdf import PdfReader
from docx import Document

DATA_DIR = Path("data/materials")
UPLOAD_DIR = Path("data/uploads")
DATA_DIR.mkdir(parents=True, exist_ok=True)
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

COUNTRIES = ["대한민국", "미국", "중국", "러시아"]

def get_path(country):
    return DATA_DIR / f"{country}.json"

def load_data(country):
    path = get_path(country)
    if not path.exists():
        return []
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return []

def save_data(country, records):
    get_path(country).write_text(
        json.dumps(records, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

def extract_text(file):
    name = file.name.lower()
    if name.endswith(".txt"):
        return file.getvalue().decode("utf-8", errors="replace")
    if name.endswith(".pdf"):
        reader = PdfReader(file)
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    if name.endswith(".docx"):
        doc = Document(file)
        return "\n".join(p.text for p in doc.paragraphs)
    raise ValueError("지원하지 않는 파일 형식입니다.")

def show_data_manager():
    st.header("국가별 자료 관리")
    country = st.selectbox("자료를 관리할 국가", COUNTRIES)
    records = load_data(country)

    st.subheader("새 자료 추가")

    uploaded = st.file_uploader(
        "파일 업로드 (PDF, DOCX, TXT)",
        type=["pdf", "docx", "txt"],
        accept_multiple_files=True
    )

    if st.button("업로드한 파일 저장"):
        if not uploaded:
            st.warning("먼저 파일을 선택해 주세요.")
        else:
            for file in uploaded:
                try:
                    content = extract_text(file)
                    file_id = str(uuid.uuid4())
                    saved_name = file_id + Path(file.name).suffix.lower()
                    (UPLOAD_DIR / saved_name).write_bytes(file.getvalue())

                    records.append({
                        "id": file_id,
                        "title": file.name,
                        "type": "file",
                        "content": content,
                        "file_path": str(UPLOAD_DIR / saved_name)
                    })
                except Exception as e:
                    st.error(f"{file.name} 처리 실패: {e}")

            save_data(country, records)
            st.success("파일 자료를 저장했습니다.")



            
            st.rerun()

    with st.form("add_text_form"):
        title = st.text_input("자료 제목")
        content = st.text_area("자료 내용", height=180)
        submitted = st.form_submit_button("텍스트 자료 저장")

        if submitted:
            if not title.strip() or not content.strip():
                st.warning("제목과 내용을 입력해 주세요.")
            else:
                records.append({
                    "id": str(uuid.uuid4()),
                    "title": title.strip(),
                    "type": "text",
                    "content": content.strip(),
                    "file_path": ""
                })
                save_data(country, records)
                st.success("텍스트 자료를 저장했습니다.")
                st.rerun()

    st.divider()
    st.subheader(f"{country} 저장 자료 ({len(records)}개)")

    if not records:
        st.info("아직 저장된 자료가 없습니다.")
        return

    options = {
        f"{r['title']} ({'파일' if r['type'] == 'file' else '텍스트'})": r["id"]
        for r in records
    }
    selected = st.selectbox("수정하거나 삭제할 자료 선택", list(options.keys()))
    selected_id = options[selected]
    record = next(r for r in records if r["id"] == selected_id)

    with st.form("edit_material_form"):
        new_title = st.text_input("자료 제목 수정", value=record["title"])
        new_content = st.text_area(
            "자료 내용 수정",
            value=record["content"],
            height=250
        )
        update = st.form_submit_button("수정 내용 저장")

        if update:
            record["title"] = new_title.strip()
            record["content"] = new_content
            save_data(country, records)
            st.success("자료를 수정했습니다.")
            st.rerun()

    if st.button("선택한 자료 삭제", type="secondary"):
        records = [r for r in records if r["id"] != selected_id]
        save_data(country, records)
        st.success("자료를 삭제했습니다.")
        st.rerun()
