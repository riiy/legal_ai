import pptxgen from "pptxgenjs";

const pres = new pptxgen();
pres.layout = "LAYOUT_16x9";
pres.title = "AI 法律助手 - 提示词服务架构";

// Modern Color Palette
const COLORS = {
  bg: "F8FAFC", 
  white: "FFFFFF",
  textMain: "0F172A",
  textMuted: "64748B",
  primary: "2563EB", 
  primaryDark: "1E3A8A",
  primaryLight: "DBEAFE",
  accent: "059669", 
  accentLight: "D1FAE5",
  warning: "DC2626",
  codeBg: "1E293B", 
  codeText: "E2E8F0"
};

// Master Slide
pres.defineSlideMaster({
  title: "MODERN_MASTER",
  background: { color: COLORS.bg },
  objects: [
    { rect: { x: 0, y: 0, w: "100%", h: "0.2", fill: { color: COLORS.primary } } },
    {
      text: {
        text: "AI Legal Assistant | Prompt Service Architecture",
        options: { x: "5%", y: "94%", w: "40%", h: 0.3, fontSize: 10, color: COLORS.textMuted, align: "left" }
      }
    },
    {
      text: {
        text: "© 2026 AI Legal Team",
        options: { x: "55%", y: "94%", w: "40%", h: 0.3, fontSize: 10, color: COLORS.textMuted, align: "right" }
      }
    }
  ]
});

// Helper: Add Title
function addSlideTitle(slide, title, subtitle = "") {
  slide.addText(title, {
    x: "5%", y: "8%", w: "90%", h: 0.6,
    fontSize: 28, bold: true, color: COLORS.textMain, align: "left", fontFace: "Helvetica"
  });
  if (subtitle) {
    slide.addText(subtitle, {
      x: "5%", y: "15%", w: "90%", h: 0.4,
      fontSize: 14, color: COLORS.textMuted, align: "left", fontFace: "Helvetica"
    });
  }
}

// Helper: Mac style Code block
function addCodeBlock(slide, code, x, y, w, h, lang = "python") {
  // Parse percentages to numbers for math
  let px = parseFloat(x);
  let py = parseFloat(y);
  let pw = parseFloat(w);
  let ph = parseFloat(h);

  // Background
  slide.addShape("roundRect", {
    x: px + "%", y: py + "%", w: pw + "%", h: ph + "%",
    fill: { color: COLORS.codeBg }, radius: 0.1
  });
  
  // Mac buttons (using relative percentages to keep them round: W:1.2%, H:2.1% is roughly 1:1 ratio in 16:9)
  slide.addShape("oval", { x: (px + 1.5) + "%", y: (py + 2) + "%", w: "1.2%", h: "2.1%", fill: { color: "FF5F56" } });
  slide.addShape("oval", { x: (px + 3.0) + "%", y: (py + 2) + "%", w: "1.2%", h: "2.1%", fill: { color: "FFBD2E" } });
  slide.addShape("oval", { x: (px + 4.5) + "%", y: (py + 2) + "%", w: "1.2%", h: "2.1%", fill: { color: "27C93F" } });
  
  // Lang tag
  slide.addText(lang, {
    x: (px + pw - 10) + "%", y: (py + 1.5) + "%", w: "8%", h: "3%",
    fontSize: 10, color: COLORS.textMuted, align: "right", fontFace: "Consolas"
  });

  // Code text
  slide.addText(code, {
    x: (px + 2) + "%", y: (py + 8) + "%", w: (pw - 4) + "%", h: (ph - 10) + "%",
    fontSize: 12, color: COLORS.codeText, align: "left", valign: "top", fontFace: "Consolas", lineSpacing: 16
  });
}

// --- SLIDE 1: Title ---
let slide = pres.addSlide();
slide.background = { color: COLORS.white };
slide.addShape("rect", { x: 0, y: 0, w: "100%", h: "100%", fill: { color: COLORS.bg } });
slide.addShape("circle", { x: "70%", y: "-20%", w: "50%", h: "80%", fill: { color: COLORS.primaryLight } });
slide.addShape("circle", { x: "80%", y: "40%", w: "30%", h: "50%", fill: { color: COLORS.accentLight } });

slide.addText("AI 法律助手", {
  x: "10%", y: "30%", w: "80%", h: 1,
  fontSize: 44, bold: true, color: COLORS.primaryDark, fontFace: "Helvetica"
});
slide.addText("提示词服务架构详解", {
  x: "10%", y: "45%", w: "80%", h: 0.6,
  fontSize: 24, color: COLORS.textMain, fontFace: "Helvetica"
});
slide.addText("核心突破：从硬编码到提示词工程化", {
  x: "10%", y: "55%", w: "80%", h: 0.4,
  fontSize: 16, color: COLORS.primary, bold: true, fontFace: "Helvetica"
});

// --- SLIDE 2: Core Values ---
slide = pres.addSlide({ masterName: "MODERN_MASTER" });
addSlideTitle(slide, "三大核心理念", "打造垂直领域最稳定的 AI 服务基座");

const values = [
  { title: "⚖️ 极致专业", subtitle: "结构化法律逻辑", items: ["YAML 提示词模板", "法律三段论推理框架", "权威法官 Persona 设计", "结构化上下文注入"] },
  { title: "🔄 资产管理", subtitle: "版本化与路由", items: ["YAML 提示词版本控制", "无缝热切与自动回滚", "多模型动态路由降级", "统一 Registry 注册表"] },
  { title: "🛡️ 工程强大", subtitle: "工业级高可用", items: ["JSON 字符级格式自愈", "AI 评委多维打分引擎", "无侵入式静默监控", "自动化评测基准"] }
];

values.forEach((v, i) => {
  let x = 5 + i * 31.5;
  slide.addShape("roundRect", {
    x: x + "%", y: "25%", w: "28%", h: "60%",
    fill: { color: COLORS.white }, radius: 0.1,
    shadow: { type: "outer", color: "E2E8F0", blur: 5, offset: 3, angle: 45 }
  });
  slide.addText(v.title, { x: (x+2) + "%", y: "30%", w: "24%", h: 0.5, fontSize: 20, bold: true, color: COLORS.textMain });
  slide.addText(v.subtitle, { x: (x+2) + "%", y: "37%", w: "24%", h: 0.3, fontSize: 12, color: COLORS.primary, bold: true });
  v.items.forEach((item, j) => {
    slide.addText("• " + item, { x: (x+2) + "%", y: (45 + j * 7) + "%", w: "24%", h: 0.3, fontSize: 12, color: COLORS.textMuted });
  });
});

// --- SLIDE 3: Importance of Prompt Templates ---
slide = pres.addSlide({ masterName: "MODERN_MASTER" });
addSlideTitle(slide, "核心突破：为什么我们需要提示词模板？", "解决大模型在专业场景下的“幻觉”与“失控”");

slide.addShape("roundRect", { x: "5%", y: "25%", w: "43%", h: "28%", fill: { color: COLORS.white }, radius: 0.1 });
slide.addText("🔄 1. 业务与算法解耦 (Decoupling)", { x: "7%", y: "28%", w: "39%", h: 0.3, fontSize: 16, bold: true, color: COLORS.primaryDark });
slide.addText(
  "告别硬编码！将 Prompt 提取为独立的 YAML 文件。\n" +
  "• 后端研发：专注 API 性能与数据库交互\n" +
  "• Prompt 工程师：专注模型调优与法律逻辑优化\n" +
  "实现双线并行开发，互不阻塞。",
  { x: "7%", y: "35%", w: "39%", h: 0.6, fontSize: 12, color: COLORS.textMuted }
);

slide.addShape("roundRect", { x: "52%", y: "25%", w: "43%", h: "28%", fill: { color: COLORS.white }, radius: 0.1 });
slide.addText("🧠 2. 领域知识深度注入 (Domain Knowledge)", { x: "54%", y: "28%", w: "39%", h: 0.3, fontSize: 16, bold: true, color: COLORS.accent });
slide.addText(
  "大模型懂通用道理，但不懂专业法律。\n" +
  "• Persona 设定：强制要求 AI 扮演“资深法官”\n" +
  "• 推理框架：内建“法律三段论” (大前提、小前提、结论)\n" +
  "• 约束条件：规避法律咨询免责风险，防止越界回答。",
  { x: "54%", y: "35%", w: "39%", h: 0.6, fontSize: 12, color: COLORS.textMuted }
);

slide.addShape("roundRect", { x: "5%", y: "56%", w: "43%", h: "28%", fill: { color: COLORS.white }, radius: 0.1 });
slide.addText("🛡️ 3. 结构化输出保障 (Structured Output)", { x: "7%", y: "59%", w: "39%", h: 0.3, fontSize: 16, bold: true, color: COLORS.warning });
slide.addText(
  "软件系统需要确定的数据，而不是散文。\n" +
  "• JSON Schema 定义：明确字段类型与嵌套层级\n" +
  "• Few-shot 示例：在模板中提供标准输出 Demo\n" +
  "从根源上提升后端 JSON 解析的稳定性。",
  { x: "7%", y: "66%", w: "39%", h: 0.6, fontSize: 12, color: COLORS.textMuted }
);

slide.addShape("roundRect", { x: "52%", y: "56%", w: "43%", h: "28%", fill: { color: COLORS.white }, radius: 0.1 });
slide.addText("🧩 4. 动态上下文渲染 (Dynamic Context)", { x: "54%", y: "59%", w: "39%", h: 0.3, fontSize: 16, bold: true, color: COLORS.primary });
slide.addText(
  "引入 Jinja2 模板引擎，赋予 Prompt 编程能力。\n" +
  "• 变量替换：{{ case_description }}\n" +
  "• 条件控制：{% if evidence %} 请评估证据效力... {% endif %}\n" +
  "实现“千案千面”的精准 Prompt 生成。",
  { x: "54%", y: "66%", w: "39%", h: 0.6, fontSize: 12, color: COLORS.textMuted }
);

// --- SLIDE 4: YAML Version Management ---
slide = pres.addSlide({ masterName: "MODERN_MASTER" });
addSlideTitle(slide, "资产化管理：YAML 版本控制中心", "实现 Prompt 的灰度、回滚与热更新");

slide.addShape("roundRect", { x: "5%", y: "25%", w: "40%", h: "60%", fill: { color: COLORS.white }, radius: 0.1 });
slide.addText("注册表架构 (registry.json)", { x: "8%", y: "30%", w: "36%", h: 0.4, fontSize: 18, bold: true, color: COLORS.primaryDark });
slide.addText(
  "• 中心化配置\n  统一管理所有提示词的最新版本与历史。\n\n" +
  "• 语义化版本 (SemVer)\n  支持主版本升级与微调迭代。\n\n" +
  "• 自动降级与回滚\n  当新版本效果不佳或解析失败时，系统可快速回滚到稳定版本。\n\n" +
  "• Git 联动\n  通过 commit_sha 将代码与 Prompt 绑定。",
  { x: "8%", y: "40%", w: "36%", h: "40%", fontSize: 13, color: COLORS.textMuted }
);

addCodeBlock(slide, 
"{\n" +
"  \"prompts\": {\n" +
"    \"case_analysis\": {\n" +
"      \"latest_version\": \"4.0.0\",\n" +
"      \"history\": [\n" +
"        {\n" +
"          \"version\": \"4.0.0\",\n" +
"          \"file\": \"case_analysis_v4.yaml\",\n" +
"          \"author\": \"AI Agent\",\n" +
"          \"commit_sha\": \"ccc9e34\",\n" +
"          \"change_log\": \"添加法官背景与语气段落\"\n" +
"        }\n" +
"      ]\n" +
"    }\n" +
"  }\n" +
"}",
"48%", "25%", "47%", "60%", "json");

// --- SLIDE 5: Model Routing ---
slide = pres.addSlide({ masterName: "MODERN_MASTER" });
addSlideTitle(slide, "智能路由：多模型动态调度", "平衡分析质量、响应速度与 API 成本");

slide.addShape("roundRect", { x: "5%", y: "25%", w: "45%", h: "25%", fill: { color: COLORS.white }, radius: 0.1 });
slide.addText("🌟 主力分析：OpenAI (GPT-4o)", { x: "7%", y: "28%", w: "40%", h: 0.3, fontSize: 16, bold: true, color: COLORS.primaryDark });
slide.addText("用于核心的「法律案件深度分析」，推理能力强，确保三段论逻辑严密，胜率预测准确。", { x: "7%", y: "35%", w: "40%", h: 0.5, fontSize: 13, color: COLORS.textMuted });

slide.addShape("roundRect", { x: "5%", y: "55%", w: "45%", h: "25%", fill: { color: COLORS.white }, radius: 0.1 });
slide.addText("⚡ 向量与轻量任务：Google Gemini", { x: "7%", y: "58%", w: "40%", h: 0.3, fontSize: 16, bold: true, color: COLORS.accent });
slide.addText("用于「文本向量化(Embeddings)」和「语义搜索」，提供极速响应，支持大规模案源公海池的相似度匹配。", { x: "7%", y: "65%", w: "40%", h: 0.5, fontSize: 13, color: COLORS.textMuted });

addCodeBlock(slide, 
"# ai_service.py - 动态降级与路由策略\n" +
"async def generate_response(self, prompt, task_type):\n" +
"    try:\n" +
"        if task_type == 'deep_analysis':\n" +
"            return await self.openai_client.call(prompt)\n" +
"        elif task_type == 'embedding':\n" +
"            return await self.gemini_client.embed(prompt)\n" +
"    except RateLimitError:\n" +
"        # 自动故障转移 (Failover)\n" +
"        logger.warning(\"OpenAI Limit, falling back\")\n" +
"        return await self.gemini_client.call(prompt)",
"53%", "25%", "42%", "55%", "python");

// --- SLIDE 6: Format Healing ---
slide = pres.addSlide({ masterName: "MODERN_MASTER" });
addSlideTitle(slide, "工业级鲁棒性：JSON 格式自愈", "纯算法化解决 LLM 输出转义错误");

slide.addShape("roundRect", { x: "5%", y: "25%", w: "40%", h: "60%", fill: { color: COLORS.white }, radius: 0.1 });
slide.addText("问题与方案", { x: "8%", y: "30%", w: "36%", h: 0.4, fontSize: 18, bold: true, color: COLORS.primaryDark });
slide.addText(
  "• 核心痛点\n  LLM 极易生成未转义的内部双引号，导致标准 json.loads() 崩溃。\n\n" +
  "• 自愈表现\n  纯算法字符级修复，无需重新请求模型，耗时 <5ms。\n\n" +
  "• 业务收益\n  JSON 解析成功率从 92% 跃升至 99.5%，极大降低重试成本。",
  { x: "8%", y: "40%", w: "36%", h: "40%", fontSize: 14, color: COLORS.textMuted }
);

addCodeBlock(slide, 
"def _repair_json_quotes(self, raw: str) -> str:\n" +
"    \"\"\"修复未转义的双引号\"\"\"\n" +
"    result, in_string, i = [], False, 0\n" +
"    while i < len(raw):\n" +
"        ch = raw[i]\n" +
"        if ch == '\"':\n" +
"            if not in_string:\n" +
"                in_string = True; result.append(ch)\n" +
"            else:\n" +
"                if is_closing_quote(raw, i):\n" +
"                    in_string = False; result.append(ch)\n" +
"                else:\n" +
"                    result.append('\\\\\\\"') # 强制转义\n" +
"            i += 1; continue\n" +
"        result.append(ch); i += 1\n" +
"    return \"\".join(result)",
"48%", "25%", "47%", "60%", "python");

// --- SLIDE 7: Eval ---
slide = pres.addSlide({ masterName: "MODERN_MASTER" });
addSlideTitle(slide, "Prompt Eval 评估框架", "持续集成的提示词质量保障");

slide.addShape("roundRect", { x: "5%", y: "25%", w: "42%", h: "60%", fill: { color: COLORS.white }, radius: 0.1 });
slide.addText("打分维度引擎 (AI Judge)", { x: "8%", y: "30%", w: "36%", h: 0.4, fontSize: 18, bold: true, color: COLORS.primaryDark });
slide.addText(
  "• legal_accuracy (权重 2.0)\n  法律条文与逻辑是否准确\n\n" +
  "• reasoning_depth (权重 2.0)\n  三段论推导是否严密\n\n" +
  "• readability (权重 1.0)\n  是否通俗易懂，适合C端用户\n\n" +
  "• format_correctness (权重 1.0)\n  JSON 格式及 Schema 匹配度",
  { x: "8%", y: "40%", w: "36%", h: "40%", fontSize: 14, color: COLORS.textMuted }
);

addCodeBlock(slide, 
"# CLI 自动化命令\n" +
"$ python -m prompt_eval run case_analysis\n\n" +
"Running evaluation for [case_analysis]...\n" +
"[tc_001] 民间借贷纠纷 - OK (Latency: 2.1s)\n" +
"[tc_002] 劳动仲裁纠纷 - OK (Latency: 1.8s)\n\n" +
"$ python -m prompt_eval report scores.json\n\n" +
"Report generated: report_case_analysis_v4.md\n" +
"Average Score: 8.9/10\n" +
"Pass Rate: 100%",
"50%", "25%", "45%", "60%", "bash");

// --- SLIDE 8: Summary ---
slide = pres.addSlide({ masterName: "MODERN_MASTER" });
addSlideTitle(slide, "核心价值与全景总结", "构建可演进的 AI 法律大脑");

slide.addText("✅ 架构优势", { x: "10%", y: "25%", w: "40%", h: 0.4, fontSize: 20, bold: true, color: COLORS.accent });
slide.addText(
  "1. YAML 资产化：将 Prompt 从代码中剥离，实现独立发版与热切换。\n\n" +
  "2. 多模型调度：OpenAI 与 Gemini 协同工作，具备自动降级能力。\n\n" +
  "3. 极致鲁棒性：格式自愈算法兜底大模型输出幻觉。\n\n" +
  "4. 评估闭环：AI 评委自动打分，保障每次 Prompt 升级。",
  { x: "10%", y: "35%", w: "35%", h: "40%", fontSize: 14, color: COLORS.textMain }
);

slide.addText("🚀 平台愿景", { x: "55%", y: "25%", w: "40%", h: 0.4, fontSize: 20, bold: true, color: COLORS.primary });
slide.addText(
  "• 提供媲美资深法官的结构化案件分析。\n\n" +
  "• 打造对前后端开发者完全透明的高可用 AI API。\n\n" +
  "• 持续积累领域数据，通过 RAG 进一步赋能 Prompt。\n\n" +
  "• 支持细粒度的 A/B 测试与灰度发布。",
  { x: "55%", y: "35%", w: "35%", h: "40%", fontSize: 14, color: COLORS.textMain }
);

// Save
pres.writeFile({ fileName: "prompt_service_presentation.pptx" }).then(() => {
    console.log("PPT generated and fixed position bugs!");
});
