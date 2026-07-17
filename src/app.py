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
    "新生": [
        "报到那天先去哪?",
        "学费什么时候交?",
        "宿舍是 4 人间还是 6 人间?",
        "有人冒充辅导员要钱怎么办?",
    ],
    "在校生": [
        "怎么开在读证明?",
        "校园卡丢了怎么补?",
        "转专业怎么转?",
    ],
    "教师": [
        "差旅怎么报销?",
        "调课怎么申请?",
        "教室设备坏了找谁?",
        "科研项目去哪申报?",
    ],
}


def main():
    st.title("小航 · 郑州航院校园信息助手")

    if "history" not in st.session_state:
        st.session_state["history"] = []

    role = st.selectbox("你是?", ["新生", "在校生", "教师"])

    st.markdown("**试试这些问题：**")
    cols = st.columns(4)
    questions = PRESET_QUESTIONS.get(role, [])
    for i, q in enumerate(questions):
        with cols[i % 4]:
            if st.button(q, key=f"q_{i}"):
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
            data = {
                "model": "deepseek-ai/DeepSeek-V4-Pro",
                "messages": [
                    {"role": "system", "content": get_system_prompt(role, load_school_info())},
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