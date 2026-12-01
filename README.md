# 我的第一个 Web 工具

## 解决什么问题
这是一个基于 FastAPI 的简单 Web 应用，用来演示如何把一个 Python 项目部署到公网，让别人通过链接就能访问。

## 在线访问
http://43.143.12.6:8000

## 怎么跑
1. 克隆仓库：`git clone https://github.com/MingYuanCC/my-first-repo.git`
2. 进入目录：`cd my-first-repo`
3. 创建虚拟环境：`python3 -m venv .venv`
4. 安装依赖：`.venv/bin/pip install -r requirements.txt`
5. 启动服务：`nohup .venv/bin/uvicorn main:app --host 0.0.0.0 --port 8000 &`

## 截图
（浏览器打开上面的链接，截图后发给我，我帮你放到这里）

## API 接口

- `/upload`：上传文档，自动重建索引
- `/search`：输入问题，返回最相关的 3 个文档片段（纯检索）
- `/ask`：输入问题，返回基于文档的答案和出处（RAG 问答）

## 验收

见 `acceptance.md`，20 道题覆盖直接查找、跨段综合、文档里没有三类。
