# pyStudy

Python 学习网站 MVP 实现，按产品方案拆分为：

- `/backend` FastAPI API（认证、课程、判题、项目、社区、进度统计）
- `/frontend` Next.js 前端页面与组件
- `/database` 数据库结构与初始化 SQL
- `/docs` 技术说明文档

## 本地运行（后端）

```bash
cd /tmp/workspace/weshell92/pyStudy/backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```
