@echo off
chcp 65001 >nul
echo 正在关闭 Trae CN...
taskkill /F /IM "Trae CN.exe" >nul 2>&1
timeout /t 2 /nobreak >nul
echo 带调试端口 9224 启动...
start "" "C:\Users\SKDD.I5-14600KF-SKDD\AppData\Local\Programs\Trae CN\Trae CN.exe" --remote-debugging-port=9224
timeout /t 6 /nobreak >nul
echo.
echo 检查端口 9224...
"C:\Users\SKDD.I5-14600KF-SKDD\.workbuddy\binaries\python\versions\3.13.12\python.exe" -c "import urllib.request,json;op=urllib.request.build_opener(urllib.request.ProxyHandler({}));print(json.loads(op.open('http://127.0.0.1:9224/json/version',timeout=6).read())['Browser'])"
echo.
echo 好了，回到对话里说一声即可。
pause
