@echo off
echo ========================================
echo AI 个人知识库 + 职场提效助手
echo ========================================
echo.
echo 正在检查Git...
git --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [错误] 未检测到Git！
    echo.
    echo 请先安装Git: https://git-scm.com/downloads
    echo 安装完成后，重新运行此脚本
    pause
    exit /b 1
)

echo [成功] Git已安装
echo.
echo 正在初始化Git仓库...
git init

echo.
echo ========================================
echo 下一步操作:
echo ========================================
echo 1. 配置您的Git信息：
echo    git config user.name "您的用户名"
echo    git config user.email "您的邮箱"
echo.
echo 2. 第一次提交：
echo    git add .
echo    git commit -m "Initial commit"
echo.
echo 3. 在GitHub创建仓库，然后：
echo    git remote add origin https://github.com/您的用户名/您的仓库名.git
echo    git branch -M main
echo    git push -u origin main
echo.
echo 详细步骤请查看 GITHUB_GUIDE.md
echo ========================================
pause