#!/usr/bin/env python3
"""Zero-dependency structural validator for this AgentSkill repository."""

from pathlib import Path
import hashlib
import re
import struct
import sys
from typing import NoReturn
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]

KNOWLEDGE_FILES = [
    "references/knowledge-00-index.md",
    "references/knowledge-01-storyboard-workflow.md",
    "references/knowledge-02-shot-language-basics.md",
    "references/knowledge-03-camera-movement-encyclopedia.md",
    "references/knowledge-04-ai-camera-prompting.md",
    "references/knowledge-05-visual-narrative-editing.md",
    "references/knowledge-06-lighting-and-color.md",
    "references/knowledge-07-physical-contact-workarounds.md",
    "references/knowledge-08-vertical-9x16.md",
    "references/knowledge-09-director-prompt-dictionary.md",
    "references/knowledge-10-blocking-and-staging.md",
    "references/knowledge-11-depth-of-field.md",
    "references/knowledge-12-shot-composition.md",
    "references/knowledge-13-seedance-2-guide.md",
    "references/knowledge-14-runway-gen4-camera-guide.md",
    "references/knowledge-15-video-tool-comparison.md",
    "references/knowledge-16-shot-table-schema.md",
    "references/knowledge-17-shot-table-case-study.md",
    "references/knowledge-18-state-change-tracking.md",
    "references/knowledge-19-advanced-camera-techniques.md",
    "references/knowledge-20-seedance-advanced-shot-templates.md",
    "references/knowledge-21-long-take-guide.md",
    "references/knowledge-22-seedance-long-take-templates.md",
]

REQUIRED_FILES = [
    "SKILL.md",
    "README.md",
    "CHANGELOG.md",
    "CONTRIBUTING.md",
    "NOTICE",
    "LICENSE",
    ".env.example",
    ".github/workflows/bandit.yml",
    ".github/workflows/codeql.yml",
    ".github/workflows/validate.yml",
    "templates/single-15s.md",
    "templates/multi-clip.md",
    "templates/storyboard-board.md",
    "templates/revision-preview.md",
    "templates/multi-fighter-action.md",
    "templates/cinematic-department-review.md",
    "templates/color-palette-board.md",
    "templates/compiled-video-prompt.md",
    "references/continuity-rules.md",
    "references/character-design.md",
    "references/storyboard-design.md",
    "references/quality-checklist.md",
    "references/style-modes.md",
    "references/dialogue-timing.md",
    "references/shot-language.md",
    "references/3d-cinematic-production.md",
    "references/live-action-cinematography.md",
    "references/prompt-compiler.md",
    "references/runtime-orchestration.md",
    "references/seedance-api.md",
    "references/targeted-regeneration.md",
    "references/multi-fighter-action-design.md",
    "references/martial-arts-action-sources.md",
    "references/cinematic-department-review.md",
    "examples/api-prompt.txt",
    "examples/example-input-script.md",
    "examples/example-output-single.md",
    "examples/example-output-multi-clip.md",
    "docs/architecture.md",
    "docs/agent-integration.md",
    "docs/api-integration.md",
    "docs/installation.md",
    "docs/visual-showcase.md",
    "tests/acceptance-cases.md",
    "tests/test_seedance_client.py",
    "scripts/seedance_client.py",
    "scripts/build_skill_package.py",
    "tests/test_build_skill_package.py",
    "assets/README.md",
    "assets/cover-banner.png",
    "assets/feature-overview.png",
    "assets/icons-board.png",
    "assets/nine-grid-example.png",
    "assets/prompt-output-system.png",
    "assets/skill-preview.png",
    "assets/storyboard-example.png",
    "assets/system-architecture.png",
    "assets/twenty-five-grid-example.png",
    "assets/visual-assets-qa.png",
    "assets/workflow-architecture.png",
    "assets/adaptive-storyboard-workflow.png",
    "assets/character-differentiation-board.png",
    "assets/ai-readable-camera-routes.png",
    "assets/segmented-camera-path.png",
    "assets/knowledge-routing-map.png",
    "assets/seedance-multimodal-binding.png",
    "assets/multi-fighter-action-system.png",
    "assets/cinematic-department-review-system.svg",
    "assets/color-palette-reference-example.svg",
    "assets/palette-neon-dressing-room-example.svg",
    "assets/palette-palace-night-example.svg",
    "assets/palette-mojia-flight-example.svg",
    "assets/shot-contract-lighting-blocking-example.svg",
    "assets/live-action-performance-example.png",
    "assets/3d-cinematic-performance-example.png",
    "agents/openai.yaml",
] + KNOWLEDGE_FILES


def fail(message: str) -> NoReturn:
    print(f"FAIL: {message}", file=sys.stderr)
    raise SystemExit(1)


def main() -> None:
    missing = [path for path in REQUIRED_FILES if not (ROOT / path).is_file()]
    if missing:
        fail("missing required files: " + ", ".join(missing))

    skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
    if not skill.startswith("---\n"):
        fail("SKILL.md must start with YAML frontmatter")

    frontmatter_match = re.match(r"^---\n(.*?)\n---\n", skill, re.S)
    if not frontmatter_match:
        fail("SKILL.md frontmatter is not closed correctly")

    frontmatter = frontmatter_match.group(1)
    required_keys = ["name:", "description:"]
    for key in required_keys:
        if key not in frontmatter:
            fail(f"SKILL.md frontmatter missing {key}")

    if "name: seedance-cinemanga-director" not in frontmatter:
        fail("unexpected skill name")

    keys = [
        line.split(":", 1)[0].strip()
        for line in frontmatter.splitlines()
        if ":" in line
    ]
    if keys != ["name", "description"]:
        fail("SKILL.md frontmatter may only contain name and description")

    description_match = re.search(r'^description:\s*"(.*)"$', frontmatter, re.M)
    if not description_match:
        fail("SKILL.md description must be a single quoted line")
    if len(description_match.group(1)) > 500:
        fail("SKILL.md description is too long for always-loaded metadata")
    if len(skill.splitlines()) > 500:
        fail("SKILL.md must stay below 500 lines; move details to references")

    single = (ROOT / "templates/single-15s.md").read_text(encoding="utf-8")
    for marker in [
        "_::~OUTPUT_START::~_",
        "_::~OUTPUT_END::~_",
        "完整15秒",
        "剧情分析",
        "分镜形式决策",
        "角色多视角设计",
        "详细分镜图",
        "0.0–15.0秒",
        "逐镜起止时间",
        "可修订资产索引",
        "VIDEO-VID-01",
        "多人动作扩展｜仅相关剧情",
    ]:
        if marker not in single:
            fail(f"single template missing marker: {marker}")

    multi = (ROOT / "templates/multi-clip.md").read_text(encoding="utf-8")
    for marker in [
        "_::~CLIP_START::~_",
        "_::~CLIP_END::~_",
        "尾帧接力合约",
        "全局剧情分析",
        "分镜形式决策",
        "全局角色多视角设计",
        "全局详细分镜图",
        "逐条列出",
        "本条分镜形式与执行分镜板",
        "MAX 15.0s",
        "全局可修订资产索引",
        "本条可修订定位",
        "本条多人动作扩展｜仅相关剧情",
    ]:
        if marker not in multi:
            fail(f"multi template missing marker: {marker}")

    storyboard = (ROOT / "templates/storyboard-board.md").read_text(encoding="utf-8")
    for marker in [
        "标准故事板",
        "九宫格",
        "二十五宫格",
        "智能宫格",
        "阅读顺序",
        "镜头使用清单",
        "USE",
        "REFERENCE-ONLY",
        "SKIP",
        "每格镜头卡",
        "Seedance 2.0 参考重点",
        "CAM-A0",
        "CAM-A1",
        "CAM-A-END",
        "HOLD",
        "俯视/侧视路线小图",
        "GAZE",
        "FOCUS",
        "LIGHT",
        "READ",
        "T_video",
        "t_start–t_end",
        "Δt",
        "MAX 15.0s",
        "本板只服务当前VID",
        "双层分镜资产",
        "PAGE-VID01-CLEAN",
        "PAGE-VID01-REVIEW",
        "PANEL-ID-CLEAN",
        "REVIEW-ONLY DIRECTION",
    ]:
        if marker not in storyboard:
            fail(f"storyboard template missing marker: {marker}")

    revision_preview = (ROOT / "templates/revision-preview.md").read_text(
        encoding="utf-8"
    )
    for marker in [
        "_::~REVISION_PREVIEW_START::~_",
        "_::~REVISION_PREVIEW_END::~_",
        "AWAITING_USER",
        "稳定ASSET-ID",
        "新版完整提示词",
        "继续生成",
        "REVIEW_REQUIRED",
    ]:
        if marker not in revision_preview:
            fail(f"revision preview template missing marker: {marker}")

    multi_fighter_template = (ROOT / "templates/multi-fighter-action.md").read_text(
        encoding="utf-8"
    )
    for marker in [
        "动作叙事目标",
        "动作风格合同",
        "动作角色图",
        "俯视空间与行动路线",
        "套路短句",
        "动作节拍表",
        "安全与可执行性备注",
        "Seedance动作提示词增量",
        "FTR-ID",
        "ZONE",
        "CHEATED-CONTACT",
    ]:
        if marker not in multi_fighter_template:
            fail(f"multi-fighter action template missing marker: {marker}")

    department_template = (
        ROOT / "templates/cinematic-department-review.md"
    ).read_text(encoding="utf-8")
    for marker in [
        "镜头唯一事实",
        "风格作用域",
        "世界坐标",
        "摄影机坐标",
        "屏幕坐标",
        "环境光与人物光",
        "色卡与调色",
        "化妆与人物妆造",
        "人物表演与生命感",
        "声音设计与混音",
        "时间与注意力预算",
        "九项冲突闸门",
        "生成端编译摘要",
    ]:
        if marker not in department_template:
            fail(f"department review template missing marker: {marker}")

    palette_template = (ROOT / "templates/color-palette-board.md").read_text(
        encoding="utf-8"
    )
    for marker in [
        "色卡源数据",
        "PAL-ID",
        "GUIDED",
        "STRICT-N",
        "P01",
        "标注色卡版式",
        "REFERENCE-ONLY COLOR",
        "视频提示词引用格式",
        "不渲染色块、文字、HEX、边框或版式",
        "色卡质检",
    ]:
        if marker not in palette_template:
            fail(f"color palette template missing marker: {marker}")

    compiled_video_template = (
        ROOT / "templates/compiled-video-prompt.md"
    ).read_text(encoding="utf-8")
    for marker in [
        "任务与输出",
        "素材绑定",
        "STYLE LOCK｜仅VID-xx",
        "摄影合同",
        "场景、人物与空间",
        "表演与生命感",
        "时间轴",
        "环境光与人物光",
        "色卡与调色",
        "妆造连续性",
        "声音与混音",
        "尾帧合同",
        "高风险负面约束",
        "REFERENCE-ONLY COLOR",
        "PANEL-ID-CLEAN",
        "PAGE/PANEL-REVIEW",
        "--character-ref CHAR-ID=<source>",
        "--require-character CHAR-ID",
    ]:
        if marker not in compiled_video_template:
            fail(f"compiled video prompt template missing marker: {marker}")

    core_terms = [
        "原台词",
        "必要人物",
        "连续性",
        "尾帧",
        "无BGM",
        "3D国漫",
        "真人影视级",
        "状态账本",
        "真实感门槛",
        "剧情分析",
        "分镜形式决策",
        "角色设计与注册",
        "镜头拆解与取舍",
        "路线规划",
        "详细分镜图",
        "提示词编译",
        "智能宫格",
        "镜头序号",
        "Seedance 2.0",
        "角色差异化",
        "多视角设计",
        "永久角色ID",
        "独立参考图编号",
        "视觉资产与视频执行门槛",
        "角色板待生成",
        "分镜图待生成",
        "高度相似",
        "导演知识库路由（仅供参考）",
        "不要一次加载全部知识库",
        "真一镜到底",
        "伪一镜到底",
        "以当前一条4–15秒视频为分镜计算单元",
        "最长按15秒封顶",
        "逐镜起止时间",
        "定点修订与重生成",
        "AWAITING_USER",
        "REVIEW_REQUIRED",
        "多人格斗、动作设计与武术套路",
        "FTR-ID",
        "排队等待攻击",
        "合格动作指导/特技协调员",
        "九部门导演会审与视频提示词编译",
        "世界坐标",
        "摄影机坐标",
        "屏幕坐标",
        "STYLE LOCK",
        "STRICT-N",
        "REFERENCE-ONLY COLOR",
        "templates/color-palette-board.md",
        "templates/compiled-video-prompt.md",
    ]
    for term in core_terms:
        if term not in skill:
            fail(f"SKILL.md missing core rule: {term}")

    knowledge_index = (ROOT / KNOWLEDGE_FILES[0]).read_text(encoding="utf-8")
    for marker in [
        "使用优先级",
        "按任务读取",
        "调用约束",
        "不要一次读取全部资料",
        "当前官方能力",
        "13字段分镜大表",
        "一镜到底",
    ]:
        if marker not in knowledge_index:
            fail(f"knowledge index missing routing boundary: {marker}")

    for relative_path in KNOWLEDGE_FILES:
        filename = Path(relative_path).name
        if filename not in skill:
            fail(f"SKILL.md must link knowledge file directly: {filename}")

    for relative_path in KNOWLEDGE_FILES[1:]:
        filename = Path(relative_path).name
        if filename not in knowledge_index:
            fail(f"knowledge index missing file: {filename}")

    for relative_path in KNOWLEDGE_FILES[1:]:
        reference_text = (ROOT / relative_path).read_text(encoding="utf-8")
        for marker in ["仓库接入说明", "## 文档导航"]:
            if marker not in reference_text:
                fail(
                    f"knowledge reference missing advisory structure in {relative_path}: {marker}"
                )

    seedance_knowledge = (
        ROOT / "references/knowledge-13-seedance-2-guide.md"
    ).read_text(encoding="utf-8")
    for marker in [
        "官方核验摘要",
        "最多 9 张图片",
        "3 段视频",
        "3 段音频",
        "直接参考文字分镜",
        "当前生成端为准",
    ]:
        if marker not in seedance_knowledge:
            fail(f"Seedance 2.0 knowledge missing verified boundary: {marker}")

    knowledge_boundaries = {
        "references/knowledge-16-shot-table-schema.md": [
            "13 个字段",
            "Shot_ID",
            "USE / REFERENCE-ONLY / SKIP",
        ],
        "references/knowledge-17-shot-table-case-study.md": [
            "局部案例摘录",
            "案例隔离",
            "不作为“完整全表”",
        ],
        "references/knowledge-18-state-change-tracking.md": [
            "永久 `CHAR-ID`",
            "block_end_snapshot",
            "概念伪代码",
        ],
        "references/knowledge-19-advanced-camera-techniques.md": [
            "可执行性闸门",
            "不得为了炫技",
            "拆镜",
        ],
        "references/knowledge-20-seedance-advanced-shot-templates.md": [
            "模板不是能力承诺",
            "永久 `CHAR-ID`",
            "CAM 节点",
        ],
        "references/knowledge-21-long-take-guide.md": [
            "真一镜到底",
            "伪一镜到底",
            "4–15 秒",
        ],
        "references/knowledge-22-seedance-long-take-templates.md": [
            "CAM 节点",
            "block_end_snapshot",
            "末帧锚点",
        ],
    }
    for relative_path, markers in knowledge_boundaries.items():
        reference_text = (ROOT / relative_path).read_text(encoding="utf-8")
        for marker in markers:
            if marker not in reference_text:
                fail(f"knowledge reference missing safety boundary in {relative_path}: {marker}")

    single_example = (ROOT / "examples/example-output-single.md").read_text(
        encoding="utf-8"
    )
    for marker in [
        "剧情分析",
        "分镜形式决策",
        "镜头使用清单",
        "USE",
        "SKIP",
        "角色多视角设计",
        "角色身份注册表",
        "执行素材绑定清单",
        "详细分镜图",
        "CHAR-001",
        "CAM-A0",
        "导演方案（审阅用，不粘贴到生成器）",
        "可复制图片提示词",
        "可复制视频提示词",
        "摄影与物理合同",
        "固定服装",
        "T_video=15.0s",
        "Δt=5.0s",
    ]:
        if marker not in single_example:
            fail(f"single example missing field: {marker}")

    multi_example = (ROOT / "examples/example-output-multi-clip.md").read_text(
        encoding="utf-8"
    )
    for marker in [
        "全局剧情分析",
        "分镜形式决策",
        "镜头使用清单",
        "USE",
        "REFERENCE-ONLY",
        "SKIP",
        "全局角色多视角设计",
        "全局角色身份注册表",
        "全局素材注册表",
        "本条执行素材绑定清单",
        "全局详细分镜图",
        "CHAR-001",
        "全局声音规则",
        "全局摄影与物理规则",
        "转场类型",
        "状态账本更新",
        "可复制视频提示词",
        "负面约束",
        "REFERENCE-ONLY OVERVIEW",
        "VID-01｜T_video=8.0s",
        "VID-02｜T_video=12.0s",
        "不占独立时长",
    ]:
        if marker not in multi_example:
            fail(f"multi example missing field: {marker}")

    acceptance_cases = (ROOT / "tests/acceptance-cases.md").read_text(encoding="utf-8")
    for marker in [
        "对白过长且明确禁止拆分",
        "剧情分析、自适应分镜与多人差异化",
        "双胞胎例外",
        "智能宫格",
        "AI可辨识运镜箭头路线",
        "独立角色板与身份绑定",
        "多段转向运镜路线",
        "四种分镜形式的镜头取舍",
        "有依据的换场",
        "匹配剪辑或声音桥",
        "镜头复杂度过载",
        "模式隔离",
        "平台能力未知",
        "导演知识库按需调用",
        "Seedance 2.0分镜参考绑定",
        "13字段分镜大表扩展",
        "高难度镜头可执行性闸门",
        "一镜到底适用与真假标注",
        "伪一镜到底接缝连续性",
        "4–15秒自适应分镜板与逐镜时间",
        "连续多条逐条分板",
        "角色、分镜页与API图片顺序绑定",
        "指定图片不满意并先审阅提示词",
        "指定视频时间段不满意并控制影响范围",
        "一对三动作场面的可读并发",
        "武术套路与人物背景一致",
        "3D多人兵器动作的碰撞与身份锁定",
        "高风险动作只路由专业部门",
        "跨VID STYLE LOCK污染",
        "摄影与世界光源冲突",
        "严格色卡生成、标注与视频引用",
        "环境光、人物光与妆造协同",
        "短时长变形、对白和声音过载",
        "无人声、哼唱与BGM互斥",
        "会审后唯一视频提示词",
        "复合分镜板文字与画面分离",
        "长提示词重复与界面残留优化",
        "参考作品按职能转译",
        "宣传画质词与幻想主体兼容",
        "双层分镜、单格选择与制作路线剔除",
        "视频请求强制使用全部角色参考图",
    ]:
        if marker not in acceptance_cases:
            fail(f"acceptance cases missing boundary: {marker}")

    quality_checklist = (ROOT / "references/quality-checklist.md").read_text(
        encoding="utf-8"
    )
    for marker in [
        "当前条4–15秒总时长",
        "每张执行分镜板只对应一个VID",
        "0.0–T_video",
        "单镜时长Δt",
        "REFERENCE-ONLY OVERVIEW",
        "定点修订与重生成",
        "稳定资产ID",
        "明确“继续生成”",
        "多人格斗、动作设计与武术套路",
        "FTR-ID → CHAR-ID",
        "枪械、爆破、火焰、车辆、高坠、钢丝、动物和真实刃具",
        "九部门导演会审与视频提示词",
        "REFERENCE-ONLY COLOR",
        "GUIDED或STRICT-N",
        "不渲染色块、文字、HEX或版式",
        "PANEL-ID-CLEAN",
        "CLEAN与REVIEW层",
        "--character-ref CHAR-ID=<source>",
        "角色参考图强绑定",
    ]:
        if marker not in quality_checklist:
            fail(f"quality checklist missing storyboard timing boundary: {marker}")

    workflow = (ROOT / ".github/workflows/validate.yml").read_text(encoding="utf-8")
    for marker in [
        "actions/checkout@v6",
        "actions/setup-python@v6",
        "python -m unittest discover",
        "doctor",
        "--dry-run",
        "build_skill_package.py",
        "python scripts/validate_skill.py",
    ]:
        if marker not in workflow:
            fail(f"validation workflow missing step: {marker}")

    bandit_workflow = (ROOT / ".github/workflows/bandit.yml").read_text(
        encoding="utf-8"
    )
    for marker in [
        "actions/checkout@v6",
        "python-bandit-scan@",
        "exit_zero: false",
        "path: scripts",
    ]:
        if marker not in bandit_workflow:
            fail(f"Bandit workflow missing fail-closed setting: {marker}")
    if "exit_zero: true" in bandit_workflow:
        fail("Bandit workflow must not hide security findings with exit_zero: true")

    codeql_workflow = (ROOT / ".github/workflows/codeql.yml").read_text(
        encoding="utf-8"
    )
    for marker in [
        "actions/checkout@v6",
        "github/codeql-action/init@v4",
        "github/codeql-action/analyze@v4",
    ]:
        if marker not in codeql_workflow:
            fail(f"CodeQL workflow missing current action: {marker}")

    api_client = (ROOT / "scripts/seedance_client.py").read_text(encoding="utf-8")
    for marker in [
        "ARK_API_KEY",
        "SEEDANCE_MODEL",
        "--dry-run",
        "return_last_frame",
        "video_url",
        "asset://asset-id",
        "reference_image",
        "math.isfinite",
        "list_tasks",
        "filter.task_ids",
        "build_doctor_report",
        '"doctor"',
        '"--remote"',
        "--character-ref",
        "--require-character",
        "build_character_bound_content",
        "Missing required character reference image(s)",
    ]:
        if marker not in api_client:
            fail(f"API client missing contract marker: {marker}")

    runtime = (ROOT / "references/runtime-orchestration.md").read_text(encoding="utf-8")
    for marker in [
        "Codex",
        "OpenClaw",
        "分镜形式决策",
        "角色设计与注册",
        "状态、镜头与九部门会审",
        "详细分镜图",
        "执行素材清单",
        "--dry-run",
        "doctor --remote",
        "定点修订",
        "AWAITING_USER",
        "不得无上限自动重试",
        "九部门会审",
        "templates/compiled-video-prompt.md",
        "REFERENCE-ONLY COLOR",
        "单格选择与导演编译",
        "PANEL-ID-CLEAN",
        "--character-ref CHAR-ID=URL",
        "--require-character CHAR-ID",
    ]:
        if marker not in runtime:
            fail(f"runtime orchestration missing boundary: {marker}")

    prompt_compiler = (ROOT / "references/prompt-compiler.md").read_text(
        encoding="utf-8"
    )
    for marker in [
        "CHAR-xxx",
        "USE",
        "REFERENCE-ONLY",
        "SKIP",
        "分镜到视频提示词的编译",
        "按时间排序的自然语言运镜",
        "角色、分镜与API素材绑定",
        "九部门会审到视频提示词",
        "提示词卫生检查",
        "templates/compiled-video-prompt.md",
        "长提示词优化流水线",
        "语句级压缩",
        "输出参数与创作描述隔离",
        "优化后差异摘要",
        "强电影质感编译",
        "人物生命感编译",
        "宫格单格选择与路线层剥离",
        "PANEL-ID-CLEAN",
    ]:
        if marker not in prompt_compiler:
            fail(f"prompt compiler missing execution rule: {marker}")

    continuity = (ROOT / "references/continuity-rules.md").read_text(encoding="utf-8")
    for marker in ["永久角色ID", "独立角色板", "摄影机路线最终节点", "参考图编号"]:
        if marker not in continuity:
            fail(f"continuity rules missing identity/route field: {marker}")

    api_contract = (ROOT / "references/seedance-api.md").read_text(encoding="utf-8")
    for marker in [
        "执行素材清单",
        "USE",
        "REFERENCE-ONLY",
        "SKIP",
        "独立角色板",
        "dry-run",
        "asset://",
        "reference_image",
        "不立即重建",
        "定点重生成",
        "新候选任务",
        "REVIEW_REQUIRED",
        "REFERENCE-ONLY COLOR",
        "文字PAL合同",
        "PANEL-ID-CLEAN",
        "PAGE/PANEL-REVIEW",
    ]:
        if marker not in api_contract:
            fail(f"Seedance API contract missing material filter: {marker}")

    agent_integration = (ROOT / "docs/agent-integration.md").read_text(encoding="utf-8")
    for marker in [
        "执行素材清单",
        "独立角色板",
        "永久ID",
        "CAM节点",
        "SKIP",
        "宿主工具映射",
        "doctor --remote",
        "REFERENCE-ONLY COLOR",
        "文字PAL合同",
        "PANEL-ID",
        "PAGE/PANEL-REVIEW",
    ]:
        if marker not in agent_integration:
            fail(f"agent integration missing execution boundary: {marker}")

    package_builder = (ROOT / "scripts/build_skill_package.py").read_text(
        encoding="utf-8"
    )
    for marker in [
        "runtime_files",
        "SKILL.md",
        '"agents" / "openai.yaml"',
        "seedance_client.py",
        "FIXED_TIMESTAMP",
        "sha256",
    ]:
        if marker not in package_builder:
            fail(f"minimal package builder missing contract marker: {marker}")

    targeted_regeneration = (
        ROOT / "references/targeted-regeneration.md"
    ).read_text(encoding="utf-8")
    for marker in [
        "稳定定位",
        "修订单",
        "先提示词，后生成",
        "最小重生成单位",
        "依赖影响",
        "候选验收与版本提升",
        "VIDEO-VID-02",
        "SUPERSEDED",
    ]:
        if marker not in targeted_regeneration:
            fail(f"targeted regeneration contract missing marker: {marker}")

    multi_fighter_action = (
        ROOT / "references/multi-fighter-action-design.md"
    ).read_text(encoding="utf-8")
    for marker in [
        "模块边界",
        "动作角色图",
        "空间拓扑与并发控制",
        "影视动作节拍",
        "武术套路影视化",
        "叙事化套路短句库",
        "镜头与剪辑",
        "双模式专项",
        "输出合同",
        "行动令牌",
        "NO-CONTACT",
        "CHEATED-CONTACT",
        "templates/multi-fighter-action.md",
    ]:
        if marker not in multi_fighter_action:
            fail(f"multi-fighter action reference missing marker: {marker}")

    martial_arts_sources = (
        ROOT / "references/martial-arts-action-sources.md"
    ).read_text(encoding="utf-8")
    for marker in [
        "IWUF",
        "Safety Bulletin #4",
        "Actsafe",
        "PubMed",
        "不复制竞技计分",
        "不是现场安全认证",
    ]:
        if marker not in martial_arts_sources:
            fail(f"martial arts action sources missing boundary: {marker}")

    department_review = (
        ROOT / "references/cinematic-department-review.md"
    ).read_text(encoding="utf-8")
    for marker in [
        "模块边界",
        "唯一事实与作用域",
        "三套坐标必须分离",
        "九部门会审顺序",
        "视频调色",
        "化妆",
        "人物妆造",
        "听觉构造",
        "调音",
        "时间与复杂度闸门",
        "电影质感与人物生命感闸门",
        "冲突闸门",
        "双模式专项",
        "输出合同",
        "PERF-ID",
        "templates/color-palette-board.md",
        "templates/compiled-video-prompt.md",
    ]:
        if marker not in department_review:
            fail(f"department review reference missing marker: {marker}")

    openai_yaml = (ROOT / "agents/openai.yaml").read_text(encoding="utf-8")
    for marker in [
        "display_name:",
        "short_description:",
        "default_prompt:",
        "$seedance-cinemanga-director",
    ]:
        if marker not in openai_yaml:
            fail(f"agents/openai.yaml missing field: {marker}")

    forbidden_repository_strings = [
        "why200212200212" + "-cmyk",
        "sk" + "lii",
        "C:\\Users\\AS\\Desktop\\AI导演智能体开发",
    ]
    for path in ROOT.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in {
            ".md",
            ".yaml",
            ".yml",
            ".py",
            ".txt",
        }:
            continue
        text = path.read_text(encoding="utf-8")
        for forbidden in forbidden_repository_strings:
            if forbidden in text:
                fail(
                    f"obsolete repository string in {path.relative_to(ROOT)}: {forbidden}"
                )

    stale_seedance_claims = {
        "references/knowledge-13-seedance-2-guide.md": ["4-16秒", "最高1080p / 2K"],
        "references/knowledge-15-video-tool-comparison.md": [
            "| **最大分辨率** | 2K |",
            "| **最长时长** | 16s |",
        ],
    }
    for relative_path, stale_claims in stale_seedance_claims.items():
        text = (ROOT / relative_path).read_text(encoding="utf-8")
        for stale_claim in stale_claims:
            if stale_claim in text:
                fail(
                    f"stale Seedance 2.0 platform claim in {relative_path}: {stale_claim}"
                )

    png_hashes: dict[str, list[str]] = {}
    for path in (ROOT / "assets").glob("*.png"):
        data = path.read_bytes()
        if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
            fail(f"invalid PNG header: {path.relative_to(ROOT)}")
        width, height = struct.unpack(">II", data[16:24])
        if width == 0 or height == 0:
            fail(f"invalid PNG dimensions: {path.relative_to(ROOT)}")
        digest = hashlib.sha256(data).hexdigest()
        png_hashes.setdefault(digest, []).append(path.name)
    duplicate_groups = [names for names in png_hashes.values() if len(names) > 1]
    if duplicate_groups:
        fail(
            "duplicate PNG content: "
            + "; ".join(", ".join(names) for names in duplicate_groups)
        )

    svg_markers = {
        "assets/cinematic-department-review-system.svg": [
            "CINEMATIC PROMPT COMPILER",
            "DIRECTOR / PERF",
            "09 MIXING",
            "EXECUTABLE VIDEO PROMPT",
        ],
        "assets/color-palette-reference-example.svg": [
            "STRICT-13",
            "#F0B670",
            "#4FC3D9",
            "REFERENCE-ONLY COLOR",
        ],
        "assets/palette-neon-dressing-room-example.svg": [
            "GUIDED-10",
            "#A23C8E",
            "SKIN PROTECTION",
            "REFERENCE-ONLY COLOR",
        ],
        "assets/palette-palace-night-example.svg": [
            "STRICT-10",
            "#6E2820",
            "STRICT COLOR CONTRACT",
            "REFERENCE-ONLY COLOR",
        ],
        "assets/palette-mojia-flight-example.svg": [
            "STRICT-12",
            "#1F2840",
            "INVITATION",
            "REFERENCE-ONLY COLOR",
        ],
        "assets/shot-contract-lighting-blocking-example.svg": [
            "SHOT CONTRACT",
            "WORLD PLAN",
            "人物光",
            "PERF-CHAR-A",
        ],
    }
    for relative_path, markers in svg_markers.items():
        path = ROOT / relative_path
        try:
            ET.parse(path)
        except ET.ParseError as exc:
            fail(f"invalid SVG XML: {relative_path}: {exc}")
        text = path.read_text(encoding="utf-8")
        for marker in markers:
            if marker not in text:
                fail(f"SVG example missing marker: {relative_path}: {marker}")

    link_pattern = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
    for path in ROOT.rglob("*.md"):
        text = path.read_text(encoding="utf-8")
        for raw_target in link_pattern.findall(text):
            target = raw_target.split("#", 1)[0]
            if not target or re.match(r"^(?:https?://|mailto:)", target):
                continue
            if not (path.parent / target).exists():
                fail(
                    f"broken local Markdown link in {path.relative_to(ROOT)}: {target}"
                )

    for path in ROOT.rglob("*.md"):
        text = path.read_text(encoding="utf-8")
        if "\t" in text:
            fail(f"tab character found in {path.relative_to(ROOT)}")
        if "\ufffd" in text:
            fail(f"Unicode replacement character found in {path.relative_to(ROOT)}")

    print("PASS: Seedance Cinemanga Director skill structure is valid.")


if __name__ == "__main__":
    main()
