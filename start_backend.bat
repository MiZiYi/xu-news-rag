@echo off
echo 启动AI知识库系统后端服务...
echo.

cd backend

echo 检查虚拟环境...
if not exist "venv" (
    echo 创建虚拟环境...
    python -m venv venv
)

echo 激活虚拟环境...
call venv\Scripts\activate

echo 安装依赖...
pip install -r requirements.txt

echo 启动后端服务...
python app_sqlite.py

pause 