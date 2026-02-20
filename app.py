import streamlit as st
import pandas as pd

# 페이지 기본 설정
st.set_page_config(page_title="데일리 단어장", page_icon="📖", layout="centered")

# 데이터 불러오기
@st.cache_data
def load_data():
    file_name = 'MVP1.xlsx'
    df = pd.read_excel(file_name, header=None, names=['DAY', 'Word', 'Meaning'], engine='openpyxl')
    return df

try:
    df = load_data()
    
    # 🌟 핵심: 암기 완료한 단어를 기억하는 '세션 저장소' 만들기
    if 'memorized' not in st.session_state:
        st.session_state.memorized = set()

    # 화면 상단 타이틀
    st.title("📖 영단어 데일리 학습장")
    st.markdown("**모르는 단어만 집중적으로! 다 외운 단어는 체크해서 지워보세요.**")
    st.divider()

    # DAY 선택 드롭다운
    days_list = df['DAY'].dropna().unique()
    selected_day = st.selectbox("📚 학습할 DAY를 선택하세요:", days_list)

    # 선택한 DAY의 데이터 필터링
    day_data = df[df['DAY'] == selected_day]
    total_words = len(day_data)
    
    # 현재 DAY에서 암기 완료된 단어 개수 계산
    memorized_count = sum(1 for _, row in day_data.iterrows() if f"{selected_day}_{row['Word']}" in st.session_state.memorized)
    
    # 진도율(Progress bar) 표시
    st.write(f"전체 **{total_words}**개 중 **{memorized_count}**개 암기 완료!")
    st.progress(memorized_count / total_words if total_words > 0 else 0)
    
    # 초기화 버튼 (다시 처음부터 외우고 싶을 때)
    if st.button("🔄 현재 DAY 암기 기록 초기화"):
        for _, row in day_data.iterrows():
            key = f"{selected_day}_{row['Word']}"
            if key in st.session_state.memorized:
                st.session_state.memorized.remove(key)
        st.rerun() # 화면 새로고침

    st.write("")

    # 단어장 (플래시카드) 화면 출력
    for index, row in day_data.iterrows():
        word = str(row['Word']).strip()
        meaning = str(row['Meaning']).strip()
        
        # 단어마다 고유한 이름(Key) 부여
        word_key = f"{selected_day}_{word}"
        
        # 🌟 핵심: 암기 완료 목록에 '없는' 단어만 화면에 보여주기
        if word_key not in st.session_state.memorized:
            with st.expander(f"**{word}**"):
                st.success(f"💡 뜻: {meaning}")
                
                # 다 외웠어요 버튼
                if st.button("✅ 다 외웠어요! (숨기기)", key=f"btn_{word_key}"):
                    st.session_state.memorized.add(word_key)
                    st.rerun() # 버튼을 누르면 화면이 즉시 새로고침되며 단어가 사라짐

    # 모든 단어를 다 외웠을 때 나오는 축하 메시지
    if memorized_count == total_words and total_words > 0:
        st.balloons() # 풍선 애니메이션 효과
        st.info("🎉 축하합니다! 이 DAY의 모든 단어를 완벽하게 암기했습니다.")

    st.divider()
    st.caption("© 2026 데일리 단어장 App")

except FileNotFoundError:
    st.error("🚨 데이터 파일을 찾을 수 없습니다. 'MVP1.xlsx' 파일이 app.py와 같은 폴더 안에 있는지 확인해주세요.")
except Exception as e:
    st.error(f"🚨 에러가 발생했습니다: {e}")