import requests
import streamlit as st
from pathlib import Path
from dotenv import load_dotenv
import os
import sys
import time

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from prompts import load_school_info, get_system_prompt

load_dotenv()

API_URL = os.getenv("API_URL", "https://api.siliconflow.cn/v1/chat/completions")

try:
    secrets_key = st.secrets.get("API_KEY", "sk-zjpoetkghtrdhsnwufiqefluatrqrcypbvswvnnyzifppslz")
except Exception:
    secrets_key = ""
API_KEY = os.getenv("API_KEY", secrets_key)

HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
}

PRESET_QUESTIONS = {
    "新生指南": [
        "报到那天先去哪?",
        "学费什么时候交?",
        "宿舍是 4 人间还是 6 人间?",
        "校园卡怎么办理?",
        "入学需要带什么?",
        "新生教育什么时候开始?",
    ],
    "办事流程": [
        "怎么开在读证明?",
        "校园卡丢了怎么补?",
        "转专业怎么转?",
        "宿舍调整怎么申请?",
        "成绩单怎么打印?",
        "户籍迁入怎么办理?",
    ],
    "应急防骗": [
        "有人冒充辅导员要钱怎么办?",
        "遇到诈骗电话怎么办?",
        "心理危机求助电话是多少?",
        "宿舍着火了怎么办?",
        "校园 110 是多少?",
        "校医院急诊电话是多少?",
    ],
}


def main():
    st.title("小航 · 郑州航院校园信息助手")

    if "history" not in st.session_state:
        st.session_state["history"] = []

    role = st.selectbox("你是?", ["新生", "在校生", "教师"])

    tab1, tab2, tab3 = st.tabs(["📚 新生指南", "📋 办事流程", "⚠️ 应急防骗"])

    with tab1:
        st.markdown("**新生常见问题：**")
        cols = st.columns(3)
        questions = PRESET_QUESTIONS.get("新生指南", [])
        for i, q in enumerate(questions):
            with cols[i % 3]:
                if st.button(q, key=f"tab1_{i}"):
                    st.session_state["question"] = q
                    st.rerun()

    with tab2:
        st.markdown("**办事流程相关：**")
        cols = st.columns(3)
        questions = PRESET_QUESTIONS.get("办事流程", [])
        for i, q in enumerate(questions):
            with cols[i % 3]:
                if st.button(q, key=f"tab2_{i}"):
                    st.session_state["question"] = q
                    st.rerun()

    with tab3:
        st.markdown("**应急防骗指南：**")
        cols = st.columns(3)
        questions = PRESET_QUESTIONS.get("应急防骗", [])
        for i, q in enumerate(questions):
            with cols[i % 3]:
                if st.button(q, key=f"tab3_{i}"):
                    st.session_state["question"] = q
                    st.rerun()

    question = st.text_input("有啥想问的?", value=st.session_state.get("question", ""))

    if st.session_state["history"]:
        col1, col2 = st.columns([3, 1])
        with col1:
            with st.expander(f"📜 历史对话记录（最近 {len(st.session_state['history'])} 条）", expanded=False):
                for idx, (q, a) in enumerate(reversed(st.session_state["history"]), 1):
                    st.markdown(f"**问 {idx}：** {q}")
                    st.markdown(f"**答 {idx}：** {a}")
                    st.markdown("---")
        with col2:
            if st.button("🗑️ 清空对话", key="clear_history"):
                st.session_state["history"] = []
                st.session_state["question"] = ""
                st.rerun()


    if question and question.strip():
        # 和上面一样，用 __file__ 定位项目根目录
        src_dir = Path(__file__).resolve().parent
        project_root = src_dir.parent
        raw_dir = project_root / "data"

        # 获取所有 md 文件
        raw_files = list(raw_dir.glob("*.md"))

        if not raw_files:
            st.warning("数据文件缺失，请补齐 data 目录下的 md 文件")
        else:
            if not API_KEY:
                st.error("API Key 未配置，请联系老师获取")
                return
            school_info = load_school_info()
            system_prompt = get_system_prompt(role, school_info)
            print(f"[DEBUG] school_info length: {len(school_info)} chars")
            print(f"[DEBUG] system_prompt length: {len(system_prompt)} chars")
            
            data = {
                "model": "deepseek-ai/DeepSeek-V4-Pro",
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": question},
                ],
            }

            try:
                start_time = time.time()
                response = requests.post(API_URL, headers=HEADERS, json=data, timeout=300)
                end_time = time.time()
                
                if response.status_code == 401:
                    st.error("API Key 失效，请联系老师重新获取")
                elif response.status_code != 200:
                    st.error(f"API 异常，状态码：{response.status_code}")
                else:
                    result = response.json()
                    answer = result["choices"][0]["message"]["content"]
                    st.write(answer)
                    
                    response_time = round(end_time - start_time, 2)
                    word_count = len(answer)
                    st.caption(f"⏱️ 响应耗时：{response_time} 秒 | 📝 回复字数：{word_count} 字")
                    
                    st.session_state["history"].append((question.strip(), answer))
                    if len(st.session_state["history"]) > 5:
                        st.session_state["history"] = st.session_state["history"][-5:]
            except requests.exceptions.Timeout:
                st.error("AI 响应超时，请稍后再试")
            except requests.exceptions.ConnectionError:
                st.error("网络连接失败，请检查网络")
            except (KeyError, IndexError):
                st.error("AI 返回格式异常，请重试")
            except Exception as e:
                st.error(f"发生错误：{e}")
    elif question is not None and not question.strip():
        st.info("请输入你的问题")

    st.divider()
    st.header("📞 电话黄页")
    st.caption("AI 答不上来时，可以直接查这里")

    yellow_page = """| 部门 | 电话 |
|------|------|
| 校园 110（保卫处 24h） | 0371-61916110 ⚠ 以官方为准 |
| 学校总值班室 | 0371-61911000 ⚠ 以官方为准 |
| 后勤管理处 | 0371-61912800 ⚠ 以官方为准 |
| 后勤服务热线/物业报修 | 0371-61913110 ⚠ 以官方为准 |
| 校医院急诊（24h） | 0371-61912730 ⚠ 以官方为准 |
| 招生办公室 | 0371-61916161 ⚠ 以官方为准 |
| 信息管理中心（网信中心） | 0371-61912718 ⚠ 以官方为准 |
"""
    st.markdown(yellow_page)


if __name__ == "__main__":
    main()