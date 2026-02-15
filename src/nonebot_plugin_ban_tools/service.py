"""纯业务逻辑：不依赖 NoneBot 运行时的工具函数与服务。"""

from __future__ import annotations

import json
import random
import re
import time as _time
from collections import Counter
from pathlib import Path

import jionlp as jio

from .config import plugin_config

# region 时间解析

_DEFAULT_DURATION = 300  # 默认 5 分钟
_MAX_DURATION = 2_591_940  # OneBot 协议禁言上限（~30 天）

_DELTA_KEYS_TO_SECONDS: dict[str, int] = {
    "year": 365 * 86400,
    "month": 30 * 86400,
    "day": 86400,
    "hour": 3600,
    "minute": 60,
    "second": 1,
}

# 英文单位快速匹配
_ENGLISH_UNIT_RE = re.compile(r"^(\d+)\s*(s|min|h|d|M)$")
_ENGLISH_UNIT_MAP: dict[str, int] = {
    "s": 1,
    "min": 60,
    "h": 3600,
    "d": 86400,
    "M": 2_592_000,
}


def _delta_to_seconds(delta: dict[str, float] | list[dict[str, float]]) -> int:
    """将 JioNLP time_delta 结果转换为秒数。

    Args:
        delta: ``parse_time`` 返回的 ``time`` 字段，可能是单个字典或列表。

    Returns:
        总时长（秒）。
    """
    if isinstance(delta, list):
        delta = delta[0] if delta else {}
    return int(sum(v * _DELTA_KEYS_TO_SECONDS.get(k, 0) for k, v in delta.items()))


def parse_duration(text: str) -> int:
    """从时间文本中解析时长（秒）。

    支持中文时间表达（通过 JioNLP ``parse_time``）和英文缩写
    （``s`` / ``min`` / ``h`` / ``d`` / ``M``）。

    Args:
        text: 命令参数纯文本，可能包含时间表达和其他内容。

    Returns:
        时长（秒），范围 ``[60, 2_591_940]``；无法解析时返回 300。
    """
    text = text.strip()
    if not text:
        return _DEFAULT_DURATION

    token = text.split()[0]

    # 英文单位快速路径
    eng_match = _ENGLISH_UNIT_RE.match(token)
    if eng_match:
        num = int(eng_match.group(1))
        unit = _ENGLISH_UNIT_MAP[eng_match.group(2)]
        return max(60, min(num * unit, _MAX_DURATION))

    # JioNLP 中文时间解析
    try:
        result = jio.parse_time(
            token,
            time_type="time_delta",
            time_base=_time.time(),
        )
        if result and result.get("type") == "time_delta":
            total = _delta_to_seconds(result["time"])
            if total > 0:
                return max(60, min(total, _MAX_DURATION))
    except Exception:
        pass

    return _DEFAULT_DURATION


# endregion

# region 禁言抽卡


def _format_mute_time(time_mins: int, stars: int) -> str:
    """格式化禁言时间和星级为展示字符串。

    Args:
        time_mins: 禁言时长（分钟）。
        stars: 星级。

    Returns:
        格式化后的字符串，例如 ``"10分钟 ⭐⭐⭐"``。
    """
    star_display = "⭐" * stars if stars > 0 else ""
    if time_mins == 0:
        return f"miss {star_display}".strip()
    if time_mins == 1440:
        return f"1天 {star_display}".strip()
    if time_mins == 43200:
        return f"1个月 {star_display}".strip()
    return f"{time_mins}分钟 {star_display}".strip()


def roll_mute(n: int) -> tuple[int, str]:
    """执行禁言抽卡。

    Args:
        n: 抽取次数。

    Returns:
        (禁言总时长秒数, 结果展示文本) 的元组。
    """
    config = plugin_config.mute_roll_config
    rolls = random.choices(
        config,
        weights=[item.prob for item in config],
        k=n,
    )
    total_mins = sum(item.time_mins for item in rolls)

    if n == 200:
        # 一井：汇总显示
        title = f"禁言一井（{n}连）结果如下"
        roll_counts = Counter(item.time_mins for item in rolls)
        lines = [title]
        for time_mins in sorted(roll_counts):
            count = roll_counts[time_mins]
            stars = next(
                (x.stars for x in config if x.time_mins == time_mins),
                0,
            )
            lines.append(f"{_format_mute_time(time_mins, stars)} ×{count}")
        lines.append("保底:1天 ⭐⭐⭐⭐⭐⭐")
        total_mins += 1440
        msg = "\n".join(lines)
    else:
        title = "禁言单抽结果如下" if n == 1 else f"禁言{n}连结果如下"
        lines = [title]
        for item in rolls:
            lines.append(_format_mute_time(item.time_mins, item.stars))
        msg = "\n".join(lines)

    total_mins = min(total_mins, 43199)
    return total_mins * 60, msg


# endregion

# region 名单管理

_namelist_path = Path("data") / "Focus_namelist.json"
_namelist: dict[str, dict[str, int]] = {}

if _namelist_path.exists():
    _namelist = json.loads(_namelist_path.read_text(encoding="utf-8"))


def save_namelist() -> None:
    """将名单数据持久化到磁盘。"""
    _namelist_path.parent.mkdir(parents=True, exist_ok=True)
    _namelist_path.write_text(
        json.dumps(_namelist, ensure_ascii=False, indent=4),
        encoding="utf-8",
    )


def get_namelist() -> dict[str, dict[str, int]]:
    """获取名单数据的引用。

    Returns:
        按群号索引的名单字典 ``{group_id: {name: qq}}``。
    """
    return _namelist


# endregion

# endregion
