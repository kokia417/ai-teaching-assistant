# core/api_handler.py
import streamlit as st
import traceback
from config.settings import TIMEOUT


def stream_response(client, model, messages, placeholder):
    """
    流式获取API响应
    返回: (完整回复, 是否出错)
    """
    full_response = ""
    error_occurred = False

    try:
        stream = client.chat.completions.create(
            model=model,
            messages=messages,
            stream=True,
            timeout=TIMEOUT
        )

        for chunk in stream:
            if hasattr(chunk, 'error') and chunk.error:
                error_occurred = True
                st.error(f"❌ API 返回错误: {chunk.error}")
                break

            if chunk.choices and chunk.choices[0].delta.content:
                content = chunk.choices[0].delta.content
                full_response += content
                placeholder.markdown(full_response + "▌")

        return full_response, error_occurred

    except TimeoutError:
        st.error("❌ 请求超时，请稍后重试")
        return "", True
    except ConnectionError:
        st.error("❌ 网络连接错误，请检查网络设置")
        return "", True
    except Exception as e:
        st.error(f"❌ 出错了: {str(e)}")
        with st.expander("查看详细错误信息"):
            st.code(traceback.format_exc())
        return "", True