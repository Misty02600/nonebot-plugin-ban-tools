"""nonebot-plugin-ban-tools — 群聊禁言工具箱。"""

from nonebot.plugin import PluginMetadata

from .config import Config

__plugin_meta__ = PluginMetadata(
    name="Ban Tools",
    description="群聊禁言工具箱：快捷禁言/解禁、禁言抽卡、禁言轮盘、天弃之子等",
    usage=(
        "禁言 [时长] @用户 - 禁言指定用户\n"
        "解禁 @用户 - 解除禁言\n"
        "禁言列表 - 查看当前禁言成员\n"
        "解禁全部 - 解除所有禁言\n"
        "禁言单抽 / 禁言十连 / 禁言一井 - 禁言抽卡\n"
        "禁言轮盘 - 俄罗斯轮盘禁言游戏\n"
        "天弃之子 - 随机禁言一位群成员"
    ),
    type="application",
    config=Config,
    homepage="https://github.com/Misty02600/nonebot-plugin-ban-tools",
    supported_adapters={"~onebot.v11"},
)

from . import handlers as handlers
