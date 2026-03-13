"""
Location utilities for extracting and matching Chinese locations.
"""

# 中国主要城市/省份列表，用于从对话中提取地区
CHINA_LOCATIONS = [
    # 直辖市
    "北京",
    "上海",
    "天津",
    "重庆",
    # 省份
    "河北",
    "山西",
    "辽宁",
    "吉林",
    "黑龙江",
    "江苏",
    "浙江",
    "安徽",
    "福建",
    "江西",
    "山东",
    "河南",
    "湖北",
    "湖南",
    "广东",
    "海南",
    "四川",
    "贵州",
    "云南",
    "陕西",
    "甘肃",
    "青海",
    "台湾",
    # 自治区
    "内蒙古",
    "广西",
    "西藏",
    "宁夏",
    "新疆",
    # 特别行政区
    "香港",
    "澳门",
    # 主要城市
    "深圳",
    "广州",
    "杭州",
    "南京",
    "苏州",
    "武汉",
    "成都",
    "西安",
    "青岛",
    "大连",
    "厦门",
    "宁波",
    "无锡",
    "佛山",
    "东莞",
    "珠海",
    "长沙",
    "郑州",
    "沈阳",
    "济南",
    "哈尔滨",
    "长春",
    "石家庄",
    "太原",
    "合肥",
    "南昌",
    "福州",
    "昆明",
    "贵阳",
    "南宁",
    "兰州",
    "西宁",
    "银川",
    "乌鲁木齐",
    "呼和浩特",
    "拉萨",
    "海口",
    "三亚",
]

# 城市 -> 省份映射，用于模糊匹配
CITY_TO_PROVINCE: dict[str, str] = {
    "深圳": "广东",
    "广州": "广东",
    "佛山": "广东",
    "东莞": "广东",
    "珠海": "广东",
    "杭州": "浙江",
    "宁波": "浙江",
    "南京": "江苏",
    "苏州": "江苏",
    "无锡": "江苏",
    "武汉": "湖北",
    "成都": "四川",
    "西安": "陕西",
    "青岛": "山东",
    "济南": "山东",
    "大连": "辽宁",
    "沈阳": "辽宁",
    "厦门": "福建",
    "福州": "福建",
    "长沙": "湖南",
    "郑州": "河南",
    "哈尔滨": "黑龙江",
    "长春": "吉林",
    "石家庄": "河北",
    "太原": "山西",
    "合肥": "安徽",
    "南昌": "江西",
    "昆明": "云南",
    "贵阳": "贵州",
    "南宁": "广西",
    "兰州": "甘肃",
    "西宁": "青海",
    "银川": "宁夏",
    "乌鲁木齐": "新疆",
    "呼和浩特": "内蒙古",
    "拉萨": "西藏",
    "海口": "海南",
    "三亚": "海南",
}

# 相邻城市/经济圈，互为 0.3 分匹配
NEIGHBORING_CITY_GROUPS: list[set[str]] = [
    {"北京", "天津"},
    {"深圳", "广州", "佛山", "东莞", "珠海"},
    {"南京", "苏州", "无锡"},
    {"杭州", "宁波"},
    {"厦门", "福州"},
    {"济南", "青岛"},
    {"沈阳", "大连"},
    {"海口", "三亚"},
    {"成都", "重庆"},
    {"长沙", "武汉"},
]

# Pre-sort locations by length (descending) once at module level
SORTED_LOCATIONS = sorted(CHINA_LOCATIONS, key=len, reverse=True)


def normalize_location(location: str | None) -> str | None:
    """
    从带区级精度的地址中提取市级名称。

    Examples:
        "北京市朝阳区" -> "北京"
        "深圳市南山区" -> "深圳"
        "上海市浦东新区" -> "上海"
        "广东" -> "广东"  (省级保持不变)
        "北京" -> "北京"  (已是市级)
    """
    if not location:
        return None

    # 按长度降序匹配，优先匹配更具体的名称
    for loc in SORTED_LOCATIONS:
        if loc in location:
            return loc

    return location


def extract_location_from_text(text: str) -> str | None:
    """
    从文本中提取地区信息。
    优先匹配城市，然后匹配省份。
    """
    if not text:
        return None

    for location in SORTED_LOCATIONS:
        if location in text:
            return location

    return None


def _are_neighbors(city_a: str, city_b: str) -> bool:
    """Check if two cities belong to the same economic-zone neighbor group."""
    for group in NEIGHBORING_CITY_GROUPS:
        if city_a in group and city_b in group:
            return True
    return False


def locations_match(location_a: str | None, location_b: str | None) -> tuple[float, str]:
    """
    Compare two locations and return (score, reason).

    Both inputs are normalized to city-level before comparison.

    Returns:
        (1.0, reason) for same-city match
        (0.5, reason) for same-province match
        (0.3, reason) for neighboring-city match
        (0.0, reason) for no match
    """
    if not location_a or not location_b:
        return 0.0, ""

    # Normalize to city level (e.g. "北京市朝阳区" -> "北京")
    norm_a = normalize_location(location_a) or location_a
    norm_b = normalize_location(location_b) or location_b

    # Same-city match (after normalization)
    if norm_a == norm_b or norm_a in norm_b or norm_b in norm_a:
        return 1.0, f"同城律师：{location_b}"

    # Same-province match
    province_a = CITY_TO_PROVINCE.get(norm_a, norm_a)
    province_b = CITY_TO_PROVINCE.get(norm_b, norm_b)

    if province_a == province_b:
        return 0.5, f"同省律师：{location_b}（{province_b}）"

    # Neighboring city match
    if _are_neighbors(norm_a, norm_b):
        return 0.3, f"临近城市律师：{location_b}"

    return 0.0, ""
