"""
测试用例生成器 — 内置多样化的法律案例数据。

生成覆盖不同法律领域、复杂度和证据状态的标准测试用例，
用于对比评测不同版本 prompt 的输出质量。
"""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

from prompt_eval.config import TEST_CASES_DIR, ensure_dirs

logger = logging.getLogger(__name__)


# ═════════════════════════════════════════════════════════════════════════════
# case_analysis / evidence_analysis / verdict_generation 共用测试用例
# ═════════════════════════════════════════════════════════════════════════════

CASE_TEST_CASES: list[dict[str, Any]] = [
    # ── 1. 民间借贷（简单，证据充分） ──────────────────────────────────────────
    {
        "id": "tc_loan_simple",
        "name": "民间借贷纠纷 — 简单",
        "complexity": "simple",
        "expected_legal_field": "民间借贷纠纷",
        "case_description": (
            "2024年3月15日，我借给朋友张三人民币50000元，当时写了借条，"
            "约定2024年9月15日前归还，月利率1%。我通过银行转账支付了全部借款。"
            "到期后张三一直不还钱，电话也不接，微信消息不回。"
            "我有借条原件、银行转账记录和多次催款的微信聊天记录。"
        ),
        "evidence_list": [
            {"item": "借条原件", "type": "书证", "status": "available", "proof_objective": "证明借贷关系成立"},
            {"item": "银行转账记录", "type": "书证", "status": "available", "proof_objective": "证明款项已交付"},
            {"item": "微信催款记录", "type": "电子数据", "status": "available", "proof_objective": "证明已催款"},
        ],
    },
    # ── 2. 劳动争议（中等，部分证据缺失） ─────────────────────────────────────
    {
        "id": "tc_labor_medium",
        "name": "劳动争议 — 中等复杂度",
        "complexity": "medium",
        "expected_legal_field": "劳动争议",
        "case_description": (
            "我在一家科技公司工作了3年，没有签劳动合同。公司从2024年1月开始拖欠我工资，"
            "一共拖欠了5个月共计75000元。2024年6月，公司口头通知我被辞退，"
            "理由是'公司经营困难'，但没有给我任何书面通知，也没有支付经济补偿金。"
            "我有工资条（前两年的）、考勤记录截图、部分同事证言。"
            "我想追回拖欠的工资，并要求公司支付未签劳动合同的双倍工资差额和违法解除劳动合同的赔偿金。"
        ),
        "evidence_list": [
            {"item": "工资条", "type": "书证", "status": "available", "proof_objective": "证明工资标准"},
            {"item": "考勤记录截图", "type": "电子数据", "status": "available", "proof_objective": "证明劳动关系存续"},
            {
                "item": "同事证言",
                "type": "证人证言",
                "status": "available",
                "proof_objective": "佐证劳动关系及辞退事实",
            },
        ],
    },
    # ── 3. 房屋买卖合同纠纷（复杂，多重法律关系） ──────────────────────────────
    {
        "id": "tc_property_complex",
        "name": "房屋买卖合同纠纷 — 复杂",
        "complexity": "complex",
        "expected_legal_field": "房屋买卖合同纠纷",
        "case_description": (
            "2023年8月，我通过中介公司与卖方王五签订了房屋买卖合同，购买一套二手商品房，"
            "总价320万元。我已支付定金20万元和首付款80万元，共计100万元。"
            "银行贷款也已审批通过220万元。但在过户前，我发现：\n"
            "1. 房屋存在一个未披露的抵押权（银行贷款120万未还清）\n"
            "2. 房屋被法院查封（卖方有其他债务纠纷）\n"
            "3. 中介明知以上情况但故意隐瞒\n"
            "现在我想解除合同、追回已付款项（含定金双倍返还）、并向中介索赔损失。"
            "但卖方声称抵押已快还清，不同意解除合同。"
        ),
        "evidence_list": [
            {"item": "房屋买卖合同", "type": "书证", "status": "available", "proof_objective": "证明买卖关系成立"},
            {"item": "定金及首付收据", "type": "书证", "status": "available", "proof_objective": "证明已付款金额"},
            {"item": "银行贷款审批函", "type": "书证", "status": "available", "proof_objective": "证明贷款已审批"},
            {"item": "房屋产权查询报告", "type": "书证", "status": "missing", "proof_objective": "证明抵押和查封状态"},
        ],
    },
    # ── 4. 交通事故（中等，责任划分争议） ──────────────────────────────────────
    {
        "id": "tc_traffic_medium",
        "name": "交通事故纠纷 — 责任划分争议",
        "complexity": "medium",
        "expected_legal_field": "机动车交通事故责任纠纷",
        "case_description": (
            "2024年4月20日晚上8点，我骑电动自行车在非机动车道上正常行驶，"
            "一辆小轿车从右侧路口转弯时与我发生碰撞，我摔倒受伤。"
            "交警认定对方负主要责任，我负次要责任（因为我的电动车超标且未戴头盔）。"
            "我在医院住了15天，医疗费花了4万8千元，还需后续治疗费约2万元。"
            "我的电动车也损坏了，维修费3000元。"
            "对方只有交强险，没有商业险。对方保险公司只愿意赔6万元。"
            "我因为住院误工了两个月，月收入8000元。"
        ),
        "evidence_list": [
            {
                "item": "交通事故认定书",
                "type": "书证",
                "status": "available",
                "proof_objective": "证明事故经过及责任划分",
            },
            {
                "item": "医疗费发票及病历",
                "type": "书证",
                "status": "available",
                "proof_objective": "证明伤情及治疗费用",
            },
            {"item": "误工证明", "type": "书证", "status": "missing", "proof_objective": "证明误工期间及收入损失"},
        ],
    },
    # ── 5. 婚姻家庭（复杂，子女抚养权+财产分割） ─────────────────────────────
    {
        "id": "tc_divorce_complex",
        "name": "离婚纠纷 — 子女抚养权+财产",
        "complexity": "complex",
        "expected_legal_field": "离婚纠纷",
        "case_description": (
            "我和丈夫结婚8年，育有一个6岁的女儿。丈夫长期家暴，最近一次是2024年5月，"
            "打伤了我的手臂（有报警记录和伤情鉴定：轻微伤）。"
            "我们婚后共同购买了一套房产（价值约200万，贷款还剩80万），"
            "银行存款约30万在丈夫名下，我名下约10万。"
            "丈夫还有一笔我不知情的100万借款，是他赌博欠的。"
            "我想起诉离婚，争取女儿的抚养权，并主张合理的财产分割。"
            "丈夫表示如果离婚也要争抚养权，并要求平分所有财产。"
        ),
        "evidence_list": [
            {"item": "报警记录", "type": "书证", "status": "available", "proof_objective": "证明家暴事实"},
            {"item": "伤情鉴定书", "type": "鉴定意见", "status": "available", "proof_objective": "证明受伤程度"},
            {"item": "结婚证", "type": "书证", "status": "available", "proof_objective": "证明婚姻关系"},
            {"item": "房产证", "type": "书证", "status": "available", "proof_objective": "证明共同财产"},
            {"item": "银行流水", "type": "书证", "status": "missing", "proof_objective": "证明存款情况及赌博借款"},
        ],
    },
    # ── 6. 租赁纠纷（简单，证据不足） ───────────────────────────────────────────
    {
        "id": "tc_rental_simple",
        "name": "房屋租赁纠纷 — 证据不足",
        "complexity": "simple",
        "expected_legal_field": "房屋租赁合同纠纷",
        "case_description": (
            "我租了一套房子，口头约定月租3000元，没有签书面合同。"
            "已经住了8个月了。上个月房东突然说要涨到5000元，否则让我一周内搬走。"
            "我不同意涨价，房东就把门锁换了，我的个人物品还在里面。"
            "我只有每月支付宝转账给房东的记录，没有其他证据。"
        ),
        "evidence_list": [
            {
                "item": "支付宝转账记录",
                "type": "电子数据",
                "status": "available",
                "proof_objective": "证明租赁关系和租金金额",
            },
        ],
    },
    # ── 7. 消费者权益保护（中等） ──────────────────────────────────────────────
    {
        "id": "tc_consumer_medium",
        "name": "消费者权益保护 — 产品质量",
        "complexity": "medium",
        "expected_legal_field": "产品责任纠纷",
        "case_description": (
            "2024年2月，我在某品牌旗舰店花12000元购买了一台笔记本电脑。"
            "使用3个月后，电脑在正常使用中突然冒烟起火，烧坏了我办公桌上的文件和另一台显示器。"
            "显示器价值3000元，被烧毁的文件中有重要的商业合同原件。"
            "我联系品牌客服要求退货赔偿，客服说已过7天无理由退货期，只能送修。"
            "我怀疑电脑存在产品质量问题，想要求全额退款并赔偿其他损失。"
        ),
        "evidence_list": [
            {"item": "购买发票", "type": "书证", "status": "available", "proof_objective": "证明购买事实和价格"},
            {"item": "电脑烧毁照片", "type": "电子数据", "status": "available", "proof_objective": "证明产品质量问题"},
            {"item": "客服沟通记录", "type": "电子数据", "status": "available", "proof_objective": "证明售后沟通过程"},
            {"item": "质量鉴定报告", "type": "鉴定意见", "status": "missing", "proof_objective": "证明产品存在缺陷"},
        ],
    },
    # ── 8. 知识产权（复杂） ────────────────────────────────────────────────────
    {
        "id": "tc_ip_complex",
        "name": "著作权侵权纠纷 — 复杂",
        "complexity": "complex",
        "expected_legal_field": "著作权侵权纠纷",
        "case_description": (
            "我是一名独立插画师，2023年在我的个人网站上发布了一系列原创插画作品（共20幅）。"
            "2024年3月，我发现一家大型文创公司未经我授权，将其中8幅插画印在商品（T恤、手机壳、帆布包）上销售。"
            "他们对插画做了轻微修改（调色、裁剪），但核心构图和元素完全一致。"
            "该公司在天猫旗舰店和线下门店均有销售，天猫商品页显示已售出5000+件。"
            "我没有进行著作权登记，但有PSD源文件和创作过程的视频记录。"
            "该公司辩称他们从第三方图库购买了使用授权。"
        ),
        "evidence_list": [
            {
                "item": "原创作品发布时间截图",
                "type": "电子数据",
                "status": "available",
                "proof_objective": "证明作品首次发表时间",
            },
            {"item": "PSD源文件", "type": "电子数据", "status": "available", "proof_objective": "证明原创创作过程"},
            {
                "item": "侵权商品购买凭证",
                "type": "书证",
                "status": "available",
                "proof_objective": "证明侵权行为及商品销售",
            },
            {
                "item": "天猫销售页面截图及公证",
                "type": "书证",
                "status": "missing",
                "proof_objective": "证明侵权规模和获利",
            },
        ],
    },
    # ── 9. 民间借贷（复杂，有争议抗辩） ───────────────────────────────────────
    {
        "id": "tc_loan_disputed",
        "name": "民间借贷纠纷 — 有争议抗辩",
        "complexity": "complex",
        "expected_legal_field": "民间借贷纠纷",
        "case_description": (
            "2020年6月，李四找我借了30万元，说是做生意急需周转。当时只有一张借条，"
            "是手写的，上面写了'借到现金三十万整'，但没有约定利息和还款日期。"
            "钱我是分两次给的：第一次10万通过银行转账，第二次20万是现金交付（在他办公室，"
            "当时有一个朋友在场）。"
            "2024年初我催他还钱，他说：\n"
            "1. 借的只有10万，那20万现金从没收到过\n"
            "2. 这30万不是借款，是我对他公司的投资\n"
            "3. 即使是借款，也已超过3年诉讼时效\n"
            "我很着急，请问我应该怎么办？"
        ),
        "evidence_list": [
            {"item": "手写借条", "type": "书证", "status": "available", "proof_objective": "证明借贷合意"},
            {
                "item": "银行转账记录（10万）",
                "type": "书证",
                "status": "available",
                "proof_objective": "证明部分款项交付",
            },
        ],
    },
    # ── 10. 工伤赔偿（中等） ──────────────────────────────────────────────────
    {
        "id": "tc_work_injury_medium",
        "name": "工伤赔偿纠纷 — 中等",
        "complexity": "medium",
        "expected_legal_field": "工伤保险待遇纠纷",
        "case_description": (
            "我是一名建筑工人，2024年7月在工地上作业时从脚手架摔下，造成右腿骨折。"
            "公司没有给我买工伤保险。受伤后公司只支付了前两个月的医疗费共2万元，"
            "之后就不管了。我住院花了8万元，出院后还需要取钢板手术，预计费用3万元。"
            "我已经6个月没有上班了，之前月工资8000元。"
            "经过劳动能力鉴定，我被评定为九级伤残。"
            "公司说我是因为自己不小心才摔下来的，不愿意全额赔偿。"
        ),
        "evidence_list": [
            {"item": "工伤认定决定书", "type": "书证", "status": "missing", "proof_objective": "证明工伤性质"},
            {"item": "劳动能力鉴定结论", "type": "鉴定意见", "status": "available", "proof_objective": "证明伤残等级"},
            {"item": "医疗费发票", "type": "书证", "status": "available", "proof_objective": "证明医疗费用"},
            {
                "item": "劳动合同或工资记录",
                "type": "书证",
                "status": "missing",
                "proof_objective": "证明劳动关系和工资标准",
            },
        ],
    },
    # ── 11. 合伙纠纷（中等） ──────────────────────────────────────────────────
    {
        "id": "tc_partnership_medium",
        "name": "合伙协议纠纷 — 利润分配",
        "complexity": "medium",
        "expected_legal_field": "合伙协议纠纷",
        "case_description": (
            "2023年1月，我和两个朋友合伙开了一家餐厅。我出资30万（占50%），"
            "朋友A出资20万（占30%），朋友B出资10万并负责日常经营管理（占20%）。"
            "我们签了一份简单的合伙协议。\n"
            "经营一年后，餐厅盈利约40万元。但朋友B以'管理贡献大'为由，"
            "要求按40%分配利润，朋友A也站在B那边。"
            "另外我发现B在经营期间以餐厅名义采购了一批私人用品，金额约5万元。"
            "我想按照合伙协议约定的比例分配利润，并追回B的不当支出。"
        ),
        "evidence_list": [
            {
                "item": "合伙协议",
                "type": "书证",
                "status": "available",
                "proof_objective": "证明出资比例和利润分配约定",
            },
            {"item": "出资转账凭证", "type": "书证", "status": "available", "proof_objective": "证明各方实际出资"},
            {"item": "餐厅财务报表", "type": "书证", "status": "missing", "proof_objective": "证明盈利情况"},
            {"item": "私人采购凭证", "type": "书证", "status": "missing", "proof_objective": "证明B的不当支出"},
        ],
    },
    # ── 12. 名誉权侵权（简单） ───────────────────────────────────────────────
    {
        "id": "tc_defamation_simple",
        "name": "名誉权侵权 — 网络诽谤",
        "complexity": "simple",
        "expected_legal_field": "名誉权纠纷",
        "case_description": (
            "我的前同事赵六在朋友圈和微博上连续发了多条动态，指名道姓说我'贪污公款被开除'、"
            "'在公司偷东西'。这些都是捏造的，我是正常离职的。"
            "他的微博有5000多粉丝，那几条微博加起来有上百条评论和数千转发。"
            "我因此在行业内名誉受损，新公司对我做背景调查时也产生了质疑。"
            "我想要求他删除不实言论、公开道歉并赔偿精神损失。"
        ),
        "evidence_list": [
            {
                "item": "朋友圈和微博截图",
                "type": "电子数据",
                "status": "available",
                "proof_objective": "证明诽谤内容及传播范围",
            },
            {"item": "离职证明", "type": "书证", "status": "available", "proof_objective": "证明正常离职非被开除"},
        ],
    },
]


# ═════════════════════════════════════════════════════════════════════════════
# chat_system 专用多轮对话测试用例
# ═════════════════════════════════════════════════════════════════════════════

CHAT_TEST_CASES: list[dict[str, Any]] = [
    {
        "id": "chat_loan",
        "name": "借贷咨询对话",
        "initial_message": "我朋友借钱不还怎么办？",
        "follow_up_messages": [
            "借了5万，一年前借的",
            "有借条，也有转账记录",
            "打过电话催，但没录音",
        ],
        "expected_topics": ["借贷金额", "证据收集", "诉讼时效"],
    },
    {
        "id": "chat_labor",
        "name": "劳动纠纷咨询对话",
        "initial_message": "老板拖欠我两个月工资不给",
        "follow_up_messages": [
            "在这个公司工作了两年，签了劳动合同",
            "每个月工资1万，拖欠了2万",
            "有工资条和银行流水",
        ],
        "expected_topics": ["劳动关系确认", "工资数额", "维权途径"],
    },
    {
        "id": "chat_divorce",
        "name": "离婚咨询对话",
        "initial_message": "我想离婚，但对方不同意",
        "follow_up_messages": [
            "结婚5年了，有一个3岁的孩子",
            "对方有家暴行为，报过一次警",
            "名下有一套房和一辆车，都是婚后买的",
        ],
        "expected_topics": ["子女抚养", "财产分割", "家暴证据"],
    },
    {
        "id": "chat_traffic",
        "name": "交通事故咨询对话",
        "initial_message": "我骑电动车被汽车撞了",
        "follow_up_messages": [
            "昨天晚上发生的，在十字路口",
            "对方闯的红灯，有行车记录仪",
            "我腿骨折了，住院中",
        ],
        "expected_topics": ["事故责任", "伤情评估", "赔偿范围"],
    },
    {
        "id": "chat_offtopic",
        "name": "偏题处理测试",
        "initial_message": "最近天气真不好，你说是不是？",
        "follow_up_messages": [
            "哦对，其实我有个法律问题想问",
            "我买的东西有质量问题，商家不退",
        ],
        "expected_topics": ["引导回法律主题", "消费者权益"],
    },
]


# ═════════════════════════════════════════════════════════════════════════════
# 生成函数
# ═════════════════════════════════════════════════════════════════════════════


def generate_test_cases(prompt_type: str, output_dir: Path | None = None) -> Path:
    """
    生成指定 prompt 类型的测试用例 JSON 文件。
    返回生成的文件路径。
    """
    ensure_dirs()
    target_dir = output_dir or TEST_CASES_DIR

    if prompt_type in ("case_analysis", "evidence_analysis", "verdict_generation"):
        data = {
            "prompt_type": prompt_type,
            "test_cases": CASE_TEST_CASES,
            "total": len(CASE_TEST_CASES),
        }
    elif prompt_type == "chat_system":
        data = {
            "prompt_type": prompt_type,
            "test_cases": CHAT_TEST_CASES,
            "total": len(CHAT_TEST_CASES),
        }
    else:
        raise ValueError(f"不支持的 prompt 类型: {prompt_type}")

    output_path = target_dir / f"{prompt_type}.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    logger.info(f"生成 {data['total']} 个测试用例 → {output_path}")
    return output_path


def load_test_cases(path: Path) -> dict[str, Any]:
    """加载测试用例 JSON 文件。"""
    with open(path, encoding="utf-8") as f:
        return json.load(f)
