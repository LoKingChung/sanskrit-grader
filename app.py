import streamlit as st
import pandas as pd
from docx import Document
import fitz # PyMuPDF

st.set_page_config(page_title="IAST 梵文評分助手", layout="wide")

## --- 1. 文件處理函數 ---
def extract_text(file):
    if file.name.endswith(".pdf"):
        doc = fitz.open(stream=file.read(), filetype="pdf")
        return "\n".join([page.get_text() for page in doc])
    elif file.name.endswith(".docx"):
        doc = Document(file)
        return "\n".join([p.text for p in doc.paragraphs])
    return ""

## --- 2. 界面設計 ---
st.sidebar.title("設置中心")
api_key = st.sidebar.text_input("輸入 OpenAI API Key", type="password")
teacher_file = st.sidebar.file_uploader("1. 上傳標準答案 (IAST)", type=["pdf", "docx"])

st.header("📿 梵文 IAST 名詞變格批次評分")
student_files = st.file_uploader("2. 批量上傳學生作業 (可選多個文件)", type=["pdf", "docx"], accept_multiple_files=True)

if st.button("🚀 開始批次評分"):
    if not (api_key and teacher_file and student_files):
        st.warning("請確保 API Key、標準答案和學生文件都已準備就緒。")
    else:
        teacher_text = extract_text(teacher_file)
        all_results = []
        
        progress_text = "正在批改中..."
        my_bar = st.progress(0, text=progress_text)
        
        for idx, s_file in enumerate(student_files):
            student_text = extract_text(s_file)
            
            # 這裡調用 AI API (以模擬為例)
            # 實際部署時使用 openai.ChatCompletion.create()
            result = {
                "學生文件名": s_file.name,
                "得分": 90, # 假設結果
                "錯誤細節": "在第2題中，'devatāḥ' 誤寫為 'devatah' (缺少長音ā)",
                "評語": "對長音的掌握尚可，需注意 visarga 的變音。"
            }
            all_results.append(result)
            
            # 更新進度條
            my_bar.progress((idx + 1) / len(student_files), text=f"已完成: {s_file.name}")

        # --- 3. 結果顯示與下載 ---
        st.success("🎉 所有作業批改完成！")
        results_df = pd.DataFrame(all_results)
        st.table(results_df)
        
        # 下載 CSV
        csv = results_df.to_csv(index=False).encode('utf-8-sig')
        st.download_button("📥 下載完整成績表 (CSV)", data=csv, file_name="sanskrit_grades.csv")
