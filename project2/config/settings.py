# config/settings.py
import os
import sys

def get_base_path():
    """获取基础路径（支持打包）"""
    if getattr(sys, 'frozen', False):
        return sys._MEIPASS
    else:
        return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# API配置
API_KEY = 'sk-c6c65743a3484661a92ab1bc92f10de9'
BASE_URL = 'https://api.deepseek.com'
TIMEOUT = 30
MAX_RETRIES = 3

# 默认模型
MODEL = 'deepseek-chat'

# 目录配置 - 使用绝对路径
BASE_PATH = get_base_path()
PROMPT_DIR = os.path.join(BASE_PATH, 'prompts')
SAVE_DIR = os.path.join(os.path.expanduser('~'), 'AI教学助手数据', 'data')
OUTPUT_DIR = os.path.join(os.path.expanduser('~'), 'AI教学助手数据', 'reports')

# 确保用户数据目录存在
os.makedirs(SAVE_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

# 模型版本配置（保持不变）
MODEL_VERSIONS = {
    "deepseek-chat": {
        "name": "DeepSeek 标准版",
        "description": "通用对话模型，响应快速",
        "context_length": 8192,
        "cost": "低",
        "speed": "快",
        "emoji": "⚡"
    },
    "deepseek-coder": {
        "name": "DeepSeek 编程版",
        "description": "擅长代码生成和技术问题",
        "context_length": 8192,
        "cost": "中",
        "speed": "中",
        "emoji": "💻"
    },
    "deepseek-reasoner": {
        "name": "DeepSeek 推理版",
        "description": "深度思考，适合复杂问题",
        "context_length": 4096,
        "cost": "高",
        "speed": "慢",
        "emoji": "🧠"
    }
}

# 模型-提示词推荐
MODEL_PROMPT_RECOMMENDATIONS = {
    "deepseek-chat": ["work_assistant.txt", "entertainment_assistant.txt"],
    "deepseek-coder": [],
    "deepseek-reasoner": ["study_assistant.txt", "health_assistant.txt"]
}