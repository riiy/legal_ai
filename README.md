# AI 法律咨询助手 (AI Legal Assistant)

这是一个基于 AI 的专业法律咨询平台，旨在通过人工智能技术简化法律咨询流程，连接普通用户与专业律师。系统采用积分激励机制，通过 AI 深度分析案情，降低法律服务门槛。

## ✨ 主要功能

### 👤 用户端 (User Portal)
*   **智能导诊 (4步流程)**：
    1.  **描述问题**：支持文字及 **语音输入**，AI 通过对话引导用户清晰描述案情。
    2.  **提交证据**：AI 根据案情智能推荐所需证据清单，提供 **阿里云 OSS 客户端直传** 的安全高效上传界面。
    3.  **获取分析**：AI 深度分析并生成专业报告，包含：
        *   **胜诉率预测**：基于法律三段论的概率评估。
        *   **核心理由**：多条核心判决依据及法律推理。
        *   **案情摘要**：自动提炼案件核心事实。
        *   **模拟判决**：预测可能的法律结果。
        *   **后续建议**：可操作的法律行动指南。
    4.  **推荐律师**：基于多维度智能算法（融合专业度、语义相似度、区县同城匹配、多样性分配及响应活跃度等）精准为用户推送执业律师。
*   **案件跟踪**：引入案件里程碑（Milestone）进度管理及逾期智能提醒机制。
*   **类案查询**：支持海量法律案例搜索，通过 AI 技术实现语义匹配，精准推送相似案例。
*   **积分体系**：注册即赠 100 积分，支持每日签到与邀请好友赚取积分。

### ⚖️ 律师端 (Lawyer Portal)
*   **案源公海池**：浏览所有经过 AI 预分析的高质量案源摘要。
*   **精准获客**：消耗积分"解锁"详细分析报告或当事人联系方式。
*   **专业展示**：支持律所信息、执业证号、执业地点、擅长领域、经典案例展示。
*   **案件评论**：律师可对案件发表专业评论，获取积分奖励。
*   **反馈系统**：律师及用户可针对案件或平台功能提交反馈，协助系统持续优化。
*   **积分管理**：注册即赠 1000 积分，支持每日签到及手动充值。

### 🛡️ 管理端 (Admin Dashboard)
*   **全站概览**：监控用户/律师增长、案件量及积分流通情况。
*   **提示词指标看板 (Prompt Metrics)**：可视化监控核心 AI 提示词调用 KPI、Token 成本趋势，并支持多版本 A/B 测试对比与质量跟踪报告。
*   **用户管理**：管理用户、律师账户（启用/禁用）。
*   **案件管理**：查看、管理所有案件状态。
*   **系统设置**：配置积分参数、邀请奖励等系统设置。

### ⚙️ 核心基础设施与工程化 (Infrastructure)
*   **提示词评估框架 (Prompt Evaluation)**：独立构建系统化 AI 提示词开发与测试框架，支持批量测试用例运行、自动/人工评估打分及生成测试报告，保障模型迭代升级的稳定性。
*   **自动化案例导入引擎**：提供完善的 CLI 工具链，支持对海量原始裁判文书等复杂文档的序贯解析与失败阻断式批量数据库导入。

### 🔒 系统安全与合规
*   **多重身份校验**：强制性邮箱 6 位验证码校验。
*   **安全防护**：集成 Google CAPTCHA 人机验证及 IP 级别的访问频率限制。
*   **密码安全**：采用 Argon2 算法进行密码散列存储。
*   **邮件日志**：完善的邮件发送日志记录与重试机制。
*   **AI 合规**：内置免责声明，拒绝处理违法内容。

## 🛠 技术栈

### 前端 (Frontend)
| 技术 | 版本 | 用途 |
|------|------|------|
| React | 18 | UI 框架 |
| Vite | 6 | 构建工具 |
| TypeScript | 5.9+ (strict mode) | 类型系统 |
| Tailwind CSS | 3.4 | 样式框架 |
| Radix UI | Latest | 无障碍 UI 组件 |
| Framer Motion | 12 | 动画效果 |
| Recharts | 2 | 数据可视化 |
| Vitest | 4 | 单元测试 |

### 后端 (Backend)
| 技术 | 版本 | 用途 |
|------|------|------|
| Python | 3.13+ | 运行时 |
| FastAPI | 0.128+ | Web 框架 |
| PostgreSQL | Latest | 数据库 |
| SQLAlchemy | 2.0 (Async) | ORM |
| Alembic | 1.18+ | 数据库迁移 |
| OpenAI SDK | 2.15+ | AI 集成 |
| python-jose | 3.5+ | JWT 认证 |
| Argon2 | Latest | 密码散列 |
| aiosmtplib | 5.1+ | 异步邮件 |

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
# 详细配置说明请参考根目录下的 CONFIGURATION.md
# 配置 DATABASE_URL, SECRET_KEY, OPENAI_API_KEY, SMTP 等

# 安装依赖并同步环境
uv sync

# 执行数据库迁移
alembic upgrade head

# 初始化数据 (可选)
uv run python seed_settings.py
uv run python seed_lawyers.py

# 启动服务
uvicorn app.main:app --reload --port 8000
```

### 2. 前端设置 (Frontend Setup)

```bash
# 在项目根目录
npm install
npm run dev
```

访问浏览器 `http://localhost:3000` 即可。

## 📂 项目结构

```
├── backend/                # Python FastAPI 后端
│   ├── app/
│   │   ├── core/           # 核心基础设施
│   │   │   ├── enums.py        # 角色、状态等枚举定义
│   │   │   ├── exceptions.py   # 自定义异常层级
│   │   │   ├── messages.py     # 统一错误消息常量
│   │   │   ├── business_rules.py # 积分规则等业务常量
│   │   │   ├── constants.py    # API 常量 (分页等)
│   │   │   └── security.py     # JWT/密码哈希/认证依赖
│   │   ├── utils/          # 共享工具函数
│   │   │   ├── db_utils.py     # get_or_404 等数据库工具
│   │   │   ├── datetime_utils.py # 时区处理/冷却时间判断
│   │   │   ├── validation_utils.py # 角色→模型映射
│   │   │   └── ip_utils.py     # IP 地址工具
│   │   ├── api/            # 路由定义 (13个模块)
│   │   │   ├── auth.py         # 用户认证 (注册/登录/验证)
│   │   │   ├── cases.py        # 案件 CRUD & AI 分析
│   │   │   ├── admin/          # 管理后台 (拆分为包)
│   │   │   │   ├── auth.py     #   管理员登录
│   │   │   │   ├── users.py    #   用户管理
│   │   │   │   ├── lawyers.py  #   律师管理
│   │   │   │   ├── cases.py    #   案件管理
│   │   │   │   └── stats.py    #   统计概览
│   │   │   ├── points.py       # 积分操作
│   │   │   ├── lawyer.py       # 律师认证 & 资料
│   │   │   ├── lawyer_cases.py # 律师案件交互
│   │   │   ├── lawyer_classic_cases.py # 经典案例
│   │   │   ├── case_comments.py # 案件评论
│   │   │   ├── leads.py        # 线索管理
│   │   │   ├── feedback.py     # 反馈系统
│   │   │   ├── legal_cases.py  # 类案检索
│   │   │   ├── meta.py         # 元数据 & 统计
│   │   │   ├── public.py       # 公开 API
│   │   │   └── settings.py     # 系统设置
│   │   ├── services/       # 业务逻辑层
│   │   │   ├── auth_service.py     # 统一注册/登录服务
│   │   │   ├── ai_service.py       # AI 分析 & 提示工程
│   │   │   ├── points/             # 积分系统 (拆分为包)
│   │   │   │   ├── common.py       #   账户 CRUD 基类
│   │   │   │   ├── transaction_service.py  # 积分增减事务
│   │   │   │   ├── invitation_service.py   # 邀请码逻辑
│   │   │   │   ├── checkin_service.py      # 每日签到
│   │   │   │   ├── calculation_service.py  # 案件积分计算
│   │   │   │   ├── validation_service.py   # 余额校验
│   │   │   │   ├── integrity_service.py    # 数据完整性审计
│   │   │   │   └── enhanced_operations.py  # 原子操作/回滚
│   │   │   ├── email_service.py    # 异步邮件发送
│   │   │   ├── captcha_service.py  # 人机验证
│   │   │   ├── case_search_service.py # 类案检索服务
│   │   │   ├── feedback_service.py # 反馈管理服务
│   │   │   ├── recommendation_service.py # 律师推荐
│   │   │   ├── lead_service.py     # 线索管理
│   │   │   ├── settings_service.py # 系统设置管理
│   │   │   ├── rate_limit_service.py # 频率限制
│   │   │   └── ...
│   │   ├── models.py       # 核心数据库模型 (含类型注解)
│   │   ├── point_models.py # 积分系统模型 (含类型注解)
│   │   └── database.py     # 数据库连接配置
│   ├── prompt_eval/        # AI 提示词评估测试框架
│   ├── alembic/            # 数据库迁移文件
│   └── tests/              # 后端测试 (34个文件)
├── scripts/                # 自动化服务脚本与类案批量导入 CLI
├── src/                    # React 前端
│   ├── components/         # 业务组件 (32+) & UI 组件 (48)
│   │   ├── ui/             # Radix 基础组件
│   │   ├── __tests__/      # 组件测试 (17个文件)
│   │   ├── *Dashboard.tsx  # 角色仪表盘
│   │   ├── *AuthPage.tsx   # 角色登录页
│   │   └── ...
│   ├── hooks/              # 业务逻辑 Hooks (9个)
│   ├── contexts/           # 认证上下文 (工厂模式)
│   └── utils/              # API 配置 & 工具函数
├── deploy/                 # Ansible 部署配置
```

## 📊 积分系统

详细积分规则请参见 [points_system.md](points_system.md)。

| 场景 | 用户积分 | 律师积分 |
|------|----------|----------|
| 新用户注册 | +100 | - |
| 新律师注册 | - | +1000 |
| 邀请好友 | +50/+200 | +50/+200 |
| 每日签到 | +10 | +10 |
| AI 分析消耗 | Token/1000 | - |
| 查看案件详情 | - | 案件积分×50% |

## 🧪 测试

```bash
# 后端测试
cd backend
uv run pytest

# 前端测试
npm run test
```

## 📝 许可证

[MIT License](LICENSE)
