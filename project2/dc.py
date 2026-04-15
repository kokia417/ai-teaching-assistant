# dc.py
import streamlit as st
from core.client import get_client
from ui.sidebar import render_sidebar
from ui.chat_interface import render_chat_interface
from utils.file_utils import load_prompt_content

# 页面配置 - 必须在最开头
st.set_page_config(
    page_title="AI 教学助手 - 智学老师",
    page_icon="📖",
    layout="wide"
)

# 标题和说明
st.title("🎓 AI 教学助手 - 智学老师")
st.caption("你的专属人工智能通识课在线教师")

# 初始化客户端
client = get_client()
if not client:
    st.stop()

# 强制使用 ai_course_teacher.txt
PROMPT_FILE = 'ai_course_teacher.txt'

# 初始化会话状态
if "messages" not in st.session_state:
    content = load_prompt_content(PROMPT_FILE)
    if content:
        st.session_state.messages = [{"role": "system", "content": content}]
    else:
        st.error(f"❌ 无法加载提示词内容: {PROMPT_FILE}")
        st.stop()

if "current_model" not in st.session_state:
    st.session_state.current_model = "deepseek-chat"

if "agent_mode" not in st.session_state:
    st.session_state.agent_mode = False

# 渲染侧边栏
render_sidebar(client)

# 在主聊天界面之前添加智能体模式提示
if st.session_state.get('agent_mode', False):
    st.info("🔍 **智能研究模式已开启** - AI 可以联网搜索最新资料来辅助回答")

# 渲染主聊天界面
render_chat_interface(client)