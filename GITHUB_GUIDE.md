# GitHub上传指南

## 第一步：安装Git

1. 访问 https://git-scm.com/downloads
2. 下载并安装Git（Windows版）
3. 安装完成后，重启终端或命令提示符
4. 验证安装：`git --version`

## 第二步：初始化Git仓库

在项目根目录（d:/2/1/）执行：

```bash
# 初始化Git仓库
git init

# 配置用户信息（如果是第一次使用Git）
git config user.name "您的GitHub用户名"
git config user.email "您的GitHub邮箱"

# 添加所有文件
git add .

# 第一次提交
git commit -m "Initial commit: AI Personal Knowledge Base + Workplace Assistant"
```

## 第三步：创建GitHub仓库

1. 访问 https://github.com/new
2. 填写仓库名称（例如：ai-workplace-assistant）
3. 选择Public或Private
4. **不要**勾选"Initialize this repository with..."
5. 点击 "Create repository"

## 第四步：推送到GitHub

在项目根目录执行：

```bash
# 添加远程仓库（请替换为您的实际用户名和仓库名）
git remote add origin https://github.com/您的用户名/您的仓库名.git

# 推送代码到GitHub
git branch -M main
git push -u origin main
```

## 第五步：后续更新

每次修改代码后，执行：

```bash
# 查看修改
git status

# 添加修改
git add .

# 提交
git commit -m "描述您的修改"

# 推送
git push
```

## 常用Git命令

```bash
# 查看状态
git status

# 查看修改
git diff

# 查看提交历史
git log

# 分支管理
git branch
git checkout -b feature-branch
git checkout main
git merge feature-branch
```

## 遇到问题？

- GitHub帮助：https://help.github.com
- Git教程：https://git-scm.com/docs/gittutorial