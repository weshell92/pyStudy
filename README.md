# Python 学习网站（从菜鸟到牛人）完整产品方案

## 1. 完整产品方案

### 1.1 网站定位与目标用户
- **定位**：以“路线驱动 + 练习驱动 + 项目驱动”为核心的一站式 Python 成长平台。
- **目标用户分层**：
  - 菜鸟（0 基础）
  - 初学者（学过语法但不会应用）
  - 进阶者（可写脚本，想走方向）
  - 牛人（工程化、架构、性能、开源）

### 1.2 核心价值主张
1. 学什么：分层路径与阶段目标清晰
2. 怎么练：每课练习 + 自动判题 + 错题复盘
3. 怎么做：每阶段项目实战交付
4. 怎么进阶：方向化路线（Web/数据/AI/爬虫/自动化/测试）
5. 怎么变现：课程体系 + 会员体系 + 训练营转化

### 1.3 功能模块划分
- 学习路径中心
- 课程中心（图文/视频/交互式代码）
- 在线编程与判题中心
- 项目实战中心
- 社区问答中心
- 面试与就业中心
- 用户成长中心（积分、勋章、学习报告）
- 运营与内容后台（CMS、数据看板、营销）

### 1.4 用户体验流程
1. 注册/测评（判断基础水平）
2. 推荐个性化学习路径
3. 学习课程 + 即时练习
4. 判题反馈 + 错题本沉淀
5. 阶段项目通关
6. 社区讨论与答疑
7. 进阶方向分流与就业导向

### 1.5 商业模式
- 免费引流：基础课 + 每日一题 + 社区
- 付费会员：完整路径课程 + 项目模板 + 阶段测评
- 训练营：带班辅导、作业批改、就业支持
- 企业合作：企业内训、岗位训练营、招聘合作
- 增值服务：1v1 咨询、简历优化、模拟面试

---

## 2. 网站功能结构图

### 2.1 整体功能架构（Mermaid）
```mermaid
flowchart TD
    A[Python 学习网站] --> B[学习系统]
    A --> C[练习判题系统]
    A --> D[项目实战系统]
    A --> E[社区系统]
    A --> F[用户中心]
    A --> G[运营后台]

    B --> B1[学习路径]
    B --> B2[课程内容]
    B --> B3[阶段测评]

    C --> C1[在线编辑器]
    C --> C2[自动判题]
    C --> C3[错题本]

    D --> D1[项目任务流]
    D --> D2[项目模板]
    D --> D3[作品集]

    E --> E1[问答]
    E --> E2[经验贴]
    E --> E3[代码点评]

    F --> F1[学习进度]
    F --> F2[积分勋章]
    F --> F3[会员中心]

    G --> G1[课程管理]
    G --> G2[用户运营]
    G --> G3[数据分析]
```

### 2.2 用户旅程流程图（Mermaid）
```mermaid
flowchart LR
    U[访问首页] --> R[注册/登录]
    R --> T[能力测评]
    T --> P[推荐学习路径]
    P --> L[课程学习]
    L --> X[练习判题]
    X --> W{是否通过}
    W -- 否 --> E[错题复盘]
    E --> L
    W -- 是 --> J[阶段项目]
    J --> C[社区展示/答疑]
    C --> N[下一阶段路径]
```

---

## 3. 从 0 到 1 的页面原型规划

### 3.1 首页
- 顶部：品牌、导航、注册入口
- 首屏：价值主张 + “立即测评”CTA
- 中部：学习路径卡片（零基础/就业/方向）
- 热门内容：课程、项目、题目
- 社会证明：学员成果、评价、就业数据
- 底部：FAQ、商务合作、版权信息

### 3.2 核心功能页面
1. **学习路径页**：阶段地图、完成率、下一步推荐
2. **课程详情页**：章节、目标、先修要求、练习入口
3. **学习播放页**：内容区、代码区、笔记区、提问区
4. **题库页**：分类、难度、标签、提交记录
5. **判题结果页**：结果状态、测试点、性能、优化建议
6. **项目页**：需求拆解、任务清单、验收标准、作品提交
7. **社区页**：问答流、热门标签、精选讨论

### 3.3 用户中心页面
- 学习数据总览（时长、完成率、连续打卡）
- 错题本与薄弱点雷达图
- 我的课程/项目/收藏
- 会员权益与续费
- 订单与发票

### 3.4 页面信息架构（IA）
```text
首页
├─ 学习路径
│  ├─ 零基础路线
│  ├─ 进阶路线
│  └─ 方向路线
├─ 课程中心
│  ├─ 课程详情
│  └─ 课程学习页
├─ 练习中心
│  ├─ 题库
│  └─ 判题结果
├─ 项目实战
│  ├─ 项目详情
│  └─ 项目提交
├─ 社区
│  ├─ 问答
│  └─ 经验分享
└─ 个人中心
   ├─ 学习报告
   ├─ 错题本
   └─ 会员中心
```

---

## 4. 数据库表设计

> 说明：建议使用 PostgreSQL；字段类型按常见实践给出，可在实现阶段细化。

### 4.1 用户管理
- `users(id, email, phone, password_hash, nickname, avatar, level, created_at, updated_at)`
- `user_profiles(user_id, goal, experience_level, city, bio, last_login_at)`
- `user_roles(id, role_name)`
- `user_role_rel(id, user_id, role_id)`

### 4.2 课程学习
- `courses(id, title, track, level, price, status, created_at)`
- `course_chapters(id, course_id, title, sort_no)`
- `lessons(id, chapter_id, lesson_type, title, content_url, duration_sec)`
- `enrollments(id, user_id, course_id, progress, completed_at)`
- `lesson_progress(id, user_id, lesson_id, watched_sec, status, updated_at)`

### 4.3 练习判题
- `problems(id, title, difficulty, tags, description, input_spec, output_spec)`
- `problem_testcases(id, problem_id, input_data, expected_output, is_hidden)`
- `submissions(id, user_id, problem_id, code, language, status, run_time_ms, memory_kb, created_at)`
- `submission_results(id, submission_id, testcase_id, passed, actual_output, error_msg)`
- `wrong_questions(id, user_id, problem_id, wrong_count, last_wrong_at)`

### 4.4 项目实战
- `projects(id, title, level, track, intro, estimated_hours, status)`
- `project_tasks(id, project_id, title, sort_no, acceptance_criteria)`
- `project_submissions(id, user_id, project_id, repo_url, demo_url, score, feedback, submitted_at)`

### 4.5 社区互动
- `posts(id, user_id, title, content, post_type, views, likes, created_at)`
- `comments(id, post_id, user_id, content, parent_id, created_at)`
- `post_tags(id, name)`
- `post_tag_rel(id, post_id, tag_id)`

### 4.6 统计分析
- `learning_events(id, user_id, event_type, ref_type, ref_id, duration_sec, created_at)`
- `daily_user_stats(id, stat_date, dau, new_users, paid_users, arpu)`
- `user_growth_snapshots(id, user_id, snapshot_date, skill_score, streak_days, completion_rate)`

### 4.7 表关系（简化 ER）
```mermaid
erDiagram
    users ||--o{ enrollments : enroll
    courses ||--o{ enrollments : has
    courses ||--o{ course_chapters : contains
    course_chapters ||--o{ lessons : contains
    users ||--o{ lesson_progress : learns
    lessons ||--o{ lesson_progress : tracked

    users ||--o{ submissions : submit
    problems ||--o{ submissions : target
    submissions ||--o{ submission_results : include
    problems ||--o{ problem_testcases : has

    users ||--o{ project_submissions : submit
    projects ||--o{ project_submissions : received
    projects ||--o{ project_tasks : split

    users ||--o{ posts : publish
    posts ||--o{ comments : has
    users ||--o{ comments : reply
```

### 4.8 SQL 示例（核心表）
```sql
CREATE TABLE users (
  id BIGSERIAL PRIMARY KEY,
  email VARCHAR(120) UNIQUE NOT NULL,
  phone VARCHAR(20) UNIQUE,
  password_hash TEXT NOT NULL,
  nickname VARCHAR(50) NOT NULL,
  avatar TEXT,
  level VARCHAR(20) DEFAULT 'rookie',
  created_at TIMESTAMP NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE submissions (
  id BIGSERIAL PRIMARY KEY,
  user_id BIGINT NOT NULL REFERENCES users(id),
  problem_id BIGINT NOT NULL,
  code TEXT NOT NULL,
  language VARCHAR(20) NOT NULL DEFAULT 'python',
  status VARCHAR(20) NOT NULL,
  run_time_ms INT,
  memory_kb INT,
  created_at TIMESTAMP NOT NULL DEFAULT NOW()
);
```

---

## 5. 技术架构图

### 5.1 前后端分离架构
```mermaid
flowchart TB
    Client[Web/H5] --> CDN[CDN + WAF]
    CDN --> FE[Frontend: Next.js/React]
    FE --> API[API Gateway]
    API --> BE[Backend: FastAPI]
    BE --> DB[(PostgreSQL)]
    BE --> Redis[(Redis)]
    BE --> OSS[(对象存储)]
    BE --> MQ[消息队列]
    BE --> Judge[判题沙箱服务]
    Judge --> Docker[Docker Isolate]

    Admin[运营后台] --> API
```

### 5.2 系统组件
- 前端：Next.js + TypeScript + TailwindCSS
- 后端：FastAPI + SQLAlchemy + Pydantic
- 判题：隔离容器 + 资源限额（CPU/内存/时长）
- 检索与推荐：标签系统 + 规则推荐 + 后续可扩展向量召回
- 数据分析：埋点 + ETL + BI 看板

### 5.3 技术栈选择说明
- FastAPI：高性能、文档友好、适合教学平台 API
- PostgreSQL：关系模型稳定，适合复杂学习关系
- Redis：缓存热点与会话、排行榜
- Docker 沙箱：确保在线运行安全边界

### 5.4 部署架构
- 环境：Dev / Staging / Prod
- 容器化：Docker + Kubernetes（或初期 Docker Compose）
- CI/CD：GitHub Actions + 镜像仓库 + 自动部署
- 可观测性：Prometheus + Grafana + Loki

---

## 6. MVP 开发计划（30 天）

### 第 1 周：产品定义与底座搭建
- PRD、IA、原型图确认
- 项目初始化（前后端脚手架）
- 用户系统（注册登录、JWT）
- 基础课程与题库数据模型

### 第 2 周：学习与练习闭环
- 课程列表/详情/学习页
- 在线代码编辑与运行（基础版）
- 自动判题（公开测试点）
- 学习进度记录与错题本

### 第 3 周：项目实战与社区最小闭环
- 项目实战页与任务流
- 项目提交与点评
- 社区问答（发帖/回复/点赞）
- 用户中心（学习数据面板）

### 第 4 周：商业化与上线准备
- 会员支付（基础）
- 课程权限控制
- 数据埋点与转化漏斗
- 性能、安全、灰度发布与上线

### 关键里程碑
1. D7：基础系统可跑通
2. D14：学习-练习闭环可用
3. D21：项目+社区闭环可用
4. D30：可收费 MVP 上线

### 资源需求（最小团队）
- 产品经理 1
- UI/UX 1
- 前端 2
- 后端 2
- 测试 1
- 运营/教研 1-2

---

## 7. 适合招生变现的课程体系设计

### 7.1 课程分层体系
- L0 启蒙班：编程认知 + Python 入门
- L1 基础班：语法与常用库
- L2 实战班：中型项目与工程化
- L3 专项班：Web / 数据 / AI / 自动化 / 测试开发
- L4 高阶班：架构、性能、源码、开源

### 7.2 学习路径设计
- 统一基础（L0-L1）→ 分方向（L2-L3）→ 职业化（L4）
- 每一层采用“学-练-测-做-评”闭环

### 7.3 课程包装方案
- 录播课（可复学）
- 直播带练（高互动）
- 作业批改（交付导向）
- 项目答辩（成果导向）
- 证书与能力报告（转化工具）

### 7.4 定价策略（示例）
- 免费：基础试学 + 社区
- 月会员：¥99~199（题库+部分课程）
- 年会员：¥899~1499（完整路径）
- 专项训练营：¥1999~5999
- 就业冲刺营：¥6999+

### 7.5 招生转化漏斗
1. 内容引流（短视频/公众号/SEO）
2. 免费测评与试听课
3. 7 天学习挑战营
4. 顾问咨询 + 路线推荐
5. 成交（会员/训练营）
6. 续费与转介绍

### 7.6 会员体系
- 普通会员：课程访问 + 题库
- 进阶会员：项目实战 + 批改
- 专家会员：1v1 + 面试辅导 + 内推服务

---

## 附：实施建议（从 0 到 1）
1. 先做“零基础+基础题库+在线运行+进度追踪”最小闭环
2. 再加“项目实战+社区问答”增强留存
3. 最后引入“方向化与就业化”实现高客单变现

> 该文档可直接作为产品、研发、运营联合评审的蓝本，进入原型、排期与开发阶段。
