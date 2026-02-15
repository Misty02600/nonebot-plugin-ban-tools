"""NoneBot 依赖注入辅助：事件提取、权限检查、API 封装。"""

from __future__ import annotations

from nonebot.adapters.onebot.v11 import Bot, GroupMessageEvent


def get_message_at(event: GroupMessageEvent) -> list[int]:
    """从群消息事件中提取所有被 @ 用户的 QQ 号。

    Args:
        event: 群消息事件。

    Returns:
        被 @ 用户的 QQ 号列表。
    """
    return [int(msg.data["qq"]) for msg in event.message if msg.type == "at"]


async def is_bot_admin(bot: Bot, group_id: int) -> bool:
    """检查 Bot 在指定群是否拥有管理员权限。

    Args:
        bot: Bot 实例。
        group_id: 群号。

    Returns:
        是否为管理员或群主。
    """
    info = await bot.get_group_member_info(
        group_id=group_id,
        user_id=int(bot.self_id),
    )
    return info["role"] != "member"


def is_sender_admin(event: GroupMessageEvent) -> bool:
    """检查消息发送者是否为群管理员或群主。

    Args:
        event: 群消息事件。

    Returns:
        是否为管理员或群主。
    """
    return event.sender.role != "member"


async def mute_user(
    bot: Bot,
    group_id: int,
    user_id: int,
    duration: int | None,
) -> None:
    """对单个用户执行禁言。

    Args:
        bot: Bot 实例。
        group_id: 群号。
        user_id: 用户 QQ 号。
        duration: 禁言时长（秒），为 ``None`` 或 0 时发送安慰消息。
    """
    if not duration:
        info = await bot.get_group_member_info(
            group_id=group_id,
            user_id=user_id,
        )
        sex_str = info.get("sex", "unknown")
        label = (
            "大姐姐"
            if sex_str == "female"
            else "大哥哥"
            if sex_str == "male"
            else f"[CQ:at,qq={user_id}] "
        )
        await bot.send_group_msg(
            group_id=group_id,
            message=f"一分钟都没抽到，{label}也太非了吧",
        )
    else:
        await bot.set_group_ban(
            group_id=group_id,
            user_id=user_id,
            duration=duration,
        )
