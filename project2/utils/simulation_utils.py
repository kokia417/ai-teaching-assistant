# utils/simulation_utils.py
import os
import re
from openai import OpenAI
from config.settings import API_KEY, BASE_URL, MODEL, OUTPUT_DIR

client = OpenAI(api_key=API_KEY, base_url=BASE_URL)


def get_pendulum_template():
    """完整可交互的单摆实验模板（备用）"""
    return '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <title>单摆周期实验 - 虚拟仿真</title>
    <style>
        * {
            box-sizing: border-box;
            user-select: none;
        }
        body {
            font-family: 'Microsoft YaHei', 'Segoe UI', Arial, sans-serif;
            max-width: 1000px;
            margin: 0 auto;
            padding: 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
        }
        .container {
            background: white;
            border-radius: 20px;
            padding: 25px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.2);
        }
        h1 {
            color: #333;
            text-align: center;
            margin-bottom: 5px;
        }
        .subtitle {
            text-align: center;
            color: #666;
            margin-bottom: 25px;
            border-bottom: 1px solid #eee;
            padding-bottom: 15px;
        }
        .control-panel {
            background: #f0f7ff;
            padding: 20px;
            border-radius: 15px;
            margin: 20px 0;
        }
        .control-group {
            margin: 15px 0;
            display: flex;
            align-items: center;
            flex-wrap: wrap;
            gap: 10px;
        }
        .control-group label {
            width: 110px;
            font-weight: bold;
            color: #2c3e50;
        }
        input[type="range"] {
            flex: 1;
            min-width: 200px;
            height: 5px;
            border-radius: 5px;
            background: #ddd;
        }
        .value-display {
            background: white;
            padding: 4px 12px;
            border-radius: 20px;
            font-family: monospace;
            font-size: 1.1em;
            min-width: 60px;
            text-align: center;
            border: 1px solid #ccc;
        }
        select {
            padding: 6px 12px;
            border-radius: 8px;
            border: 1px solid #ccc;
            background: white;
            cursor: pointer;
        }
        .canvas-container {
            text-align: center;
            margin: 20px 0;
        }
        canvas {
            background: #fff8f0;
            border-radius: 15px;
            box-shadow: 0 5px 20px rgba(0,0,0,0.1);
            border: 1px solid #e0e0e0;
        }
        .result {
            text-align: center;
            font-size: 1.2em;
            font-weight: bold;
            color: #2c3e50;
            margin: 15px 0;
            padding: 12px;
            background: #e8f4f8;
            border-radius: 10px;
        }
        .button-group {
            text-align: center;
            margin: 20px 0 10px;
        }
        button {
            padding: 10px 30px;
            margin: 0 10px;
            font-size: 1em;
            font-weight: bold;
            cursor: pointer;
            border: none;
            border-radius: 30px;
            transition: all 0.3s ease;
        }
        .start-btn {
            background: linear-gradient(135deg, #11998e, #38ef7d);
            color: white;
            box-shadow: 0 3px 10px rgba(0,0,0,0.2);
        }
        .start-btn:hover {
            transform: scale(1.02);
            box-shadow: 0 5px 15px rgba(0,0,0,0.3);
        }
        .reset-btn {
            background: linear-gradient(135deg, #ee5a5a, #f09819);
            color: white;
        }
        .reset-btn:hover {
            transform: scale(1.02);
        }
        .info {
            text-align: center;
            color: #888;
            margin-top: 20px;
            font-size: 0.85em;
        }
        @media (max-width: 600px) {
            .control-group { flex-direction: column; align-items: stretch; }
            .control-group label { width: auto; }
            canvas { width: 100%; height: auto; }
        }
    </style>
</head>
<body>
<div class="container">
    <h1>🔬 单摆周期实验</h1>
    <div class="subtitle">探索摆长、重力加速度与摆动周期的关系</div>

    <div class="control-panel">
        <div class="control-group">
            <label>📏 摆长 L：</label>
            <input type="range" id="length" min="0.3" max="2.0" step="0.01" value="1.0">
            <span id="lengthValue" class="value-display">1.00</span>
            <span>米</span>
        </div>
        <div class="control-group">
            <label>📐 摆角 θ：</label>
            <input type="range" id="angle" min="5" max="45" step="1" value="15">
            <span id="angleValue" class="value-display">15</span>
            <span>度</span>
        </div>
        <div class="control-group">
            <label>🌍 重力加速度 g：</label>
            <select id="gravity">
                <option value="9.8">🌍 地球 (9.8 m/s²)</option>
                <option value="1.62">🌙 月球 (1.62 m/s²)</option>
                <option value="3.71">🔴 火星 (3.71 m/s²)</option>
                <option value="24.79">🪐 木星 (24.79 m/s²)</option>
                <option value="9.8" selected>🌍 地球 (9.8 m/s²)</option>
            </select>
        </div>
    </div>

    <div class="canvas-container">
        <canvas id="pendulumCanvas" width="500" height="400" style="width:100%; height:auto; max-width:500px"></canvas>
    </div>

    <div class="result" id="result">
        📊 理论周期: -- 秒
    </div>

    <div class="button-group">
        <button id="startBtn" class="start-btn">▶ 开始实验</button>
        <button id="resetBtn" class="reset-btn">🔄 重置实验</button>
    </div>

    <div class="info">
        💡 周期公式：T = 2π √(L/g) &nbsp;&nbsp;|&nbsp;&nbsp;
        📖 单摆周期与摆长的平方根成正比，与重力加速度的平方根成反比
    </div>
</div>

<script>
    (function() {
        const canvas = document.getElementById('pendulumCanvas');
        const ctx = canvas.getContext('2d');
        const lengthSlider = document.getElementById('length');
        const lengthValue = document.getElementById('lengthValue');
        const angleSlider = document.getElementById('angle');
        const angleValue = document.getElementById('angleValue');
        const gravitySelect = document.getElementById('gravity');
        const resultDiv = document.getElementById('result');
        const startBtn = document.getElementById('startBtn');
        const resetBtn = document.getElementById('resetBtn');

        let L = 1.0;
        let theta0 = 15;
        let g = 9.8;
        let theta = theta0;
        let omega = 0;
        let lastTimestamp = 0;
        let animationId = null;
        let isRunning = false;

        const centerX = 250;
        const centerY = 80;
        const scale = 150;

        function updateDisplays() {
            lengthValue.textContent = L.toFixed(2);
            angleValue.textContent = Math.round(theta0);
            const period = 2 * Math.PI * Math.sqrt(L / g);
            resultDiv.innerHTML = `📊 理论周期: ${period.toFixed(3)} 秒 | 当前摆长: ${L.toFixed(2)}m | g = ${g.toFixed(2)} m/s²`;
        }

        function drawPendulum() {
            ctx.clearRect(0, 0, canvas.width, canvas.height);
            ctx.beginPath();
            ctx.moveTo(centerX - 60, centerY);
            ctx.lineTo(centerX + 60, centerY);
            ctx.lineWidth = 4;
            ctx.strokeStyle = '#8B6914';
            ctx.stroke();
            ctx.beginPath();
            ctx.arc(centerX, centerY, 6, 0, 2 * Math.PI);
            ctx.fillStyle = '#DAA520';
            ctx.fill();
            const rad = theta * Math.PI / 180;
            const bobX = centerX + L * scale * Math.sin(rad);
            const bobY = centerY + L * scale * Math.cos(rad);
            ctx.beginPath();
            ctx.moveTo(centerX, centerY);
            ctx.lineTo(bobX, bobY);
            ctx.strokeStyle = '#333';
            ctx.lineWidth = 2;
            ctx.stroke();
            ctx.beginPath();
            ctx.arc(bobX, bobY, 12, 0, 2 * Math.PI);
            ctx.fillStyle = '#e74c3c';
            ctx.fill();
            ctx.beginPath();
            ctx.arc(centerX, centerY, L * scale, 0, 2 * Math.PI);
            ctx.strokeStyle = '#ccc';
            ctx.setLineDash([5, 5]);
            ctx.stroke();
            ctx.setLineDash([]);
        }

        function updatePhysics(deltaTime) {
            if (!isRunning) return;
            const dt = Math.min(deltaTime / 1000, 0.033);
            const alpha = -(g / L) * Math.sin(theta * Math.PI / 180);
            omega += alpha * dt;
            theta += omega * dt;
            omega *= 0.998;
            if (Math.abs(theta) > 60) {
                theta = theta > 0 ? 60 : -60;
                omega = 0;
            }
        }

        function animate(timestamp) {
            if (!lastTimestamp) {
                lastTimestamp = timestamp;
                requestAnimationFrame(animate);
                return;
            }
            const deltaTime = timestamp - lastTimestamp;
            lastTimestamp = timestamp;
            if (isRunning) updatePhysics(deltaTime);
            drawPendulum();
            animationId = requestAnimationFrame(animate);
        }

        function startExperiment() {
            if (!isRunning) {
                isRunning = true;
                if (Math.abs(theta) < 0.5) theta = theta0;
            }
        }

        function resetExperiment() {
            isRunning = false;
            theta = theta0;
            omega = 0;
            drawPendulum();
        }

        lengthSlider.addEventListener('input', (e) => {
            L = parseFloat(e.target.value);
            lengthValue.textContent = L.toFixed(2);
            resetExperiment();
            updateDisplays();
        });

        angleSlider.addEventListener('input', (e) => {
            theta0 = parseFloat(e.target.value);
            angleValue.textContent = Math.round(theta0);
            theta = theta0;
            resetExperiment();
            updateDisplays();
        });

        gravitySelect.addEventListener('change', (e) => {
            g = parseFloat(e.target.value);
            resetExperiment();
            updateDisplays();
        });

        startBtn.addEventListener('click', startExperiment);
        resetBtn.addEventListener('click', resetExperiment);

        updateDisplays();
        drawPendulum();
        animationId = requestAnimationFrame(animate);

        window.addEventListener('beforeunload', () => {
            if (animationId) cancelAnimationFrame(animationId);
        });
    })();
</script>
</body>
</html>'''


def _generate_ohm_template():
    """欧姆定律实验模板"""
    return '''<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>欧姆定律实验 - 虚拟仿真</title>
    <style>
        body { font-family: 'Microsoft YaHei', Arial, sans-serif; max-width: 800px; margin: 0 auto; padding: 20px; background: #f0f7ff; }
        .container { background: white; border-radius: 15px; padding: 25px; box-shadow: 0 5px 20px rgba(0,0,0,0.1); }
        h1 { text-align: center; color: #2c3e50; }
        .circuit { text-align: center; margin: 20px 0; font-size: 48px; }
        .control-group { margin: 15px 0; display: flex; align-items: center; gap: 15px; flex-wrap: wrap; }
        .control-group label { width: 80px; font-weight: bold; }
        input[type="range"] { flex: 1; min-width: 200px; }
        .value-display { background: #e8f4f8; padding: 5px 15px; border-radius: 20px; font-family: monospace; font-weight: bold; }
        .result { text-align: center; font-size: 1.3em; font-weight: bold; color: #e74c3c; margin: 20px 0; padding: 15px; background: #fef9e7; border-radius: 10px; }
        button { padding: 10px 25px; margin: 5px; cursor: pointer; background: #3498db; color: white; border: none; border-radius: 25px; }
        button.reset { background: #e74c3c; }
        .info { text-align: center; color: #888; margin-top: 20px; }
    </style>
</head>
<body>
<div class="container">
    <h1>⚡ 欧姆定律实验</h1>
    <p style="text-align:center">U = I × R</p>
    <div class="circuit">🔋 ─── [R] ─── 🔌</div>
    <div class="control-group"><label>电压 U：</label><input type="range" id="voltage" min="0" max="12" step="0.1" value="5"><span id="voltageValue" class="value-display">5.0</span> V</div>
    <div class="control-group"><label>电阻 R：</label><input type="range" id="resistance" min="100" max="1000" step="10" value="500"><span id="resistanceValue" class="value-display">500</span> Ω</div>
    <div class="result" id="result">电流 I = 0.010 A</div>
    <div style="text-align:center"><button id="resetBtn" class="reset">重置默认值</button></div>
    <div class="info">💡 欧姆定律：电流 = 电压 ÷ 电阻</div>
</div>
<script>
    const voltageSlider = document.getElementById('voltage');
    const resistanceSlider = document.getElementById('resistance');
    const voltageValue = document.getElementById('voltageValue');
    const resistanceValue = document.getElementById('resistanceValue');
    const resultDiv = document.getElementById('result');
    const resetBtn = document.getElementById('resetBtn');
    function updateResult() { const U = parseFloat(voltageSlider.value); const R = parseFloat(resistanceSlider.value); const I = U / (R / 1000); resultDiv.innerHTML = `电流 I = ${I.toFixed(3)} A (${(I*1000).toFixed(1)} mA)`; }
    voltageSlider.addEventListener('input', () => { voltageValue.textContent = voltageSlider.value; updateResult(); });
    resistanceSlider.addEventListener('input', () => { resistanceValue.textContent = resistanceSlider.value; updateResult(); });
    resetBtn.addEventListener('click', () => { voltageSlider.value = 5; resistanceSlider.value = 500; voltageValue.textContent = 5; resistanceValue.textContent = 500; updateResult(); });
    updateResult();
</script>
</body>
</html>'''


def _generate_projectile_template():
    """抛体运动仿真模板"""
    return '''<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>抛体运动仿真 - 虚拟仿真</title>
    <style>
        body { font-family: 'Microsoft YaHei', Arial, sans-serif; max-width: 900px; margin: 0 auto; padding: 20px; background: #e8f4f8; }
        .container { background: white; border-radius: 15px; padding: 20px; box-shadow: 0 5px 20px rgba(0,0,0,0.1); }
        h1 { text-align: center; color: #2c3e50; }
        canvas { display: block; margin: 20px auto; background: linear-gradient(180deg, #87CEEB 0%, #87CEEB 70%, #90EE90 70%); border-radius: 10px; }
        .control-panel { background: #f5f5f5; padding: 15px; border-radius: 10px; margin: 15px 0; }
        .control-group { margin: 10px 0; display: flex; align-items: center; gap: 15px; flex-wrap: wrap; }
        .control-group label { width: 70px; font-weight: bold; }
        input[type="range"] { flex: 1; min-width: 150px; }
        .value-display { background: white; padding: 3px 12px; border-radius: 15px; min-width: 60px; text-align: center; }
        .result { text-align: center; font-size: 1.1em; font-weight: bold; color: #2c3e50; margin: 15px 0; }
        button { padding: 8px 20px; margin: 5px; cursor: pointer; background: #27ae60; color: white; border: none; border-radius: 20px; }
        button.reset { background: #e74c3c; }
    </style>
</head>
<body>
<div class="container">
    <h1>🎯 抛体运动仿真</h1>
    <div class="control-panel">
        <div class="control-group"><label>初速度 v₀：</label><input type="range" id="velocity" min="10" max="50" step="1" value="25"><span id="velocityValue" class="value-display">25</span> m/s</div>
        <div class="control-group"><label>发射角度 θ：</label><input type="range" id="angle" min="0" max="90" step="1" value="45"><span id="angleValue" class="value-display">45</span> 度</div>
        <div class="control-group"><label>重力加速度 g：</label><select id="gravity"><option value="9.8">地球 (9.8 m/s²)</option><option value="1.62">月球 (1.62 m/s²)</option></select></div>
    </div>
    <canvas id="projectileCanvas" width="700" height="400"></canvas>
    <div class="result" id="result">射程: -- m | 飞行时间: -- s | 最大高度: -- m</div>
    <div style="text-align:center"><button id="launchBtn">🚀 发射</button><button id="resetBtn" class="reset">🔄 重置</button></div>
</div>
<script>
    const canvas = document.getElementById('projectileCanvas');
    const ctx = canvas.getContext('2d');
    const velocitySlider = document.getElementById('velocity');
    const angleSlider = document.getElementById('angle');
    const gravitySelect = document.getElementById('gravity');
    const velocityValue = document.getElementById('velocityValue');
    const angleValue = document.getElementById('angleValue');
    const resultDiv = document.getElementById('result');
    const launchBtn = document.getElementById('launchBtn');
    const resetBtn = document.getElementById('resetBtn');
    let v0 = 25, angle = 45, g = 9.8, points = [], maxX = 0, animating = false, animFrame = null;
    function updateValues() { v0 = parseFloat(velocitySlider.value); angle = parseFloat(angleSlider.value); g = parseFloat(gravitySelect.value); velocityValue.textContent = v0; angleValue.textContent = angle; }
    function calculateTrajectory() {
        const rad = angle * Math.PI / 180, vx = v0 * Math.cos(rad), vy = v0 * Math.sin(rad);
        const timeOfFlight = (2 * vy) / g, range = vx * timeOfFlight, maxHeight = (vy * vy) / (2 * g);
        resultDiv.innerHTML = `射程: ${range.toFixed(1)} m | 飞行时间: ${timeOfFlight.toFixed(2)} s | 最大高度: ${maxHeight.toFixed(1)} m`;
        points = []; maxX = 0;
        for (let t = 0; t <= timeOfFlight; t += 0.05) { const x = vx * t, y = vy * t - 0.5 * g * t * t; if (y >= 0) { points.push({x, y}); if (x > maxX) maxX = x; } }
        return {range, timeOfFlight, maxHeight};
    }
    function drawTrajectory() {
        ctx.clearRect(0, 0, canvas.width, canvas.height);
        ctx.fillStyle = '#90EE90'; ctx.fillRect(0, canvas.height - 50, canvas.width, 50);
        ctx.fillStyle = '#8B4513'; ctx.fillRect(0, canvas.height - 52, canvas.width, 2);
        const scaleX = canvas.width / maxX, scaleY = 200;
        if (points.length === 0) return;
        ctx.beginPath(); ctx.moveTo(points[0].x * scaleX, canvas.height - 50 - points[0].y * scaleY);
        for (let i = 1; i < points.length; i++) ctx.lineTo(points[i].x * scaleX, canvas.height - 50 - points[i].y * scaleY);
        ctx.strokeStyle = '#e74c3c'; ctx.lineWidth = 3; ctx.stroke();
        const lastPoint = points[points.length - 1];
        ctx.beginPath(); ctx.arc(lastPoint.x * scaleX, canvas.height - 50 - lastPoint.y * scaleY, 6, 0, 2 * Math.PI); ctx.fillStyle = '#f39c12'; ctx.fill();
    }
    function animate() { if (!animating) return; drawTrajectory(); animFrame = requestAnimationFrame(animate); }
    function launch() { if (animFrame) cancelAnimationFrame(animFrame); updateValues(); calculateTrajectory(); animating = true; animate(); setTimeout(() => { animating = false; }, 500); }
    function reset() { if (animFrame) cancelAnimationFrame(animFrame); velocitySlider.value = 25; angleSlider.value = 45; gravitySelect.value = 9.8; updateValues(); calculateTrajectory(); drawTrajectory(); }
    velocitySlider.addEventListener('input', () => { updateValues(); calculateTrajectory(); drawTrajectory(); });
    angleSlider.addEventListener('input', () => { updateValues(); calculateTrajectory(); drawTrajectory(); });
    gravitySelect.addEventListener('change', () => { updateValues(); calculateTrajectory(); drawTrajectory(); });
    launchBtn.addEventListener('click', launch); resetBtn.addEventListener('click', reset);
    updateValues(); calculateTrajectory(); drawTrajectory();
</script>
</body>
</html>'''


def generate_simulation(experiment_name, experiment_type="physics", progress_callback=None):
    """
    生成虚拟仿真实验HTML代码，支持进度回调

    Args:
        experiment_name: 实验名称
        experiment_type: 实验类型 (physics/chemistry/math/cs)
        progress_callback: 进度回调函数 callback(percent, message)

    Returns:
        完整的HTML代码字符串
    """
    if progress_callback:
        progress_callback(5, f"正在准备{experiment_name}实验...")

    # 预设实验模板映射（保证演示效果）
    preset_templates = {
        "单摆周期实验": get_pendulum_template,
        "欧姆定律实验": _generate_ohm_template,
        "抛体运动仿真": _generate_projectile_template,
        "自由落体实验": _generate_projectile_template,
    }

    # 如果是预设实验，直接返回模板
    for key, template_func in preset_templates.items():
        if key in experiment_name:
            if progress_callback:
                progress_callback(100, f"正在加载{key}模板...")
            return template_func() if callable(template_func) else template_func

    if progress_callback:
        progress_callback(15, "正在构建AI提示词...")

    # 构建提示词
    prompt = f"""
你是一位专业的Web前端开发者，擅长创建交互式教学仿真实验。

请为以下实验生成一个**完整可交互**的HTML文件。

**实验名称**：{experiment_name}
**实验类型**：{experiment_type}

**严格要求**：
1. 必须包含完整的HTML、CSS和JavaScript代码
2. 必须实现以下交互功能：
   - 使用 `<input type="range">` 滑块调节参数
   - 滑块必须绑定 `oninput` 或 `addEventListener` 事件
   - 参数变化时，实时更新显示数值
   - 必须包含Canvas绘图，实时显示实验图像
3. 必须实现【开始实验】和【重置实验】按钮
4. 所有JavaScript代码必须在 `<script>` 标签中完整实现
5. 不能有任何占位符或伪代码，必须是可直接运行的代码

请直接输出完整的HTML代码，不要额外解释。
"""

    try:
        if progress_callback:
            progress_callback(40, "正在调用AI生成仿真实验...")

        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=5000
        )

        if progress_callback:
            progress_callback(75, "正在整理实验代码...")

        html_content = response.choices[0].message.content

        # 提取HTML代码（如果被包裹在代码块中）
        if "```html" in html_content:
            html_content = html_content.split("```html")[1].split("```")[0]
        elif "```" in html_content:
            html_content = html_content.split("```")[1].split("```")[0]

        # 检查是否包含必要元素
        if 'input type="range"' not in html_content or '<script' not in html_content:
            if progress_callback:
                progress_callback(100, "代码不完整，使用备用模板...")
            return get_pendulum_template()

        if progress_callback:
            progress_callback(100, "仿真实验生成完成！")

        return html_content.strip()

    except Exception as e:
        print(f"AI生成失败，使用模板: {e}")
        if progress_callback:
            progress_callback(100, "使用备用模板...")
        return get_pendulum_template()


def save_simulation(html_content, experiment_name):
    """保存仿真实验为HTML文件"""
    safe_name = experiment_name.replace('/', '_').replace('\\', '_').replace(':', '_').replace('?', '_')
    filename = f"仿真实验_{safe_name}.html"
    filepath = os.path.join(OUTPUT_DIR, filename)
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(html_content)
    return filepath