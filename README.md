# AI 法律咨询助手 (AI Legal Assistant)

这是一个基于 AI 的法律咨询平台，旨在连接普通用户与专业律师，并提供智能化的法律案件分析服务。系统包含用户端、律师端和管理端，并集成了完善的积分激励机制。

## ✨ 主要功能

### 👤 用户端 (User)
*   **案件创建流程**：分步引导用户描述问题、上传证据、获取 AI 案情分析。
*   **AI 智能分析**：利用 AI 模型分析案情，提供胜诉率预测、案件摘要和法律建议。
*   **律师推荐**：根据案情推荐合适的专业律师。
*   **积分系统**：通过注册、邀请、每日打卡获取积分，用于支付 AI 分析服务。
*   **个人中心**：管理历史案件、查看积分记录。

### ⚖️ 律师端 (Lawyer)
*   **案源广场**：查看平台上的法律咨询案件。
*   **案件接单**：使用积分查看案件详情和获取当事人联系方式。
*   **积分充值**：支持积分充值功能。
*   **专业认证**：律师注册需填写执业律所、执业证号等信息。

### 🛡️ 管理端 (Admin)
*   **数据看板**：查看平台整体数据。
*   **用户/律师管理**：管理平台用户和律师账户。

### 💎 积分系统
系统内置一套完整的积分经济模型：
*   **获取**：注册奖励、邀请奖励、每日打卡、充值（仅律师）。
*   **消耗**：
    *   用户：使用 AI 分析消耗积分（按 Token 计费）。
    *   律师：查看案件详情（消耗 50% 案件积分）、获取联系方式（消耗 50% 案件积分）。

## 🛠 技术栈

### 前端 (Frontend)
*   **框架**: React 18 + Vite
*   **语言**: TypeScript
*   **UI 组件库**: Radix UI + Shadcn/UI
*   **样式**: Tailwind CSS
*   **图标**: Lucide React
*   **图表**: Recharts
*   **状态管理**: React Context API

### 后端 (Backend)
*   **框架**: Python FastAPI
*   **数据库**: PostgreSQL (使用 Asyncpg 驱动)
*   **ORM**: SQLAlchemy (异步)
*   **迁移工具**: Alembic
*   **包管理**: UV / Pip
*   **AI 集成**: OpenAI API

## 🚀 快速开始

### 前置要求
*   Node.js (v18+)
*   Python (v3.13+)
*   PostgreSQL 数据库
*   `uv` 包管理器 (推荐)

### 1. 后端设置 (Backend Setup)

进入 `backend` 目录：
```bash
cd backend
```

**环境配置**:
复制 `.env.example` 为 `.env` 并填入配置：
```bash
cp .env.example .env
# 编辑 .env 文件，配置 DATABASE_URL, SECRET_KEY, OPENAI_API_KEY 等
```

**安装依赖**:
如果使用 `uv` (推荐):
```bash
uv sync
```
或者使用 `pip`:
```bash
pip install -r requirements.txt  # 如果没有 requirements.txt，参考 pyproject.toml 安装
```

**数据库迁移**:
```bash
# 确保数据库已启动且 DATABASE_URL 配置正确
alembic upgrade head
```

**启动服务**:
```bash
# 使用 uvicorn 启动
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 2. 前端设置 (Frontend Setup)

回到项目根目录：
```bash
cd ..
```

**安装依赖**:
```bash
npm install
```

**启动开发服务器**:
```bash
npm run dev
```

访问浏览器 `http://localhost:3000` 即可看到应用。

## 📂 项目结构

```
├── backend/                # 后端代码
│   ├── app/
│   │   ├── api/            # API 路由 (auth, cases, lawyers, etc.)
│   │   ├── services/       # 业务逻辑服务
│   │   ├── models.py       # 数据库模型
│   │   ├── schemas.py      # Pydantic 数据验证模型
│   │   └── main.py         # FastAPI 入口
│   ├── alembic/            # 数据库迁移脚本
│   └── pyproject.toml      # Python 项目配置
├── src/                    # 前端代码
│   ├── components/         # React 组件
│   ├── contexts/           # Context 上下文 (Auth 等)
│   ├── hooks/              # 自定义 Hooks
│   ├── App.tsx             # 主应用组件
│   └── main.tsx            # 入口文件
├── package.json            # 前端依赖配置
└── README.md               # 项目文档
```

## 📝 许可证

[MIT License](LICENSE)
