import requests
import streamlit as st
from pathlib import Path
from dotenv import load_dotenv
import os
import sys
import time
from typing import Dict, List, Tuple

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from prompts import load_all_docs, search_relevant_docs, get_system_prompt

load_dotenv()

API_URL = os.getenv("API_URL", "https://api.siliconflow.cn/v1/chat/completions")

try:
    secrets_key = st.secrets.get("API_KEY", "")
except Exception:
    secrets_key = ""
API_KEY = os.getenv("API_KEY", secrets_key)

PRESET_QUESTIONS: Dict[str, List[str]] = {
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


def render_preset_questions(tab_title: str, questions: List[str], tab_key: str) -> None:
    """渲染单个标签页中的推荐问题按钮"""
    st.markdown(f"**{tab_title}：**")
    cols = st.columns(3)
    for i, q in enumerate(questions):
        with cols[i % 3]:
            if st.button(q, key=f"{tab_key}_{i}"):
                st.session_state["question"] = q
                st.rerun()


def get_headers(api_key: str) -> Dict[str, str]:
    """获取 API 请求头"""
    return {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }


def main() -> None:
    st.title("小航 · 郑州航院校园信息助手")

    if "history" not in st.session_state:
        st.session_state["history"] = []

    role = st.selectbox("你是?", ["新生", "在校生", "教师"])

    tab1, tab2, tab3 = st.tabs(["📚 新生指南", "📋 办事流程", "⚠️ 应急防骗"])

    with tab1:
        render_preset_questions("新生常见问题", PRESET_QUESTIONS["新生指南"], "tab1")

    with tab2:
        render_preset_questions("办事流程相关", PRESET_QUESTIONS["办事流程"], "tab2")

    with tab3:
        render_preset_questions("应急防骗指南", PRESET_QUESTIONS["应急防骗"], "tab3")

    question = st.text_input("有啥想问的?", value=st.session_state.get("question", ""))

    if st.session_state["history"]:
        col1, col2 = st.columns([3, 1])
        with col1:
            with st.expander(
                f"📜 历史对话记录（最近 {len(st.session_state['history'])} 条）",
                expanded=False,
            ):
                for idx, (q_text, a_text) in enumerate(
                    reversed(st.session_state["history"]), 1
                ):
                    st.markdown(f"**问 {idx}：** {q_text}")
                    st.markdown(f"**答 {idx}：** {a_text}")
                    st.markdown("---")
        with col2:
            if st.button("🗑️ 清空对话", key="clear_history"):
                st.session_state["history"] = []
                st.session_state["question"] = ""
                st.rerun()

    if question and question.strip():
        if not API_KEY:
            st.error("API Key 未配置，请联系老师获取")
            return

        docs = load_all_docs()
        if not docs:
            st.warning("⚠️ 未加载到数据文件，请检查 data/ 目录下是否有 md 文件")
            school_info = ""
        else:
            school_info = search_relevant_docs(question, docs)
            if not school_info:
                school_info = "\n\n".join(f"=== {name} ===\n{content}" for name, content in docs)
        
        data = {
            "model": "deepseek-ai/DeepSeek-V4-Pro",
            "messages": [
                {"role": "system", "content": get_system_prompt(role, school_info)},
                {"role": "user", "content": question},
            ],
        }

        try:
            start_time = time.time()
            response = requests.post(
                API_URL, headers=get_headers(API_KEY), json=data, timeout=300
            )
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
                st.caption(
                    f"⏱️ 响应耗时：{response_time} 秒 | 📝 回复字数：{word_count} 字"
                )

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
    st.caption("AI 答不上来时，可以查这里")

    yellow_page = """| 部门 | 电话 |
|------|------|
| 校园 110（保卫处 24h） | 0371-61916110 ⚠ 以官方为准 |
| 学校总值班室 | 0371-61911000 ⚠ 以官方为准 |
| 后勤管理处 | 0371-61912800 ⚠ 以官方为准 |
| 后勤服务热线/物业报修 | 0371-61913110 ⚠ 以官方为准 |
| 校医院急诊（24h） | 0371-61912730 ⚠ 以官方为准 |
| 招生办公室 | 0371-61916161 ⚠ 以官方为准 |
| 信息管理中心（网信中心） | 0371-61912718 ⚠ 以官方为准 |"""
    st.markdown(yellow_page)


if __name__ == "__main__":
    main()