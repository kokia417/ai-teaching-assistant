# utils/report_utils.py
import os
import re
import json
import sys
import matplotlib.pyplot as plt
import numpy as np
from openai import OpenAI
import pypandoc
import subprocess

# 导入配置
from config.settings import API_KEY, BASE_URL, MODEL, OUTPUT_DIR

# 图表输出目录
PLOTS_DIR = os.path.join(OUTPUT_DIR, 'plots')
os.makedirs(PLOTS_DIR, exist_ok=True)

# 初始化客户端
client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

def generate_markdown(task_description):
    """
    调用 AI 生成 Markdown 格式的实验报告
    """
    prompt = f"""
你是一位专业的实验报告撰写助手。请根据以下任务要求，生成一份结构清晰、内容完整的 Markdown 格式实验报告。

任务描述：
{task_description}

要求：
1. 报告应包含：实验目的、实验原理、实验步骤、数据记录、结果分析与讨论。
2. 如果涉及数据，请以 Markdown 表格形式呈现。
3. 如果需要绘制图表，请用如下格式指定数据：
   ```plot
   title: 散点图与回归线
   x_data: [1,2,3,4,5]
   y_data: [2.3, 2.8, 3.2, 3.9, 4.5]
   regression: true
   xlabel: X轴标签
   ylabel: Y轴标签
程序会自动根据这些数据生成图表并插入。
4. 请直接输出 Markdown 文本，无需额外解释。
"""
    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7,
        max_tokens=2000
    )
    return response.choices[0].message.content


def replace_plot_blocks_with_images(md_text):
    """
    将 Markdown 中的绘图块替换为 Markdown 图片引用
    """
    if not md_text:
        return ""

    pattern = r'```plot\n(.*?)\n```'

    def replacer(match):
        block = match.group(1)
        params = {}

        for line in block.strip().split('\n'):
            if ':' in line:
                key, val = line.split(':', 1)
                key = key.strip()
                val = val.strip()
                if key in ['x_data', 'y_data']:
                    try:
                        val = json.loads(val)
                    except:
                        val = [float(x.strip()) for x in val.strip('[]').split(',')]
                elif key == 'regression':
                    val = val.lower() == 'true'
                params[key] = val

        if not params.get('x_data') or not params.get('y_data'):
            return match.group(0)

        img_count = len(re.findall(r'!\[.*?\]', md_text[:match.start()])) + 1
        img_filename = f"plot_{img_count}.png"
        img_path = os.path.join(PLOTS_DIR, img_filename)

        # 绘制图表
        plt.figure(figsize=(8, 6))
        x = params['x_data']
        y = params['y_data']

        plt.scatter(x, y, color='blue', label='数据点', s=50)

        if params.get('regression', False):
            coefficients = np.polyfit(x, y, 1)
            poly = np.poly1d(coefficients)
            x_fit = np.linspace(min(x), max(x), 100)
            y_fit = poly(x_fit)
            plt.plot(x_fit, y_fit, color='red', linewidth=2,
                     label=f'回归线: y={coefficients[0]:.2f}x+{coefficients[1]:.2f}')

        plt.xlabel(params.get('xlabel', 'X轴'), fontsize=12)
        plt.ylabel(params.get('ylabel', 'Y轴'), fontsize=12)
        plt.title(params.get('title', '数据图表'), fontsize=14, fontweight='bold')
        plt.legend()
        plt.grid(True, alpha=0.3)

        plt.savefig(img_path, dpi=150, bbox_inches='tight')
        plt.close()

        # 使用正斜杠
        img_path_posix = img_path.replace('\\', '/')
        return f"![{params.get('title', '图表')}]({img_path_posix})"

    # 即使没有找到绘图块，也要返回原内容
    result = re.sub(pattern, replacer, md_text, flags=re.DOTALL)
    return result if result else md_text  # 如果替换后为空，返回原内容


def markdown_to_pdf(md_text, output_pdf_path):
    """
    使用 pandoc 将 Markdown 文本转换为 PDF
    """
    # 保存临时 Markdown 文件
    temp_md = os.path.join(OUTPUT_DIR, 'temp_report.md')
    with open(temp_md, 'w', encoding='utf-8') as f:
        f.write(md_text)

    try:
        import subprocess

        # 获取绝对路径
        temp_md_abs = os.path.abspath(temp_md)
        output_abs = os.path.abspath(output_pdf_path)

        # 简单命令，不使用 capture_output 避免索引问题
        cmd = ['pandoc', temp_md_abs, '-o', output_abs, '--pdf-engine=xelatex']

        # 直接运行，不捕获输出
        result = subprocess.run(cmd)

        if result.returncode != 0:
            # 如果失败，尝试不使用 xelatex
            cmd2 = ['pandoc', temp_md_abs, '-o', output_abs]
            result2 = subprocess.run(cmd2)
            if result2.returncode != 0:
                raise Exception(f"Pandoc 返回码: {result2.returncode}")

        # 检查 PDF 是否生成
        if os.path.exists(output_pdf_path) and os.path.getsize(output_pdf_path) > 0:
            return output_pdf_path
        else:
            raise Exception("PDF 文件生成失败或为空")

    except FileNotFoundError:
        raise Exception("未找到 pandoc 命令，请先安装 pandoc")
    except Exception as e:
        raise Exception(f"PDF 转换失败: {str(e)}")


def generate_report(task_description, progress_callback=None):
    """
    一键生成实验报告，支持进度回调
    """
    if progress_callback:
        progress_callback(5, "正在分析实验任务...")

    # 生成 Markdown
    md_content = generate_markdown(task_description)

    if progress_callback:
        progress_callback(40, "正在生成实验数据图表...")

    # 处理图表
    md_with_images = replace_plot_blocks_with_images(md_content)

    if progress_callback:
        progress_callback(70, "正在生成实验报告...")

    # 保存 Markdown 文件
    md_path = os.path.join(OUTPUT_DIR, '实验报告.md')
    with open(md_path, 'w', encoding='utf-8') as f:
        f.write(md_with_images)

    if progress_callback:
        progress_callback(100, "报告生成完成！")

    return md_path