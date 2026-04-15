# launcher.py
import os
import sys
import subprocess
import socket


def find_free_port():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(('', 0))
        return s.getsockname()[1]


def main():
    if getattr(sys, 'frozen', False):
        base_path = sys._MEIPASS
    else:
        base_path = os.path.dirname(os.path.abspath(__file__))

    os.chdir(base_path)

    # 检查 dc.py 是否存在
    print(f"[INFO] 当前目录: {os.getcwd()}")
    print(f"[INFO] dc.py 存在: {os.path.exists('dc.py')}")

    if not os.path.exists('dc.py'):
        print("[ERROR] 找不到 dc.py！")
        input("按回车退出...")
        return

    port = find_free_port()

    print("=" * 50)
    print("   AI 教学助手 - 智学老师")
    print("=" * 50)
    print(f"[INFO] 启动端口: {port}")
    print(f"[INFO] 请手动打开浏览器: http://localhost:{port}")
    print("=" * 50)

    cmd = [
        sys.executable, '-m', 'streamlit', 'run',
        'dc.py',
        '--server.port', str(port),
        '--server.headless', 'true',
    ]

    # 捕获错误输出
    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode != 0:
        print(f"[ERROR] Streamlit 启动失败，错误码: {result.returncode}")
        print(f"[ERROR] 错误信息: {result.stderr}")
        input("按回车退出...")


if __name__ == '__main__':
    main()