import streamlit as st
import pandas as pd
import os

# ---------------------------------------------------------
# 1. ページ設定 & シンプルダークモード
# ---------------------------------------------------------
st.set_page_config(page_title="県商ボット", page_icon="🏫", layout="wide")

# CSSで「余計な装飾」を削ぎ落とし、シンプルに見やすくする
st.markdown("""
<style>
    /* 1. 上の白いバー（ヘッダー）を消す */
    header[data-testid="stHeader"] {
        display: none;
    }
    /* 上の余白を詰める */
    .block-container {
        padding-top: 1rem;
    }

    /* 2. 全体の背景色（モダンなダークグレー） */
    .stApp {
        background-color: #0E1117;
        color: #FFFFFF;
    }

    /* 3. テキストの色を強制的に「白」にする（見やすさ最優先） */
    h1, h2, h3, p, div, span, li {
        color: #FFFFFF !important;
        font-family: 'Helvetica', 'Arial', sans-serif;
    }

    /* 4. チャット入力欄のデザイン（暗くして馴染ませる） */
    .stChatInputContainer textarea {
        background-color: #262730; 
        color: #FFFFFF !important;
        border: 1px solid #4A4A4A;
        border-radius: 10px;
    }
    
    /* 5. リンクの色（青だと見にくいので水色に） */
    a {
        color: #00BFFF !important;
    }

    /* ※吹き出しの背景色や枠線はすべて削除しました。
       これにより、文字とアイコンだけのシンプルな表示になります。 */

</style>
""", unsafe_allow_html=True)

st.title("knsAI")
st.write("学校生活、部活、進路のことなど、なんでも聞いてください！" \
"        自動翻訳を切らないと日本語がおかしくなることがあるので切ることをお勧めします！")

# ---------------------------------------------------------
# 2. データの読み込み機能
# ---------------------------------------------------------
def load_data():
    current_dir = os.path.dirname(os.path.abspath(__file__))
    
    files = [
        "school_life.csv",
        "academic_system.csv",
        "department_info.csv",
        "club_activities.csv"
    ]
    
    all_data = []
    
    for file in files:
        file_path = os.path.join(current_dir, file)
        if os.path.exists(file_path):
            try:
                df = pd.read_csv(file_path)
                all_data.append(df)
            except Exception:
                pass 
            
    if not all_data:
        return pd.DataFrame(columns=["category", "keywords", "answer", "note"])
    
    combined_df = pd.concat(all_data, ignore_index=True)
    
    if "keywords" in combined_df.columns:
        combined_df["keywords"] = combined_df["keywords"].fillna("")
    
    return combined_df

df = load_data()

# ---------------------------------------------------------
# 3. 回答を探す機能
# ---------------------------------------------------------
def get_response(user_input):
    if df.empty:
        return "データがありません。", None
        
    user_input = user_input.lower()
    
    best_match_row = None
    max_score = 0
    matched_keywords_log = []
    
    for index, row in df.iterrows():
        if "keywords" not in df.columns: continue
        
        keywords = str(row["keywords"]).split(",")
        score = 0
        current_hits = []
        
        for keyword in keywords:
            clean_keyword = keyword.strip().lower()
            if len(clean_keyword) == 1:
                if clean_keyword == user_input:
                    score += 1
                    current_hits.append(clean_keyword)
            elif clean_keyword and clean_keyword in user_input:
                score += 1
                current_hits.append(clean_keyword)
        
        if score > max_score:
            max_score = score
            best_match_row = row
            matched_keywords_log = current_hits
    
    if best_match_row is not None and max_score > 0:
        answer = best_match_row["answer"]
        answer = answer.replace("\\n", "\n")
        
        if pd.notna(best_match_row["note"]) and str(best_match_row["note"]) != "":
            answer += f"\n\n💡 {best_match_row['note']}"
            
        debug_info = f"（ヒット: {matched_keywords_log} / {max_score}点）"
        return answer, debug_info
    
    return "すみません、その情報は見つかりませんでした🙇‍♂️\nもう少し具体的に聞いてみてください！", None

# ---------------------------------------------------------
# 4. チャット画面
# ---------------------------------------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("質問を入力してね..."):
    with st.chat_message("user"):
        st.markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    response_text, debug_info = get_response(prompt)

    with st.chat_message("assistant"):
        st.markdown(response_text)
            
    st.session_state.messages.append({"role": "assistant", "content": response_text})

