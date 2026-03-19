import pptxgen from "pptxgenjs";

const pres = new pptxgen();
pres.layout = "LAYOUT_16x9";
pres.title = "AI 法律助手 - 智能推荐律师服务";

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
  warningLight: "FEE2E2",
  orange: "EA580C",
  orangeLight: "FFF7ED",
  purple: "7C3AED",
  purpleLight: "EDE9FE",
  codeBg: "1E293B",
  codeText: "E2E8F0",
};

// Master Slide
pres.defineSlideMaster({
  title: "MODERN_MASTER",
  background: { color: COLORS.bg },
  objects: [
    { rect: { x: 0, y: 0, w: "100%", h: "0.2", fill: { color: COLORS.primary } } },
    {
      text: {
        text: "AI Legal Assistant | 智能推荐律师服务",
        options: { x: "5%", y: "94%", w: "40%", h: 0.3, fontSize: 10, color: COLORS.textMuted, align: "left" },
      },
    },
    {
      text: {
        text: "© 2026 AI Legal Team",
        options: { x: "55%", y: "94%", w: "40%", h: 0.3, fontSize: 10, color: COLORS.textMuted, align: "right" },
      },
    },
  ],
});

// Helper: Title
function addSlideTitle(slide, title, subtitle = "") {
  slide.addText(title, {
    x: "5%", y: "8%", w: "90%", h: 0.6,
    fontSize: 28, bold: true, color: COLORS.textMain, align: "left", fontFace: "Helvetica",
  });
  if (subtitle) {
    slide.addText(subtitle, {
      x: "5%", y: "15%", w: "90%", h: 0.4,
      fontSize: 14, color: COLORS.textMuted, align: "left", fontFace: "Helvetica",
    });
  }
}

// Helper: Mac-style Code Block (full-slide friendly)
function addCodeBlock(slide, code, x, y, w, h, lang = "python") {
  let px = parseFloat(x), py = parseFloat(y), pw = parseFloat(w), ph = parseFloat(h);
  slide.addShape("roundRect", {
    x: px + "%", y: py + "%", w: pw + "%", h: ph + "%",
    fill: { color: COLORS.codeBg }, radius: 0.1,
  });
  slide.addShape("oval", { x: (px + 1.5) + "%", y: (py + 1.5) + "%", w: "1.2%", h: "2.1%", fill: { color: "FF5F56" } });
  slide.addShape("oval", { x: (px + 3.0) + "%", y: (py + 1.5) + "%", w: "1.2%", h: "2.1%", fill: { color: "FFBD2E" } });
  slide.addShape("oval", { x: (px + 4.5) + "%", y: (py + 1.5) + "%", w: "1.2%", h: "2.1%", fill: { color: "27C93F" } });
  slide.addText(lang, {
    x: (px + pw - 10) + "%", y: (py + 1) + "%", w: "8%", h: "3%",
    fontSize: 10, color: COLORS.textMuted, align: "right", fontFace: "Consolas",
  });
  slide.addText(code, {
    x: (px + 2) + "%", y: (py + 6) + "%", w: (pw - 4) + "%", h: (ph - 8) + "%",
    fontSize: 12, color: COLORS.codeText, align: "left", valign: "top", fontFace: "Consolas", lineSpacing: 16,
  });
}

// Helper: Card
function addCard(slide, x, y, w, h, opts = {}) {
  slide.addShape("roundRect", {
    x: x + "%", y: y + "%", w: w + "%", h: h + "%",
    fill: { color: opts.bg || COLORS.white }, radius: 0.1,
    shadow: opts.shadow !== false ? { type: "outer", color: "E2E8F0", blur: 5, offset: 3, angle: 45 } : undefined,
  });
}

// ============================================================
// SLIDE 1: Title Slide
// ============================================================
let slide = pres.addSlide();
slide.background = { color: COLORS.white };
slide.addShape("rect", { x: 0, y: 0, w: "100%", h: "100%", fill: { color: COLORS.bg } });
slide.addShape("circle", { x: "70%", y: "-20%", w: "50%", h: "80%", fill: { color: COLORS.primaryLight } });
slide.addShape("circle", { x: "80%", y: "40%", w: "30%", h: "50%", fill: { color: COLORS.accentLight } });
slide.addShape("circle", { x: "-5%", y: "70%", w: "20%", h: "35%", fill: { color: COLORS.purpleLight } });

slide.addText("AI 法律助手", {
  x: "10%", y: "25%", w: "80%", h: 1,
  fontSize: 44, bold: true, color: COLORS.primaryDark, fontFace: "Helvetica",
});
slide.addText("智能推荐律师服务", {
  x: "10%", y: "42%", w: "80%", h: 0.6,
  fontSize: 28, color: COLORS.textMain, fontFace: "Helvetica",
});
slide.addText("七维评分引擎  ·  语义向量匹配  ·  可解释推荐  ·  智能地理感知", {
  x: "10%", y: "55%", w: "80%", h: 0.4,
  fontSize: 16, color: COLORS.primary, bold: true, fontFace: "Helvetica",
});
slide.addText("2026 · AI Legal Team", {
  x: "10%", y: "72%", w: "80%", h: 0.3,
  fontSize: 12, color: COLORS.textMuted, fontFace: "Helvetica",
});

// ============================================================
// SLIDE 2: Service Overview
// ============================================================
slide = pres.addSlide({ masterName: "MODERN_MASTER" });
addSlideTitle(slide, "服务全景：智能律师推荐系统", "从案件描述到专业律师匹配的端到端解决方案");

const overviewSteps = [
  { icon: "📝", title: "案件提交", desc: "用户输入案件描述\nAI 自动分析案情\n识别法律领域" },
  { icon: "🤖", title: "智能分析", desc: "AI 评估胜诉率\n提取关键法律要素\n生成案情摘要" },
  { icon: "🔍", title: "智能匹配", desc: "七维评分引擎\n语义向量相似度\n地理位置感知" },
  { icon: "⚖️", title: "推荐结果", desc: "可解释推荐理由\n多维筛选排序\n经典案例展示" },
  { icon: "📱", title: "律师对接", desc: "一键联系律师\n案件信息传递\n全程状态跟踪" },
];

overviewSteps.forEach((s, i) => {
  let x = 3 + i * 19;
  addCard(slide, x, 28, 17, 55);
  slide.addText(s.icon, { x: (x + 2) + "%", y: "32%", w: "13%", h: 0.5, fontSize: 28, align: "center" });
  slide.addText(s.title, { x: (x + 1) + "%", y: "42%", w: "15%", h: 0.4, fontSize: 15, bold: true, color: COLORS.textMain, align: "center" });
  slide.addText(s.desc, { x: (x + 1.5) + "%", y: "50%", w: "14%", h: "28%", fontSize: 11, color: COLORS.textMuted, align: "center", lineSpacing: 14 });

  if (i < overviewSteps.length - 1) {
    slide.addText("→", {
      x: (x + 17.5) + "%", y: "48%", w: "2%", h: 0.4,
      fontSize: 18, color: COLORS.primary, bold: true, align: "center",
    });
  }
});

// ============================================================
// SLIDE 3: Seven-Dimension Scoring Engine (text only)
// ============================================================
slide = pres.addSlide({ masterName: "MODERN_MASTER" });
addSlideTitle(slide, "核心引擎：七维评分模型", "多维度加权评估，精准匹配最适合的律师");

const scorers = [
  { name: "专业匹配", weight: "25%", weightVal: 25, color: COLORS.primary,  desc: "精确 / 模糊匹配法律领域", icon: "⚖️" },
  { name: "语义相似", weight: "20%", weightVal: 20, color: COLORS.accent,    desc: "pgvector 案例向量匹配", icon: "🧠" },
  { name: "地理位置", weight: "15%", weightVal: 15, color: COLORS.orange,    desc: "同城 / 同省 / 经济圈匹配", icon: "📍" },
  { name: "资质评估", weight: "15%", weightVal: 15, color: COLORS.purple,    desc: "认证 · 经验 · 胜诉率综合", icon: "🏅" },
  { name: "活跃评价", weight: "15%", weightVal: 15, color: "0891B2",         desc: "用户评分 · 资料时效性", icon: "⭐" },
  { name: "工作负荷", weight: "5%",  weightVal: 5,  color: COLORS.warning,   desc: "近期接案量平衡调度", icon: "📊" },
  { name: "推荐多样", weight: "5%",  weightVal: 5,  color: "BE185D",         desc: "避免过度集中推荐", icon: "🔄" },
];

scorers.forEach((s, i) => {
  let y = 26 + i * 9.5;
  let barW = s.weightVal * 2.2;
  slide.addText(s.icon + " " + s.name, { x: "5%", y: y + "%", w: "14%", h: "5%", fontSize: 13, bold: true, color: COLORS.textMain, align: "right", valign: "middle" });
  slide.addShape("roundRect", {
    x: "21%", y: (y + 0.5) + "%", w: barW + "%", h: "4%",
    fill: { color: s.color }, radius: 0.05,
  });
  slide.addText(s.weight, {
    x: (21 + barW + 1) + "%", y: y + "%", w: "6%", h: "5%",
    fontSize: 13, bold: true, color: s.color, align: "left", valign: "middle",
  });
  slide.addText(s.desc, {
    x: (21 + barW + 7) + "%", y: y + "%", w: "30%", h: "5%",
    fontSize: 12, color: COLORS.textMuted, align: "left", valign: "middle",
  });
});

// ============================================================
// SLIDE 3b: Scorer Code
// ============================================================
slide = pres.addSlide({ masterName: "MODERN_MASTER" });
addSlideTitle(slide, "评分引擎：代码实现", "可插拔 Scorer 架构，每个维度独立可扩展");

addCodeBlock(slide,
  "# scorers.py - 默认评分管道配置\n" +
  "DEFAULT_SCORERS: tuple[BaseScorer, ...] = (\n" +
  "    SpecialtyScorer(weight=0.25),       # 专业领域匹配\n" +
  "    SemanticSimilarityScorer(weight=0.20), # 语义相似度\n" +
  "    LocationScorer(weight=0.15),         # 地理位置\n" +
  "    QualificationScorer(weight=0.15),    # 资质评估\n" +
  "    ActivityScorer(weight=0.15),         # 活跃度\n" +
  "    WorkloadScorer(weight=0.05),         # 负荷均衡\n" +
  "    DiversityScorer(weight=0.05),        # 推荐多样性\n" +
  ")",
  "5%", "24%", "43%", "34%", "python");

addCodeBlock(slide,
  "# scorer_base.py - 可插拔抽象基类\n" +
  "class BaseScorer(ABC):\n" +
  "    def __init__(self, weight: float, dimension: str):\n" +
  "        self.weight = weight\n" +
  "        self.dimension = dimension\n\n" +
  "    @abstractmethod\n" +
  "    async def score(self, lawyer, context)\n" +
  "        -> ScorerResult:  # score ∈ [0.0, 1.0]\n" +
  "        ...\n\n" +
  "@dataclass\n" +
  "class ScorerResult:\n" +
  "    score: float       # 0.0 - 1.0 normalized\n" +
  "    dimension: str     # e.g. \"specialty\"\n" +
  "    explanation: str   # 中文推荐理由\n" +
  "    weight: float      # 由 Engine 填充\n\n" +
  "    @property\n" +
  "    def weighted_score(self) -> float:\n" +
  "        return self.score * self.weight",
  "52%", "24%", "43%", "62%", "python");

// ============================================================
// SLIDE 4: Recommendation Engine Pipeline (text only)
// ============================================================
slide = pres.addSlide({ masterName: "MODERN_MASTER" });
addSlideTitle(slide, "推荐引擎：处理流水线", "从请求到结果的七步管道");

const pipelineSteps = [
  { title: "① 地理解析", desc: "从案情文本中智能提取地点\n优先级: 案情文本 > 请求参数 > IP 定位\n覆盖全国 80+ 城市与省份", color: COLORS.primary },
  { title: "② 向量生成", desc: "调用 Embedding 模型将案件描述\n转化为 4096 维语义向量\n为语义匹配提供数学基础", color: COLORS.accent },
  { title: "③ 候选获取", desc: "两轮候选策略:\n  Pass 1: 专业/地域预筛选\n  Pass 2: 不足时扩展至全库律师", color: COLORS.orange },
  { title: "④ 数据预加载", desc: "asyncio.gather 并行加载:\n  · 案例相似度 (pgvector)\n  · 积分余额\n  · 近期线索量 & 推荐频次", color: COLORS.purple },
  { title: "⑤ 多维评分", desc: "依次执行 7 个 Scorer\n每个返回 [0,1] 归一化分数\n附带中文解释文本", color: "0891B2" },
  { title: "⑥ 加权排序", desc: "final_score = Σ(score × weight)\n按最终分数降序排列\n取 Top-N 结果", color: COLORS.warning },
  { title: "⑦ 结果输出", desc: "返回匹配度百分比\nTop-3 推荐理由高亮\n每一维评分明细", color: "BE185D" },
];

pipelineSteps.forEach((s, i) => {
  let col = i % 4;
  let row = Math.floor(i / 4);
  let x = 5 + col * 23.5;
  let y = 25 + row * 36;
  let w = 21;
  let h = 32;

  addCard(slide, x, y, w, h, { shadow: true });

  slide.addShape("roundRect", {
    x: x + "%", y: y + "%", w: w + "%", h: "5.5%",
    fill: { color: s.color }, radius: 0.05,
  });
  slide.addText(s.title, {
    x: (x + 1) + "%", y: y + "%", w: (w - 2) + "%", h: "5.5%",
    fontSize: 14, bold: true, color: COLORS.white, align: "center", valign: "middle",
  });
  slide.addText(s.desc, {
    x: (x + 1.5) + "%", y: (y + 7) + "%", w: (w - 3) + "%", h: "22%",
    fontSize: 11, color: COLORS.textMuted, align: "left", valign: "top", lineSpacing: 14,
  });
});

// ============================================================
// SLIDE 5: Semantic Similarity - Concept
// ============================================================
slide = pres.addSlide({ masterName: "MODERN_MASTER" });
addSlideTitle(slide, "语义匹配：pgvector 向量搜索", "基于深度学习 Embedding 的案例相似度计算");

const semanticCards = [
  { icon: "📥", title: "经典案例入库", desc: "律师发布经典案例 → 自动生成 4096 维向量\n存入 PostgreSQL + pgvector 扩展", color: COLORS.primary },
  { icon: "🔍", title: "用户案件匹配", desc: "用户案情描述 → 实时生成 Embedding\n通过余弦相似度搜索最相似经典案例", color: COLORS.accent },
  { icon: "⬇️", title: "智能降级", desc: "无向量数据时，按专业领域给予基准分\nBASELINE_SCORE = 0.3，避免零分", color: COLORS.orange },
  { icon: "🧠", title: "语义理解优势", desc: "「交通肇事赔偿」 ≈ 「车祸人身损害」\n突破关键词匹配的局限性", color: COLORS.purple },
];

semanticCards.forEach((c, i) => {
  let col = i % 2;
  let row = Math.floor(i / 2);
  let x = 5 + col * 48;
  let y = 25 + row * 34;
  addCard(slide, x, y, 44, 30);

  slide.addShape("roundRect", {
    x: (x + 2) + "%", y: (y + 3) + "%", w: "8%", h: "13%",
    fill: { color: c.color }, radius: 0.05,
  });
  slide.addText(c.icon, {
    x: (x + 2) + "%", y: (y + 3) + "%", w: "8%", h: "13%",
    fontSize: 22, align: "center", valign: "middle",
  });
  slide.addText(c.title, {
    x: (x + 12) + "%", y: (y + 3) + "%", w: "28%", h: "6%",
    fontSize: 16, bold: true, color: COLORS.textMain, valign: "middle",
  });
  slide.addText(c.desc, {
    x: (x + 12) + "%", y: (y + 10) + "%", w: "28%", h: "16%",
    fontSize: 12, color: COLORS.textMuted, valign: "top", lineSpacing: 16,
  });
});

// ============================================================
// SLIDE 5b: Semantic Similarity - Code
// ============================================================
slide = pres.addSlide({ masterName: "MODERN_MASTER" });
addSlideTitle(slide, "语义匹配：核心代码实现", "pgvector 余弦相似度查询 + SemanticSimilarityScorer");

addCodeBlock(slide,
  "# engine.py - pgvector 余弦相似度查询\n" +
  "async def _fetch_similarities(self, db, case_embedding, lawyer_ids):\n" +
  "    sql = text(\"\"\"\n" +
  "        SELECT\n" +
  "            lcc.lawyer_id,\n" +
  "            MAX(1 - (lcc.embedding <=> CAST(:embedding AS vector)))\n" +
  "                AS max_similarity\n" +
  "        FROM lawyer_classic_cases lcc\n" +
  "        WHERE lcc.embedding IS NOT NULL\n" +
  "          AND lcc.lawyer_id = ANY(:lawyer_ids)\n" +
  "        GROUP BY lcc.lawyer_id\n" +
  "    \"\"\")\n" +
  "    result = await db.execute(sql, {...})\n" +
  "    return {row.lawyer_id: float(row.max_similarity) for row in result}",
  "5%", "24%", "45%", "55%", "python");

addCodeBlock(slide,
  "# scorers.py - 语义相似度评分器\n" +
  "class SemanticSimilarityScorer(BaseScorer):\n" +
  "    BASELINE_SCORE = 0.3  # 无向量时的基准分\n\n" +
  "    async def score(self, lawyer, context):\n" +
  "        similarity = lawyer.max_classic_case_similarity\n" +
  "        if similarity >= 0.8:\n" +
  "            return self._result(similarity,\n" +
  "                \"经典案例与您的案情高度相似\")\n" +
  "        elif similarity >= 0.5:\n" +
  "            return self._result(similarity,\n" +
  "                \"经典案例与您的案情较为相关\")\n" +
  "        # Fallback: 按专业领域给予基准分\n" +
  "        if legal_field in lawyer.specialties:\n" +
  "            return self._result(self.BASELINE_SCORE, ...)",
  "53%", "24%", "43%", "55%", "python");

// ============================================================
// SLIDE 6: Location Matching - Concept
// ============================================================
slide = pres.addSlide({ masterName: "MODERN_MASTER" });
addSlideTitle(slide, "智能地理感知：三级位置匹配", "自动感知用户位置，精准推荐属地律师");

// Three-tier matching cards
const locationTiers = [
  { score: "1.0", label: "同城匹配", desc: "相同城市律师\n「深圳」→「深圳」", color: COLORS.accent },
  { score: "0.5", label: "同省匹配", desc: "同省份不同城市\n「深圳」→「广东·广州」", color: COLORS.primary },
  { score: "0.3", label: "经济圈匹配", desc: "相邻城市经济区\n「深圳」↔「广州·佛山·东莞·珠海」", color: COLORS.orange },
];

locationTiers.forEach((t, i) => {
  let x = 5 + i * 31;
  addCard(slide, x, 25, 28, 30);

  slide.addShape("roundRect", {
    x: (x + 2) + "%", y: "28%", w: "7%", h: "12%",
    fill: { color: t.color }, radius: 0.05,
  });
  slide.addText(t.score, {
    x: (x + 2) + "%", y: "28%", w: "7%", h: "7%",
    fontSize: 22, bold: true, color: COLORS.white, align: "center", valign: "middle",
  });
  slide.addText("分", {
    x: (x + 2) + "%", y: "35%", w: "7%", h: "5%",
    fontSize: 10, color: COLORS.white, align: "center", valign: "top",
  });
  slide.addText(t.label, {
    x: (x + 11) + "%", y: "28%", w: "16%", h: "6%",
    fontSize: 16, bold: true, color: COLORS.textMain, valign: "middle",
  });
  slide.addText(t.desc, {
    x: (x + 11) + "%", y: "35%", w: "16%", h: "16%",
    fontSize: 12, color: COLORS.textMuted, valign: "top", lineSpacing: 16,
  });
});

// Location source priority
addCard(slide, 5, 60, 90, 24);
slide.addText("🌐 位置来源优先级", { x: "8%", y: "62%", w: "20%", h: "6%", fontSize: 16, bold: true, color: COLORS.primaryDark, valign: "middle" });

const priorities = [
  { num: "①", label: "案情文本提取", desc: "NLP 从对话中提取地名（覆盖 80+ 城市）", color: COLORS.primary },
  { num: "②", label: "请求参数传入", desc: "前端显式传递 location 参数", color: COLORS.accent },
  { num: "③", label: "IP 自动定位", desc: "通过 ip-api.com 实时解析用户位置", color: COLORS.orange },
];

priorities.forEach((p, i) => {
  let x = 8 + i * 30;
  slide.addText(p.num, { x: x + "%", y: "69%", w: "4%", h: "5%", fontSize: 18, bold: true, color: p.color, valign: "middle" });
  slide.addText(p.label, { x: (x + 4) + "%", y: "69%", w: "13%", h: "5%", fontSize: 13, bold: true, color: COLORS.textMain, valign: "middle" });
  slide.addText(p.desc, { x: (x + 4) + "%", y: "74%", w: "24%", h: "5%", fontSize: 11, color: COLORS.textMuted, valign: "top" });
});

// ============================================================
// SLIDE 6b: Location - Code
// ============================================================
slide = pres.addSlide({ masterName: "MODERN_MASTER" });
addSlideTitle(slide, "地理匹配：核心代码实现", "城市映射 · 经济圈分组 · 三级匹配算法");

addCodeBlock(slide,
  "# location_utils.py - 经济圈邻近城市分组\n" +
  "NEIGHBORING_CITY_GROUPS = [\n" +
  "    {\"北京\", \"天津\"},\n" +
  "    {\"深圳\", \"广州\", \"佛山\", \"东莞\", \"珠海\"},\n" +
  "    {\"南京\", \"苏州\", \"无锡\"},\n" +
  "    {\"杭州\", \"宁波\"},\n" +
  "    {\"厦门\", \"福州\"},\n" +
  "    {\"成都\", \"重庆\"},\n" +
  "    {\"长沙\", \"武汉\"},\n" +
  "    ...\n" +
  "]\n\n" +
  "# 城市→省份映射 (模糊匹配用)\n" +
  "CITY_TO_PROVINCE = {\n" +
  "    \"深圳\": \"广东\", \"广州\": \"广东\",\n" +
  "    \"杭州\": \"浙江\", \"南京\": \"江苏\",\n" +
  "    ...\n" +
  "}",
  "5%", "24%", "45%", "62%", "python");

addCodeBlock(slide,
  "# location_utils.py - 三级匹配算法\n" +
  "def locations_match(loc_a, loc_b):\n" +
  "    norm_a = normalize_location(loc_a)\n" +
  "    norm_b = normalize_location(loc_b)\n\n" +
  "    # 同城匹配\n" +
  "    if norm_a == norm_b:\n" +
  "        return 1.0, f\"同城律师：{loc_b}\"\n\n" +
  "    # 同省匹配\n" +
  "    prov_a = CITY_TO_PROVINCE.get(norm_a)\n" +
  "    prov_b = CITY_TO_PROVINCE.get(norm_b)\n" +
  "    if prov_a == prov_b:\n" +
  "        return 0.5, f\"同省律师：{loc_b}\"\n\n" +
  "    # 经济圈匹配\n" +
  "    if _are_neighbors(norm_a, norm_b):\n" +
  "        return 0.3, f\"临近城市律师：{loc_b}\"\n\n" +
  "    return 0.0, \"\"",
  "53%", "24%", "43%", "62%", "python");

// ============================================================
// SLIDE 7: Explainability
// ============================================================
slide = pres.addSlide({ masterName: "MODERN_MASTER" });
addSlideTitle(slide, "可解释推荐设计", "每一条推荐都有据可查，用户信任度最大化");

addCard(slide, 5, 25, 42, 60);
slide.addText("💡 三层可解释性", { x: "8%", y: "28%", w: "36%", h: 0.4, fontSize: 18, bold: true, color: COLORS.primaryDark });
slide.addText(
  "• 匹配度百分比\n" +
  "  每位律师显示 0-100% 综合匹配分\n" +
  "  让用户直观了解推荐排序依据\n\n" +
  "• Top-3 推荐理由\n" +
  "  自动提取加权分最高的 3 个中文解释:\n" +
  "  「专业领域完全匹配：人身损害赔偿」\n" +
  "  「同城律师：深圳」\n" +
  "  「15年执业经验、胜诉率 85%」\n\n" +
  "• 逐维度打分明细\n" +
  "  可展开查看每个维度的原始分、\n" +
  "  权重、加权分与解释文本",
  { x: "8%", y: "36%", w: "36%", h: "44%", fontSize: 12.5, color: COLORS.textMuted, lineSpacing: 15 },
);

addCard(slide, 50, 25, 45, 60);
slide.addText("📦 数据结构", { x: "53%", y: "28%", w: "39%", h: 0.4, fontSize: 18, bold: true, color: COLORS.accent });

slide.addText(
  "RecommendedLawyerResponse:\n\n" +
  "  match_score: int        # 0-100 匹配度\n\n" +
  "  match_highlights: list   # Top-3 推荐理由\n\n" +
  "  explanations: list       # 逐维度明细\n" +
  "    ├─ dimension: str      # 维度名\n" +
  "    ├─ score: float        # 原始分 0-1\n" +
  "    ├─ weight: float       # 权重\n" +
  "    ├─ weighted_score: float  # 加权分\n" +
  "    └─ reason: str         # 中文解释\n\n\n" +
  "ScoredLawyer:\n\n" +
  "  final_score = Σ(score × weight)\n\n" +
  "  match_score_percent = round(final_score * 100)\n\n" +
  "  match_highlights = top 3 non-empty explanations",
  { x: "53%", y: "36%", w: "39%", h: "44%", fontSize: 12, color: COLORS.textMain, fontFace: "Consolas", lineSpacing: 13 },
);

// ============================================================
// SLIDE 8: Frontend UX
// ============================================================
slide = pres.addSlide({ masterName: "MODERN_MASTER" });
addSlideTitle(slide, "前端交互体验", "丰富的筛选、排序、律师卡片与一键联系");

const frontendFeatures = [
  { icon: "📊", title: "胜算展示", desc: "顶部展示 AI 案件胜诉率评估结果，基于 AI 法律模型的评估" },
  { icon: "🔍", title: "多维筛选", desc: "按律所、地区筛选律师；支持默认推荐/经验/评分/胜率四种排序" },
  { icon: "💡", title: "智能推荐", desc: "匹配度百分比徽章 + 绿色推荐理由高亮标签，直观展示推荐依据" },
  { icon: "👤", title: "律师卡片", desc: "头像 · 评分 · 标签 · 擅长领域 · 注册/胜率等统计指标 · 律师简介" },
  { icon: "📋", title: "经典案例", desc: "弹窗查看律师过往经典案例详情，包括案件标题/摘要/客户诉求/最终结果" },
  { icon: "📱", title: "一键联系", desc: "联系律师按钮 · 电话直拨 · 发送联系请求后状态追踪（已发送/已联系）" },
];

frontendFeatures.forEach((f, i) => {
  let col = i % 2;
  let row = Math.floor(i / 2);
  let x = 5 + col * 48;
  let y = 25 + row * 22;

  addCard(slide, x, y, 44, 19);
  slide.addText(f.icon, { x: (x + 2) + "%", y: (y + 2) + "%", w: "8%", h: "8%", fontSize: 24, align: "center", valign: "middle" });
  slide.addText(f.title, { x: (x + 10) + "%", y: (y + 2) + "%", w: "32%", h: "7%", fontSize: 15, bold: true, color: COLORS.textMain, valign: "middle" });
  slide.addText(f.desc, { x: (x + 10) + "%", y: (y + 9) + "%", w: "32%", h: "8%", fontSize: 11.5, color: COLORS.textMuted, valign: "top", lineSpacing: 14 });
});

// ============================================================
// SLIDE 9: Architecture
// ============================================================
slide = pres.addSlide({ masterName: "MODERN_MASTER" });
addSlideTitle(slide, "系统架构：模块化设计", "高内聚低耦合，支持灵活扩展");

// Architecture layers
const layers = [
  { label: "Frontend (React + TypeScript)", color: COLORS.primary,
    items: "LawyerRecommendation.tsx · useCases Hook · Radix UI · Framer Motion" },
  { label: "API Layer (FastAPI)", color: COLORS.accent,
    items: "POST /api/lawyer/recommend · IP 限流 · 地理定位 · 响应序列化" },
  { label: "Service Layer", color: COLORS.orange,
    items: "RecommendationService (薄封装) · RecommendationEngine (管道编排)" },
  { label: "Scorer Pipeline + Data", color: COLORS.purple,
    items: "7 个 BaseScorer 子类 · PostgreSQL + pgvector · LawyerLead · LawyerClassicCase" },
];

layers.forEach((l, i) => {
  let y = 26 + i * 16;
  slide.addShape("roundRect", {
    x: "5%", y: y + "%", w: "42%", h: "13%",
    fill: { color: l.color }, radius: 0.05,
  });
  slide.addText(l.label, {
    x: "7%", y: y + "%", w: "38%", h: "6%",
    fontSize: 13, bold: true, color: COLORS.white, valign: "middle",
  });
  slide.addText(l.items, {
    x: "7%", y: (y + 6) + "%", w: "38%", h: "6%",
    fontSize: 10.5, color: "D4D4D8", valign: "top", lineSpacing: 12,
  });

  // Arrow between layers
  if (i < layers.length - 1) {
    slide.addText("▼", { x: "22%", y: (y + 13) + "%", w: "8%", h: "3%", fontSize: 14, color: COLORS.textMuted, align: "center" });
  }
});

// Design highlights
addCard(slide, 50, 25, 45, 62);
slide.addText("🧩 设计亮点", { x: "53%", y: "28%", w: "39%", h: 0.4, fontSize: 18, bold: true, color: COLORS.primaryDark });

const designHighlights = [
  { title: "可插拔 Scorer 架构", desc: "每个维度是独立 BaseScorer 子类\n新增维度只需添加一个类并注册" },
  { title: "异步并行数据加载", desc: "asyncio.gather 并行查询相似度、\n积分余额、线索量和推荐频次" },
  { title: "两轮候选策略", desc: "先按专业/地域预筛选，不足时\n扩展至全库 200 位律师" },
  { title: "反垄断公平机制", desc: "Workload + Diversity 双保障\n避免头部律师过度推荐" },
  { title: "限流 & 安全", desc: "IP 级限流 (30次/窗口)\n无需登录即可获取推荐" },
];

designHighlights.forEach((d, i) => {
  let y = 36 + i * 10;
  slide.addText("✦", { x: "53%", y: y + "%", w: "3%", h: "4%", fontSize: 14, color: COLORS.primary, valign: "top" });
  slide.addText(d.title, { x: "56%", y: y + "%", w: "36%", h: "4%", fontSize: 13, bold: true, color: COLORS.textMain, valign: "top" });
  slide.addText(d.desc, { x: "56%", y: (y + 4) + "%", w: "36%", h: "5.5%", fontSize: 11, color: COLORS.textMuted, valign: "top", lineSpacing: 13 });
});

// ============================================================
// SLIDE 10: Business Value
// ============================================================
slide = pres.addSlide({ masterName: "MODERN_MASTER" });
addSlideTitle(slide, "商业价值与数据闭环", "积分经济驱动的律师-用户价值生态");

addCard(slide, 5, 25, 42, 62);
slide.addText("💰 积分经济闭环", { x: "8%", y: "28%", w: "36%", h: 0.4, fontSize: 18, bold: true, color: COLORS.accent });
slide.addText(
  "• 用户端\n" +
  "  免费获取 AI 案件分析报告\n" +
  "  一键发送联系请求给推荐律师\n" +
  "  律师接单后可查看联系方式\n\n" +
  "• 律师端\n" +
  "  在「案源公海池」浏览匹配案件\n" +
  "  消耗积分解锁详细案件报告\n" +
  "  发布经典案例提升推荐排名\n" +
  "  高质量评论可获得积分奖励\n\n" +
  "• 平台端\n" +
  "  LawyerLead 追踪每条线索状态\n" +
  "  (new → viewed → unlocked)\n" +
  "  积分消费促进可持续运营",
  { x: "8%", y: "36%", w: "36%", h: "46%", fontSize: 12.5, color: COLORS.textMuted, lineSpacing: 14 },
);

addCard(slide, 50, 25, 45, 62);
slide.addText("🗄️ 核心数据模型", { x: "53%", y: "28%", w: "39%", h: 0.4, fontSize: 18, bold: true, color: COLORS.primaryDark });
slide.addText(
  "LawyerLead (线索追踪)\n" +
  "  ├─ case_id       → cases\n" +
  "  ├─ lawyer_id     → lawyers\n" +
  "  ├─ user_id       → users\n" +
  "  └─ status: new / viewed / unlocked\n\n" +
  "LawyerClassicCase (经典案例)\n" +
  "  ├─ lawyer_id     → lawyers\n" +
  "  ├─ title / summary / case_type\n" +
  "  ├─ client_demand / final_result\n" +
  "  └─ embedding: Vector(4096)  # pgvector\n\n" +
  "Lawyer (律师档案)\n" +
  "  ├─ specialties: list[str]\n" +
  "  ├─ experience / win_rate / rating\n" +
  "  ├─ location / introduction / tags\n" +
  "  └─ classic_cases  ← back_populates",
  { x: "53%", y: "36%", w: "39%", h: "46%", fontSize: 12, color: COLORS.textMain, fontFace: "Consolas", lineSpacing: 14 },
);

// ============================================================
// SLIDE 11: Summary
// ============================================================
slide = pres.addSlide({ masterName: "MODERN_MASTER" });
addSlideTitle(slide, "核心价值总结", "构建智能、公平、可解释的法律服务匹配平台");

slide.addText("✅ 技术亮点", { x: "8%", y: "25%", w: "40%", h: 0.4, fontSize: 20, bold: true, color: COLORS.accent });
slide.addText(
  "1. 七维评分引擎\n" +
  "   可插拔 Scorer 架构，模块化可扩展。\n\n" +
  "2. pgvector 语义搜索\n" +
  "   4096 维向量匹配，突破关键词局限。\n\n" +
  "3. 智能地理感知\n" +
  "   三级匹配 + 经济圈联动 + IP 定位。\n\n" +
  "4. 可解释推荐\n" +
  "   每条推荐附带评分明细与中文理由。\n\n" +
  "5. 公平性保障\n" +
  "   负荷均衡 + 多样性惩罚，避免马太效应。",
  { x: "8%", y: "33%", w: "38%", h: "52%", fontSize: 13, color: COLORS.textMain, lineSpacing: 14 },
);

slide.addText("🚀 产品价值", { x: "55%", y: "25%", w: "40%", h: 0.4, fontSize: 20, bold: true, color: COLORS.primary });
slide.addText(
  "• 用户价值\n" +
  "  从「找不到律师」到「精准匹配」\n" +
  "  降低法律服务获取门槛。\n\n" +
  "• 律师价值\n" +
  "  从「被动等案」到「精准获客」\n" +
  "  经典案例沉淀提升个人品牌。\n\n" +
  "• 平台价值\n" +
  "  积分经济驱动正向循环\n" +
  "  数据闭环持续优化推荐质量。\n\n" +
  "• 技术壁垒\n" +
  "  领域 Embedding + 可解释 AI\n" +
  "  + 工程化评分管道，难以复制。",
  { x: "55%", y: "33%", w: "38%", h: "52%", fontSize: 13, color: COLORS.textMain, lineSpacing: 14 },
);

// Save
pres.writeFile({ fileName: "lawyer_recommendation_presentation.pptx" }).then(() => {
  console.log("✅ PPT generated: lawyer_recommendation_presentation.pptx (11 slides)");
});
