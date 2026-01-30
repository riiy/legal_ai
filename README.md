# AI 法律咨询助手 (AI Legal Assistant)

这是一个基于 AI 的专业法律咨询平台，旨在通过人工智能技术简化法律咨询流程，连接普通用户与专业律师。系统采用积分激励机制，通过 AI 深度分析案情，降低法律服务门槛。

## ✨ 主要功能

### 👤 用户端 (User Experience)
*   **智能导诊 (4步流程)**：
    1.  **描述问题**：支持文字及 **语音输入**，AI 通过对话引导用户清晰描述案情。
    2.  **提交证据**：AI 根据案情智能推荐所需证据清单，并提供便捷的上传界面。
    3.  **获取分析**：AI 深度分析并生成报告，包含：
        *   **胜诉率预测**：基于事实的概率评估。
        *   **核心理由**：多条核心判决依据及理由。
        *   **案情摘要**：自动提炼案件核心事实。
        *   **模拟判决**：预测可能的法律结果。
        *   **后续建议**：可操作的法律行动指南。
    4.  **推荐律师**：基于分析结果，精准匹配擅长该领域的执业律师。
*   **积分体系**：注册即赠 50 积分，支持每日签到与邀请好友赚取积分。

### ⚖️ 律师端 (Lawyer Portal)
*   **案源公海池**：浏览所有经过 AI 预分析的高质量案源摘要。
*   **精准获客**：消耗积分“解锁”详细分析报告或当事人联系方式。
*   **专业展示**：支持律所信息、执业证号、擅长领域、历史评价等展示。
*   **积分管理**：注册即赠 100 积分，支持每日签到及手动充值。

### 🛡️ 管理端 (Admin Dashboard)
*   **全站概览**：监控用户/律师增长、案件量及积分流通情况。
*   **内容管理**：管理用户、律师账户及案件状态。

### 🛡️ 系统安全与合规
*   **多重身份校验**：强制性邮箱 6 位验证码校验。
*   **安全防护**：集成 Google CAPTCHA 人机验证及 IP 级别的访问频率限制。
*   **邮件日志**：完善的邮件发送日志记录与重试机制。

## 🛠 技术栈

### 前端 (Frontend)
*   **框架**: React 18 + Vite + TypeScript
*   **样式**: Tailwind CSS + `tailwindcss-animate`
*   **UI 组件**: Radix UI + Shadcn/UI (响应式、无障碍友好)
*   **交互**: Lucide React (图标) + Sonner (通知)
*   **数据可视化**: Recharts

### 后端 (Backend)
*   **框架**: Python 3.13 + FastAPI
*   **数据库**: PostgreSQL
*   **ORM**: SQLAlchemy (Async) + Alembic (Migrations)
*   **AI 集成**: OpenAI SDK (兼容 GPT-4o 等模型)
*   **认证**: Python-jose (JWT) + Passlib (Argon2 散列)
*   **邮件**: aiosmtplib (异步 SMTP 发送)

## 🚀 快速开始

### 前置要求
*   Node.js (v18+)
*   Python (v3.13+)
*   PostgreSQL 数据库
*   `uv` 包管理器 (推荐)

### 1. 后端设置 (Backend Setup)

```bash
cd backend
cp .env.example .env
# 配置 DATABASE_URL, SECRET_KEY, OPENAI_API_KEY, SMTP 等

# 安装依赖并同步环境
uv sync

# 执行数据库迁移
alembic upgrade head

# 启动服务
uvicorn app.main:app --reload
```

### 2. 前端设置 (Frontend Setup)

```bash
cd ..
npm install
npm run dev
```

访问浏览器 `http://localhost:3000` 即可。

## 📂 项目结构

```
├── backend/                # Python FastAPI 后端
│   ├── app/
│   │   ├── api/            # 路由定义 (auth, cases, points, admin, etc.)
│   │   ├── services/       # 业务逻辑 (AI分析, 积分计算, 邮件发送, 验证码)
│   │   ├── models.py       # 核心数据库模型 (User, Case, Admin)
│   │   ├── point_models.py # 积分系统专用模型
│   │   └── database.py     # 数据库连接配置
│   ├── alembic/            # 数据库迁移文件
│   └── scripts/            # 工具脚本 (测试、初始化数据)
├── src/                    # React 前端
│   ├── components/         # 业务组件 & UI 组件
│   ├── hooks/              # 业务逻辑 Hooks (usePoints, useCases)
│   ├── contexts/           # 状态管理上下文 (AuthContext)
│   └── App.tsx             # 路由与应用入口
└── conductor/              # 项目产品及技术文档
```

## 📝 许可证

[MIT License](LICENSE)