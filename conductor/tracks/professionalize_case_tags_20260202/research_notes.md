# Research Notes: Professionalize Case Tags

## Civil Cases (民事)
**Source:** Provisions on the Cause of Action of Civil Cases (2021)
**Structure:**
- Level 1: 11 Parts (e.g., Personality Rights, Marriage/Family...)
- Level 2: Roman Numerals (I, II...)
- Level 3: Arabic Numerals (1, 2...) (Sequential across document?)
- Level 4: Bracketed Arabic ((1), (2)...)

**Coding Strategy:**
- L1: `[Part X]` or just Header? Spec says "official case cause codes... in brackets". I'll use `[Part 1]`.
- L2: `[I]`, `[II]`... (using Chinese `[一]`, `[二]` as per source).
- L3: `[1]`, `[2]`... (Sequential ID).
- L4: `[(1)]`...

**Part List:**
1. 人格权纠纷
2. 婚姻家庭、继承纠纷
3. 物权纠纷
4. 合同、准合同纠纷
5. 劳动争议与人事争议
6. 知识产权与竞争纠纷
7. 海事海商纠纷
8. 与公司、证券、保险、票据等有关的民事纠纷
9. 侵权责任纠纷
10. 非讼程序案件案由
11. 特殊诉讼程序案件案由

## Criminal Cases (刑事)
**Source:** Provisions on Charges (Based on Criminal Law)
**Structure:**
- Level 1: 10 Chapters (危害国家安全, etc.)
- Level 2: Charges (Specific crimes)

**Coding Strategy:**
- L1: `[Chapter 1]` or `[一]`? I'll use `[一]` (Chapter 1).
- L2: `[1]`, `[2]` (Sequential charge number? Or Article number?) Article number is standard but gaps exist. I'll use sequential number within chapter or just the name if no clear code. But spec asks for codes. I'll use sequential `[1]`...

**Chapter List:**
1. 危害国家安全罪
2. 危害公共安全罪
3. 破坏社会主义市场经济秩序罪
4. 侵犯公民人身权利、民主权利罪
5. 侵犯财产罪
6. 妨害社会管理秩序罪
7. 危害国防利益罪
8. 贪污贿赂罪
9. 渎职罪
10. 军人违反职责罪

## Administrative Cases (行政)
**Source:** Provisions on Administrative Case Causes (2021)
**Structure:**
- L1: 1 item (Administrative Act)
- L2: 22 items (Categories like Penalty, Licensing...)
- L3: 140 items (Specifics)

**Coding Strategy:**
- L1: `[1]`
- L2: `[1]`, `[2]`... (Sequential)
- L3: `[001]`...

**L2 Candidates (Need to verify):**
- 行政处罚
- 行政许可
- 行政强制
- 行政征收
- 行政给付
- ...

## Execution & Compensation (执行/赔偿)
**Execution:**
- Mostly "Execution of Civil Judgment", etc.
- Specifics: Execution Objection, Reconsideration.

**State Compensation:**
- Criminal Compensation
- Administrative Compensation
- Non-Criminal Judicial Compensation
