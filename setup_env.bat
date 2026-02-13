@echo off
chcp 65001 >nul
echo ======================================================================
echo Polymarket做市商 - 虚拟环境设置
echo ======================================================================
echo.

REM 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到Python，请先安装Python 3.9或更高版本
    echo 下载地址: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [1/4] 检测到Python版本:
python --version
echo.

REM 创建虚拟环境
echo [2/4] 创建虚拟环境...
if exist venv (
    echo 虚拟环境已存在，跳过创建
) else (
    python -m venv venv
    if errorlevel 1 (
        echo [错误] 创建虚拟环境失败
        pause
        exit /b 1
    )
    echo 虚拟环境创建成功！
)
echo.

REM 激活虚拟环境并安装依赖
echo [3/4] 激活虚拟环境并安装依赖...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo [错误] 激活虚拟环境失败
    pause
    exit /b 1
)

echo 正在升级pip...
python -m pip install --upgrade pip -i https://pypi.tuna.tsinghua.edu.cn/simple

echo.
echo 正在安装依赖包（使用清华大学镜像加速）...
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
if errorlevel 1 (
    echo [警告] 部分包安装失败，尝试使用默认源...
    pip install -r requirements.txt
)

echo.
echo [4/4] 验证安装...
python -c "import web3; import yaml; import dotenv; print('核心依赖检查通过！')"
if errorlevel 1 (
    echo [警告] 某些依赖可能未正确安装
)

echo.
echo ======================================================================
echo 安装完成！
echo ======================================================================
echo.
echo 虚拟环境已创建在: venv\
echo.
echo 下次使用前请激活虚拟环境:
echo   venv\Scripts\activate
echo.
echo 快速开始:
echo   1. 运行演示: python demo.py
echo   2. 检查余额: python scripts\check_balance.py
echo   3. 估算资金: python scripts\estimate_capital.py
echo.
pause
