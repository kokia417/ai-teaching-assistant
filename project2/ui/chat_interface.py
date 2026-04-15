# ui/chat_interface.py
import streamlit as st
from core.api_handler import stream_response
from config.settings import MODEL_VERSIONS
from core.client import get_agent_response


def render_chat_interface(client):
    """渲染主聊天界面"""
    _display_welcome_message()
    _display_chat_history()
    _handle_user_input(client)


def _display_welcome_message():
    """显示欢迎信息"""
    with st.chat_message("assistant"):
        welcome_msg = """你好！我是**智学老师**，你的AI教学助手。

🎓 我会通过提问引导你思考，一步步掌握知识。

今天想学习什么？你可以：
- 问一个概念（如：什么是机器学习？）
- 学习代码（如：教我用Python写一个循环）
- 开始一个实践项目

让我们开始吧！"""
        st.markdown(welcome_msg)


def _display_chat_history():
    """显示历史消息"""
    for message in st.session_state.messages[1:]:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])


def _handle_user_input(client):
    """处理用户输入和API调用（支持智能体模式）"""
    prompt = st.chat_input("向智学老师提问...")
    if not prompt:
        return

    # 显示用户消息
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # 获取AI回复
    with st.chat_message("assistant"):
        placeholder = st.empty()

        # 判断是否使用智能体模式
        if st.session_state.get('agent_mode', False):
            with st.spinner("🔍 智能研究模式 - 正在搜索资料并思考..."):
                try:
                    reply = get_agent_response(prompt)
                    if reply:
                        placeholder.markdown(reply)
                        st.session_state.messages.append({"role": "assistant", "content": reply})
                    else:
                        st.warning("⚠️ 智能体模式暂时不可用，切换到普通模式...")
                        _normal_chat(client, prompt, placeholder)
                except Exception as e:
                    st.error(f"❌ 智能体模式出错: {str(e)}")
                    _normal_chat(client, prompt, placeholder)
        else:
            _normal_chat(client, prompt, placeholder)


def _normal_chat(client, prompt, placeholder):
    """普通聊天模式（流式输出）"""
    model = st.session_state.current_model

    with st.status(f"使用 {MODEL_VERSIONS[model]['name']} 思考...", expanded=False) as status:
        reply, error = stream_response(client, model, st.session_state.messages, placeholder)
        status.update(label="✅ 回复完成" if not error else "❌ 出错", state="complete")

    if reply and not error:
        st.session_state.messages.append({"role": "assistant", "content": reply})