# utils/courseware_utils.py
import os
from openai import OpenAI
from config.settings import API_KEY, BASE_URL, MODEL, OUTPUT_DIR

client = OpenAI(api_key=API_KEY, base_url=BASE_URL)


def generate_courseware(topic, duration=2, difficulty="入门", target_audience="大学生", progress_callback=None):
    """生成教学课件（Markdown格式），支持进度回调"""

    if progress_callback:
        progress_callback(10, "正在准备课件模板...")

    prompt = f"""
你是一位专业的课程设计师，擅长将复杂知识转化为结构清晰的教学课件。

请为以下主题生成一份完整的教学课件：

**课程主题**：{topic}
**课时**：{duration}课时（每课时45分钟）
**难度**：{difficulty}
**目标受众**：{target_audience}

请按照以下格式输出Markdown课件：

# 【{topic}】教学课件

## 一、教学目标
### 知识目标
- ...
### 能力目标
- ...
### 素养目标
- ...

## 二、教学重点与难点
- **教学重点**：...
- **教学难点**：...

## 三、教学过程

### 第1课时

#### 3.1 课堂导入（5分钟）
...

#### 3.2 新知讲授（30分钟）
**知识点1：**
- 讲解内容：...
- 案例分析：...
- 互动问题：...

**知识点2：**
- 讲解内容：...
- 案例分析：...
- 互动问题：...

#### 3.3 课堂练习（8分钟）
1. ...
2. ...

#### 3.4 小结（2分钟）
...

### 第2课时

#### 3.5 复习导入（5分钟）
...

#### 3.6 深入学习（30分钟）
...

#### 3.7 综合练习（8分钟）
...

#### 3.8 总结与作业（2分钟）
- 课堂总结：...
- 课后作业：...

## 四、教学资源
- 推荐视频：...
- 推荐阅读：...
- 在线工具：...

## 输出要求
- 内容通俗易懂，结合实际案例
- 包含互动问题，引导学生思考
- 语言风格亲切自然
"""

    if progress_callback:
        progress_callback(30, "正在调用AI生成课件...")

    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7,
        max_tokens=3000
    )

    if progress_callback:
        progress_callback(80, "正在整理课件内容...")

    result = response.choices[0].message.content

    if progress_callback:
        progress_callback(100, "课件生成完成！")

    return result


def save_courseware(content, topic, as_pdf=False):
    """保存课件（仅 Markdown）"""
    safe_topic = topic.replace('/', '_').replace('\\', '_').replace(':', '_').replace('?', '_')
    filename = f"课件_{safe_topic}.md"
    filepath = os.path.join(OUTPUT_DIR, filename)
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    return filepath