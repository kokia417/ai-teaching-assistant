# core/client.py
import streamlit as st
from openai import OpenAI
from config.settings import API_KEY, BASE_URL, TIMEOUT, MAX_RETRIES
import requests
import json


@st.cache_resource
def get_client():
    """初始化OpenAI客户端（使用缓存避免重复创建）"""
    try:
        client = OpenAI(
            api_key=API_KEY,
            base_url=BASE_URL,
            timeout=TIMEOUT,
            max_retries=MAX_RETRIES
        )
        return client
    except Exception as e:
        st.error(f"❌ OpenAI 客户端初始化失败: {str(e)}")
        return None


def check_api_connection(client):
    """检查API连接状态"""
    try:
        test_stream = client.chat.completions.create(
            model="deepseek-chat",
            messages=[{"role": "user", "content": "test"}],
            stream=True,
            max_tokens=1
        )
        next(test_stream)
        return True, "API连接正常"
    except Exception as e:
        return False, str(e)


# ==================== 智能体相关函数（简化版，不依赖 LangChain） ====================
TAVILY_API_KEY = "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"


def search_web(query):
    """使用 Tavily API 搜索网络"""
    try:
        url = "https://api.tavily.com/search"
        payload = {
            "api_key": TAVILY_API_KEY,
            "query": query,
            "search_depth": "basic",
            "include_answer": True,
            "max_results": 5
        }
        headers = {
            "Content-Type": "application/json"
        }

        response = requests.post(url, json=payload, headers=headers, timeout=30)

        if response.status_code == 200:
            data = response.json()
            results = []

            # 获取 AI 摘要答案
            if data.get('answer'):
                results.append(f"📝 **AI 摘要**：\n{data['answer']}\n")

            # 获取搜索结果详情
            if data.get('results'):
                results.append("📚 **详细信息来源**：\n")
                for i, item in enumerate(data['results'][:5], 1):
                    title = item.get('title', '无标题')
                    url = item.get('url', '')
                    content = item.get('content', '')[:500]
                    results.append(f"{i}. **{title}**\n   🔗 {url}\n   📄 {content}...\n")

            return "\n".join(results) if results else "未找到相关信息"
        else:
            return f"搜索失败: {response.status_code}"
    except requests.exceptions.Timeout:
        return "搜索超时，请稍后重试"
    except Exception as e:
        return f"搜索出错: {str(e)}"


def get_agent_response(user_query):
    """使用搜索增强的智能体回复"""
    try:
        # 第一步：搜索网络
        search_results = search_web(user_query)

        if "搜索失败" in search_results or "搜索出错" in search_results:
            return f"🔍 搜索出现问题：{search_results}\n\n请检查网络连接或稍后重试。"

        # 第二步：使用 DeepSeek 生成回答
        client = get_client()

        system_prompt = """你是一位专业的AI教学助手，名叫"智学老师"。你的任务是帮助学生查找和整理网络信息。

请根据搜索结果回答用户的问题。要求：
1. 基于搜索结果回答，不要编造信息
2. 回答要清晰、有条理，分点列出
3. 引用信息来源（网址）
4. 用中文回答
5. 如果搜索结果不充分，诚实告知用户"""

        user_prompt = f"""用户问题：{user_query}

搜索结果：
{search_results}

请根据以上搜索结果回答用户的问题。"""

        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.7,
            max_tokens=1500
        )

        return response.choices[0].message.content

    except Exception as e:
        return f"❌ 智能体调用失败: {str(e)}"