# Python 学习网站 MVP 技术说明

## 目录结构
- `/backend`：FastAPI 后端 API
- `/frontend`：Next.js 前端页面与组件
- `/database`：数据库建表初始化脚本
- `/docs`：技术文档

## 后端功能
- 用户认证：注册、登录、Token 鉴权
- 课程学习：课程创建、选课、进度更新
- 练习判题：题目录入、代码运行、自动判题、错题记录
- 项目实战：项目创建、项目提交
- 社区互动：发帖、评论、帖子列表
- 数据统计：个人学习看板与路径推荐

## 在线代码执行安全边界
- 使用 `python -I -S -c` 运行代码
- 子进程超时限制为 2 秒
- POSIX 环境启用 CPU/内存资源限制

## 启动方式
```bash
cd /tmp/workspace/weshell92/pyStudy/backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```
