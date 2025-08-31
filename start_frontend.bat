@echo off
echo 启动AI知识库系统前端服务...
echo.

cd frontend

echo 安装依赖...
npm install

echo 启动前端服务...
npm run serve

pause 