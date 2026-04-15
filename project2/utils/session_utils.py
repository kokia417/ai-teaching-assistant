# utils/session_utils.py
import streamlit as st
from utils.file_utils import load_prompt_content


def init_session_state(prompt_files, default_prompt):
    """初始化会话状态"""
    if "messages" not in st.session_state:
        content = load_prompt_content(default_prompt)
        if content:
            st.session_state.messages = [{"role": "system", "content": content}]
        else:
            st.error("❌ 无法加载提示词内容")
            st.stop()

    if "current_prompt" not in st.session_state:
        st.session_state.current_prompt = default_prompt

    if "current_model" not in st.session_state:
        st.session_state.current_model = "deepseek-chat"


def reset_conversation(prompt_name):
    """重置对话（保留system消息）"""
    content = load_prompt_content(prompt_name)
    if content:
        st.session_state.messages = [{"role": "system", "content": content}]
        return True
    return False