"""命令注册与事件处理。"""

from __future__ import annotations

import random
import time

from nonebot import logger
from nonebot.adapters.onebot.v11 import (
    GROUP_ADMIN,
    GROUP_OWNER,
    ActionFailed,
    Bot,
    GroupMessageEvent,
    Message,
)
from nonebot.matcher import Matcher
from nonebot.params import CommandArg
from nonebot.permission import SUPERUSER
from nonebot.plugin.on import on_command
from nonebot.rule import to_me

from .dependencies import get_message_at, is_bot_admin, is_sender_admin, mute_user
from .service import (
    get_namelist,
    parse_duration,
    roll_mute,
    save_namelist,
)

# region 名单管理

add_namelist = on_command(
    "添加名单",
    rule=to_me(),
    permission=SUPERUSER | GROUP_ADMIN | GROUP_OWNER,
    priority=20,
)


@add_namelist.handle()
async def handle_add_namelist(
    event: GroupMessageEvent,
    arg: Message = CommandArg(),
) -> None:
    """处理添加名单命令：将 @用户 与别名绑定。"""
    group_id = str(event.group_id)
    at_list = get_message_at(event)
    names = arg.extract_plain_text().strip().split()
    namelist = get_namelist()
    if len(at_list) == len(names):
        namelist.setdefault(group_id, {})
        for name, qq in zip(names, at_list, strict=True):
            namelist[group_id][name] = qq
        save_namelist()
        await add_namelist.finish("已添加")


# endregion

# region 快捷禁言 / 解禁

ban = on_command(
    "禁言",
    aliases={"口他", "禁他", "口她", "禁她", "踩他", "踩她"},
    permission=SUPERUSER | GROUP_ADMIN | GROUP_OWNER,
    priority=20,
)


@ban.handle()
async def handle_ban(
    bot: Bot,
    event: GroupMessageEvent,
    arg: Message = CommandArg(),
) -> None:
    """处理禁言命令：解析时长并执行禁言。"""
    t = parse_duration(arg.extract_plain_text())

    at_list = get_message_at(event)
    group_id = str(event.group_id)
    namelist = get_namelist()
    namelist.setdefault(group_id, {})
    words = arg.extract_plain_text().strip().split()
    for name in words:
        user = namelist[group_id].get(name)
        if user:
            at_list.append(user)

    if not at_list:
        await ban.finish("请@要禁言的成员或昵称")

    try:
        for user_id in at_list:
            await bot.set_group_ban(
                group_id=event.group_id,
                user_id=user_id,
                duration=t,
            )
    except ActionFailed:
        await ban.finish("似乎禁言不了呢")
    else:
        await ban.finish(
            message=Message(
                f"[CQ:at,qq={at_list[-1]}] 被本大人禁言了，"
                f"{random.choice(['好好反省吧！', '还能说话吗', 'zakozako~'])}"
            ),
        )


amnesty = on_command(
    "解禁",
    permission=SUPERUSER | GROUP_ADMIN | GROUP_OWNER,
    priority=20,
)


@amnesty.handle()
async def handle_amnesty(
    bot: Bot,
    event: GroupMessageEvent,
    arg: Message = CommandArg(),
) -> None:
    """处理解禁命令：解除指定用户的禁言。"""
    user_ids = get_message_at(event)
    group_id = str(event.group_id)
    namelist = get_namelist()
    namelist.setdefault(group_id, {})
    codes = arg.extract_plain_text().strip().split()
    for code in codes:
        user = namelist[group_id].get(code)
        if user:
            user_ids.append(user)

    if not user_ids:
        await amnesty.finish("请@要解除禁言的成员或昵称")

    try:
        for user_id in user_ids:
            await bot.set_group_ban(
                group_id=event.group_id,
                user_id=user_id,
                duration=0,
            )
        await amnesty.finish(
            Message(f"[CQ:at,qq={user_ids[-1]}] 你自由了，还不快感谢本大人！"),
        )
    except ActionFailed:
        await amnesty.finish("似乎解禁不了呢")


# endregion

# region 禁言列表

ban_list = on_command("禁言列表", block=True)


@ban_list.handle()
async def handle_ban_list(bot: Bot, event: GroupMessageEvent) -> None:
    """展示当前群内被禁言的成员及剩余时间。"""
    shut_list = await bot.get_group_shut_list(group_id=event.group_id)
    if not shut_list:
        await ban_list.finish("当前没有人被禁言！")

    group_id = str(event.group_id)
    namelist = get_namelist()
    namelist.setdefault(group_id, {})
    user_to_name = {uid: name for name, uid in namelist[group_id].items()}

    now = time.time()
    lines = ["当前禁言列表："]

    for member in shut_list:
        user_id = int(member.get("uin"))

        if user_id in user_to_name:
            display = user_to_name[user_id]
        elif cardname := member.get("cardName"):
            display = cardname
        else:
            display = member.get("nick", str(user_id))

        remaining = int(member.get("shutUpTime", 0) - now)
        days, remaining = divmod(remaining, 86400)
        hours, remaining = divmod(remaining, 3600)
        minutes = remaining // 60

        parts: list[str] = []
        if days > 0:
            parts.append(f"{days}天")
        if hours > 0 or days > 0:
            parts.append(f"{hours}小时")
        if minutes > 0 or hours > 0 or days > 0:
            parts.append(f"{minutes}分钟")

        lines.append(f"• {display}: {''.join(parts)}")

    await ban_list.finish("\n".join(lines))


unban_all = on_command(
    "解禁全部",
    aliases={"解禁all"},
    permission=SUPERUSER | GROUP_ADMIN | GROUP_OWNER,
    priority=15,
    block=True,
)


@unban_all.handle()
async def handle_unban_all(bot: Bot, event: GroupMessageEvent) -> None:
    """解除当前群内所有成员的禁言。"""
    try:
        shut_list = await bot.get_group_shut_list(group_id=event.group_id)
        if not shut_list:
            await unban_all.finish("当前没有人被禁言哦")
        for member in shut_list:
            user_id = int(member.get("uin"))
            await bot.set_group_ban(
                group_id=event.group_id,
                user_id=user_id,
                duration=0,
            )
        await unban_all.finish("已解禁所有被禁言的成员！")
    except ActionFailed:
        await unban_all.finish("似乎解禁不了呢")


# endregion

# region 禁言抽卡

mute_roll_1 = on_command(cmd="禁言单抽", priority=3, block=True)
mute_rolls_10 = on_command(cmd="禁言十连", priority=3, block=True)
mute_rolls_200 = on_command(cmd="禁言一井", priority=3, block=True)


async def _handle_mute_roll(
    bot: Bot,
    matcher: Matcher,
    event: GroupMessageEvent,
    n: int,
) -> None:
    """禁言抽卡通用处理。

    Args:
        bot: Bot 实例。
        matcher: 当前 Matcher。
        event: 群消息事件。
        n: 抽取次数。
    """
    mute_time, msg = roll_mute(n)
    await matcher.send(msg)

    if not await is_bot_admin(bot, event.group_id):
        await matcher.finish("咱没有管理呢qwq")
    if is_sender_admin(event):
        await matcher.finish("是管理员就嗯玩是吧？")

    if event.sender.user_id is None:
        await matcher.finish("无法获取用户ID")

    try:
        await mute_user(bot, event.group_id, event.sender.user_id, mute_time)
    except ActionFailed:
        await matcher.finish("出错啦，这次让你跑掉了~")


@mute_roll_1.handle()
async def handle_roll_1(
    bot: Bot,
    matcher: Matcher,
    event: GroupMessageEvent,
) -> None:
    await _handle_mute_roll(bot, matcher, event, 1)


@mute_rolls_10.handle()
async def handle_roll_10(
    bot: Bot,
    matcher: Matcher,
    event: GroupMessageEvent,
) -> None:
    await _handle_mute_roll(bot, matcher, event, 10)


@mute_rolls_200.handle()
async def handle_roll_200(
    bot: Bot,
    matcher: Matcher,
    event: GroupMessageEvent,
) -> None:
    await _handle_mute_roll(bot, matcher, event, 200)


# endregion

# region 禁言轮盘

_roulette_bullet: dict[int, int] = {}  # group_id -> 子弹位置 (1-6)
_roulette_shot: dict[int, int] = {}  # group_id -> 已开枪次数


async def _roulette_ready(bot: Bot, event: GroupMessageEvent) -> bool:
    """检查当前群是否有正在进行的轮盘游戏。"""
    return _roulette_bullet.get(event.group_id, 0) > 0


ban_game = on_command("禁言轮盘", priority=5)


@ban_game.handle()
async def handle_ban_game(event: GroupMessageEvent) -> None:
    """开始或重置禁言轮盘游戏。"""
    _roulette_shot[event.group_id] = 0
    if _roulette_bullet.get(event.group_id, 0):
        _roulette_bullet[event.group_id] = random.randint(1, 6)
        await ban_game.finish("重新装弹！")
    else:
        _roulette_bullet[event.group_id] = random.randint(1, 6)
        tips = [
            "这个游戏非常简单，只需要几种道具：一把左轮，一颗子弹，以及愿意跟你一起玩的人。",
            "拿起这把左轮，对着自己的脑袋扣动扳机。如果安然无恙，继续游戏。",
            '对着自己，扣动扳机。如果你是六分之一的"幸运儿"，那么恭喜你，游戏结束。',
            '等等......好像有点不对劲？不过好在"幸运儿"永远没有机会开口说话并诉说游戏的邪恶了',
            "这个游戏非常公平，因为左轮最大的优点就是——不会卡壳",
            "小提示：每次开枪之前可以重新拨动滚轮哦",
        ]
        await ban_game.finish(
            "游戏开始！\n" + random.choice(tips) + "\n发送'开枪'或's'射击",
        )


reload_cmd = on_command(
    "重新装弹",
    permission=_roulette_ready,
    aliases={"拨动滚轮"},
    priority=4,
    block=True,
)


@reload_cmd.handle()
async def handle_reload(event: GroupMessageEvent) -> None:
    """重新装弹，随机化子弹位置。"""
    _roulette_shot[event.group_id] = 0
    _roulette_bullet[event.group_id] = random.randint(1, 6)
    tips = [
        "随着金属轮清脆的转动声，子弹重新排列。",
        "——依旧没有人知道子弹的位置。",
        "也许...没有人知道子弹的位置。",
        "拿起这把左轮，对着自己的脑袋扣动扳机。如果安然无恙，继续游戏。",
        "小提示：开枪之前，你还可以继续拨动滚轮哦",
    ]
    await reload_cmd.finish("重新装弹！\n" + random.choice(tips))


shot = on_command(
    "开枪",
    aliases={"s"},
    permission=_roulette_ready,
    priority=4,
    block=True,
)


@shot.handle()
async def handle_shot(bot: Bot, event: GroupMessageEvent) -> None:
    """扣动扳机：判定是否中弹并执行禁言。"""
    gid = event.group_id
    _roulette_shot[gid] = _roulette_shot.get(gid, 0) + 1

    if _roulette_shot[gid] == _roulette_bullet[gid]:
        _roulette_bullet[gid] = 0
        _roulette_shot[gid] = 0
        try:
            await bot.set_group_ban(
                group_id=gid,
                user_id=event.user_id,
                duration=random.randint(1, 10) * 60,
            )
        except Exception:
            await shot.finish(
                "Bang! 远处传来了一声巨响，但你什么事也没有",
                at_sender=True,
            )
        await shot.finish("中弹！游戏结束。", at_sender=True)
    else:
        remaining = _roulette_bullet[gid] - _roulette_shot[gid]
        tips = [
            "——传来一声清脆的金属碰撞声。\n"
            "没有人知道子弹的位置。可是不论它转到了哪里，总是要响的。",
            "恭喜你，安然无恙......但是下一次还会这么幸运吗？",
            '显然你不是这六分之一的"幸运儿"。但是好消息是，游戏还在继续。',
            "咔的一声，撞针敲击到空仓上。——你还安全地活着。",
            "你的运气不错。祝你好运。",
            "小提示：每次开枪之前可以重新拨动滚轮哦",
            f"偷偷告诉你，如果没有拨动滚轮的话，接下来第{remaining}发是子弹的位置。",
            f"偷偷告诉你，如果没有拨动滚轮的话，"
            f"{'下回合将游戏结束。' if remaining == 1 else '下一发是空的。'}",
            f"拨动滚轮时，你看到了，第{_roulette_bullet[gid]}发是子弹的位置。",
            f"撞针发出的清脆金属声。自从上次拨动滚轮，"
            f"这已经是第{_roulette_shot[gid]}发空枪了。",
        ]
        await shot.finish("继续！\n" + random.choice(tips))


# endregion

# region 天弃之子

random_ban = on_command(
    "天弃之子",
    permission=SUPERUSER | GROUP_ADMIN | GROUP_OWNER,
    priority=3,
    block=True,
)


@random_ban.handle()
async def handle_random_ban(
    bot: Bot,
    event: GroupMessageEvent,
    matcher: Matcher,
) -> None:
    """随机抽取一位群成员执行禁言。"""
    if not await is_bot_admin(bot, event.group_id):
        await matcher.finish("让我成为管理再使用吧")

    try:
        members = await bot.get_group_member_list(group_id=event.group_id)
    except Exception as e:
        logger.error(f"获取群成员列表失败: {e!r}")
        await matcher.finish("获取群成员列表失败")
        return

    chosen = random.choice(members)
    duration = random.randint(3, 10) * 60

    try:
        await matcher.send("看看天弃之子！")
        await bot.set_group_ban(
            group_id=event.group_id,
            user_id=chosen["user_id"],
            duration=duration,
        )
    except ActionFailed as e:
        logger.warning(f"执行禁言操作失败: {e!r}")


# endregion
