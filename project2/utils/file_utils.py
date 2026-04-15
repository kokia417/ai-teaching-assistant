# utils/file_utils.py
import os
import json
import glob
from datetime import datetime
import streamlit as st
from config.settings import PROMPT_DIR, SAVE_DIR


# ========== 提示词文件操作 ==========
def list_prompt_files():
    """列出所有提示词文件"""
    try:
        if not os.path.exists(PROMPT_DIR):
            return []
        files = glob.glob(os.path.join(PROMPT_DIR, '*.txt'))
        return [os.path.basename(f) for f in files]
    except Exception as e:
        st.error(f"❌ 读取提示词文件夹失败: {str(e)}")
        return []


def load_prompt_content(filename):
    """读取提示词内容"""
    try:
        filepath = os.path.join(PROMPT_DIR, filename)
        if not os.path.exists(filepath):
            return ""
        with open(filepath, 'r', encoding='utf-8') as f:
            return f.read().strip()
    except Exception as e:
        st.error(f"❌ 读取提示词文件失败: {str(e)}")
        return ""


def save_prompt_file(filename, content):
    """保存提示词文件"""
    try:
        filepath = os.path.join(PROMPT_DIR, filename)
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        return True
    except Exception as e:
        st.error(f"❌ 保存提示词文件失败: {str(e)}")
        return False


def delete_prompt_file(filename):
    """删除提示词文件"""
    try:
        filepath = os.path.join(PROMPT_DIR, filename)
        if os.path.exists(filepath):
            os.remove(filepath)
            return True
        return False
    except Exception as e:
        st.error(f"❌ 删除提示词文件失败: {str(e)}")
        return False


# ========== 对话文件操作 ==========
def save_conversation(messages, model_name, prompt_name, filename=None):
    """保存对话历史"""
    try:
        os.makedirs(SAVE_DIR, exist_ok=True)
        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = os.path.join(SAVE_DIR, f'conversation_{timestamp}.json')

        data = {
            'created_at': datetime.now().isoformat(),
            'model': model_name,
            'prompt': prompt_name,
            'messages': messages
        }
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return filename
    except Exception as e:
        st.error(f"❌ 保存对话失败: {str(e)}")
        return None


def load_conversation(filepath):
    """加载对话历史"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return data['messages']
    except Exception as e:
        st.error(f"❌ 加载对话失败: {str(e)}")
        return None


def list_conversation_files():
    """列出所有对话文件"""
    try:
        if not os.path.exists(SAVE_DIR):
            return []
        return [f for f in os.listdir(SAVE_DIR) if f.endswith('.json')]
    except Exception as e:
        st.error(f"❌ 读取对话文件夹失败: {str(e)}")
        return []