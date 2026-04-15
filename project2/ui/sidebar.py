# ui/sidebar.py
import streamlit as st
import os
import time
from config.settings import MODEL_VERSIONS
from utils.file_utils import (
    list_prompt_files, load_prompt_content, save_prompt_file,
    delete_prompt_file, save_conversation, load_conversation,
    list_conversation_files
)
from utils.session_utils import reset_conversation
from core.client import check_api_connection


def render_sidebar(client):
    """渲染侧边栏所有组件"""
    with st.sidebar:
        _render_model_selector()
        st.divider()
        _render_agent_switch()  # 智能体开关
        st.divider()
        _render_courseware_generator()  # 课件生成器
        st.divider()
        _render_simulation_generator()  # 虚拟仿真实验
        st.divider()
        _render_report_generator()  # 实验报告生成
        st.divider()
        _render_status_and_check(client)


def _render_agent_switch():
    """智能体模式开关"""
    st.header("🔧 高级功能")

    agent_mode = st.toggle(
        "🔍 智能研究模式",
        value=st.session_state.get('agent_mode', False),
        help="开启后，AI可以联网搜索最新资料来辅助回答"
    )

    if agent_mode != st.session_state.get('agent_mode', False):
        st.session_state.agent_mode = agent_mode
        if agent_mode:
            st.success("✅ 智能研究模式已开启，AI可以联网搜索了！")
        else:
            st.info("智能研究模式已关闭")

    if agent_mode:
        st.caption("💡 提示：当AI不确定时，会自动搜索网络来获取最新信息")


def _render_model_selector():
    """模型选择区域"""
    st.header("🧠 模型版本")
    model_options = list(MODEL_VERSIONS.keys())
    selected_model = st.selectbox(
        "选择AI大脑",
        options=model_options,
        format_func=lambda x: f"{MODEL_VERSIONS[x]['emoji']} {MODEL_VERSIONS[x]['name']}",
    )
    model_info = MODEL_VERSIONS[selected_model]
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("速度", model_info["speed"])
    with col2:
        st.metric("上下文", f"{model_info['context_length']}")
    with col3:
        st.metric("成本", model_info["cost"])
    st.caption(f"📌 {model_info['description']}")

    if 'current_model' not in st.session_state:
        st.session_state.current_model = selected_model
    elif st.session_state.current_model != selected_model:
        st.session_state.current_model = selected_model
        st.rerun()


def _render_courseware_generator():
    """课件生成器"""
    st.header("📚 课件生成器")

    topic = st.text_input(
        "课程主题",
        placeholder="例如：机器学习基础、Python程序设计、神经网络入门",
        key="courseware_topic"
    )

    col1, col2 = st.columns(2)
    with col1:
        duration = st.selectbox(
            "课时",
            [1, 2, 3, 4],
            index=1,
            key="courseware_duration"
        )
    with col2:
        difficulty = st.selectbox(
            "难度",
            ["入门", "进阶", "高级"],
            key="courseware_difficulty"
        )

    target_audience = st.selectbox(
        "目标受众",
        ["大学生（通识课）", "大学生（专业课）", "高中生", "职场人士"],
        key="courseware_audience"
    )

    if st.button("🚀 一键生成课件", type="primary", use_container_width=True):
        if topic.strip():
            with st.spinner("正在生成课件，请稍候（约10-20秒）..."):
                try:
                    from utils.courseware_utils import generate_courseware, save_courseware

                    courseware = generate_courseware(
                        topic=topic,
                        duration=duration,
                        difficulty=difficulty,
                        target_audience=target_audience.split("（")[0]
                    )

                    filepath = save_courseware(courseware, topic)

                    st.success("✅ 课件生成成功！")

                    st.download_button(
                        label="📥 点击下载课件 (Markdown格式)",
                        data=courseware,
                        file_name=f"课件_{topic}.md",
                        mime="text/markdown",
                        use_container_width=True
                    )

                    st.info(f"📁 文件已保存至: `{filepath}`")

                    with st.expander("📖 预览课件内容"):
                        st.markdown(courseware)

                except Exception as e:
                    st.error(f"❌ 生成失败: {e}")
        else:
            st.warning("⚠️ 请输入课程主题")

    st.caption("💡 提示：输入课程主题，AI将自动生成完整的教学课件（含教学目标、知识点、练习、作业等）")


def _render_simulation_generator():
    """虚拟仿真实验生成器"""
    st.header("🔬 虚拟仿真实验")

    exp_type = st.selectbox("实验类型", ["物理实验", "化学实验", "数学仿真"], key="sim_type")
    exp_name = st.text_input("实验名称", placeholder="例：单摆周期实验", key="sim_name")

    preset = st.selectbox("快速选择", ["", "单摆周期实验", "欧姆定律实验", "抛体运动仿真"], key="sim_preset")
    if preset:
        exp_name = preset

    st.caption("💡 生成HTML文件，用浏览器打开可交互")

    if st.button("🔬 生成实验", type="primary", use_container_width=True):
        if exp_name.strip():
            with st.status("生成仿真实验中...", expanded=True) as status:
                status.update(label="🔄 准备中...", state="running")
                try:
                    from utils.simulation_utils import generate_simulation, save_simulation

                    type_map = {"物理实验": "physics", "化学实验": "chemistry", "数学仿真": "math"}

                    status.update(label="🤖 AI生成中（约15-25秒）...", state="running")
                    html = generate_simulation(exp_name, type_map.get(exp_type, "physics"))

                    status.update(label="💾 保存中...", state="running")
                    save_simulation(html, exp_name)

                    status.update(label="✅ 完成！", state="complete")

                    st.success("生成成功！")
                    st.download_button(
                        label="📥 下载HTML实验",
                        data=html,
                        file_name=f"实验_{exp_name}.html",
                        mime="text/html"
                    )
                    st.info("💡 下载后用浏览器打开即可交互")
                except Exception as e:
                    status.update(label=f"❌ 失败", state="error")
                    st.error(f"错误: {e}")
        else:
            st.warning("请输入实验名称")


def _render_report_generator():
    """实验报告生成器"""
    st.header("📄 实验报告生成")

    task = st.text_area("实验任务描述", height=100,
                        placeholder="例：分析某商品销量与广告费用的关系...",
                        key="report_task")

    st.caption("💡 生成Markdown报告，含数据分析和图表")

    if st.button("📊 生成报告", type="primary", use_container_width=True):
        if task.strip():
            with st.status("生成报告中...", expanded=True) as status:
                status.update(label="📝 分析任务...", state="running")
                try:
                    from utils.report_utils import generate_report

                    status.update(label="🤖 AI生成中（约10-20秒）...", state="running")
                    result = generate_report(task)

                    status.update(label="✅ 完成！", state="complete")

                    with open(result, 'r', encoding='utf-8') as f:
                        data = f.read()
                    st.success("生成成功！")
                    st.download_button(
                        label="📥 下载报告",
                        data=data,
                        file_name="实验报告.md",
                        mime="text/markdown"
                    )
                except Exception as e:
                    status.update(label=f"❌ 失败", state="error")
                    st.error(f"错误: {e}")
        else:
            st.warning("请输入任务描述")


def _render_status_and_check(client):
    """状态检查"""
    if st.button("🔌 检查API", use_container_width=True):
        with st.spinner("检查中..."):
            ok, msg = check_api_connection(client)
            if ok:
                st.success("✅ API正常")
            else:
                st.error(f"❌ {msg}")