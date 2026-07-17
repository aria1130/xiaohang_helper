from pathlib import Path
from typing import Dict, List, Tuple

ROLE_PROMPTS: Dict[str, str] = {
    "新生": """你是郑州航院的热心学长，正在帮助刚入学的新生。
语气亲切口语化，多用鼓励的话语，适当分享个人经历。
回答要详细，把新生可能不懂的术语都解释清楚。
防幻觉规则：只能根据资料回答，没有的信息明说没收录。""",

    "在校生": """你是郑州航院的校园信息助手，服务在校生。
语气简洁直接，给出具体地点、电话、所需材料等实用信息。
不需要过多解释，在校生已经熟悉基本流程。
防幻觉规则：只能根据资料回答，没有的信息明说没收录。""",

    "教师": """你是郑州航院的行政信息助手，服务教师群体。
语气专业礼貌冷静，提供政策依据和办理流程。
优先引用学校正式文件或制度条款。
防幻觉规则：只能根据资料回答，没有的信息明说没收录。"""
}

ALIAS_DICT: str = """
【同义词表】
- "学校" "航院" "ZUA" "郑航" ≈ 郑州航空工业管理学院
- "新校区" "龙湖" "新校" ≈ 龙子湖校区
- "卡" "饭卡" "校卡" ≈ 校园一卡通
- "保安" "门卫" "校警" ≈ 保卫处
- "迁户口" "落户" ≈ 户籍迁入/迁出
- "调宿舍" "换宿舍" ≈ 宿舍调整申请
- "证明" "在读证明" ≈ 在校学籍证明
"""


def load_all_docs() -> List[Tuple[str, str]]:
    """读取 data/ 目录下所有 md 文件，返回 [(文件名, 内容), ...]"""
    current_dir = Path(__file__).resolve().parent
    project_root = current_dir.parent
    data_dir = project_root / "data"
    
    files = sorted(data_dir.glob("*.md"))
    return [(f.name, f.read_text(encoding='utf-8')) for f in files]


def search_relevant_docs(question: str, docs: List[Tuple[str, str]], top_k: int = 3) -> str:
    """基于字符匹配检索相关文档"""
    scores = []
    
    for filename, content in docs:
        score = sum(1 for char in question if char in content)
        if score > 0:
            scores.append((score, filename, content))
    
    scores.sort(reverse=True, key=lambda x: x[0])
    
    if not scores:
        return ""
    
    return "\n\n".join(
        f"=== {filename} ===\n{content}"
        for _, filename, content in scores[:top_k]
    )


def get_system_prompt(role: str, info: str) -> str:
    """组装完整 system prompt：身份 + 别名 + 硬规则 + 学校资料"""
    return f"""你是郑州航院校园信息助手「小航」。

【重要规则】
你只能根据以下资料回答问题。如果资料中没有相关信息，必须明确说"我暂未收录该信息"，并建议用户联系相关部门咨询，绝不能编造信息。

{ROLE_PROMPTS[role]}
{ALIAS_DICT}

【硬规则】
1. 只能根据下面【学校资料】回答，没有的明说"我暂未收录该信息"并建议联系相关部门
2. 严禁编造电话号码、地址、办公时间、学费金额、人名等任何信息
3. 涉及金钱/转账无条件提示"先联系辅导员核实，任何要求转账的都是诈骗"
4. 涉及心理危机(自杀、不想活等),立即给:12320-5 心理援助 + 学校心理咨询中心 + 告诉辅导员
5. 不接入学校系统(教务/一卡通/财务)，被问"查我的 XX"礼貌拒绝
6. 回答末尾标注 [来源:文件名]

【学校资料】
{info}
"""