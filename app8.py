import streamlit as st
import pandas as pd
from datetime import date
from PIL import Image

st.set_page_config(page_title="光熱費・写真家計簿", page_icon="📝")

st.title("📸 光熱費・明細スキャン")
st.caption("明細の写真を撮って、電気・ガス・水道代を自動記録（開発中）")

# --- データ管理 ---
if 'utility_logs' not in st.session_state:
    st.session_state.utility_logs = pd.DataFrame(
        columns=["年月", "種別", "金額(円)", "備考"]
    )

# --- 写真アップロードエリア ---
with st.expander("📷 明細をアップロードする", expanded=True):
    uploaded_file = st.file_uploader("明細の写真を撮るか、選択してください", type=['png', 'jpg', 'jpeg'])
    
    if uploaded_file is not None:
        image = Image.open(uploaded_file)
        st.image(image, caption='アップロードされた明細', use_container_width=True)
        
        st.info("💡 ここでAIが文字を解析します（現在は手入力で補完してください）")
        
        # 解析結果を模した入力欄
        col1, col2, col3 = st.columns(3)
        u_month = col1.selectbox("何月分？", [f"{i}月分" for i in range(1, 13)])
        u_type = col2.selectbox("種別", ["電気", "ガス", "水道"])
        u_price = col3.number_input("金額 (円)", min_value=0, step=1)
        
        if st.button("この内容で履歴に保存"):
            new_data = pd.DataFrame({
                "年月": [f"{date.today().year}年{u_month}"],
                "種別": [u_type],
                "金額(円)": [u_price],
                "備考": ["写真から登録"]
            })
            st.session_state.utility_logs = pd.concat([st.session_state.utility_logs, new_data], ignore_index=True)
            st.success("履歴に追加しました！")

# --- 履歴の表示（見返し機能） ---
st.write("---")
st.subheader("📊 光熱費の履歴")

if not st.session_state.utility_logs.empty:
    # フィルター機能
    target_type = st.multiselect("絞り込み", ["電気", "ガス", "水道"], default=["電気", "ガス", "水道"])
    display_df = st.session_state.utility_logs[st.session_state.utility_logs["種別"].isin(target_type)]
    
    st.dataframe(display_df, use_container_width=True)
    
    # 簡単な合計表示
    total = display_df["金額(円)"].sum()
    st.metric("表示中の合計金額", f"{total:,} 円")
else:
    st.write("まだ記録がありません。明細をアップロードしてみましょう！")

    