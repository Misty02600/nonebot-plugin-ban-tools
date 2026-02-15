"""插件配置模型。"""

from nonebot import get_plugin_config
from pydantic import BaseModel


class MuteRollItem(BaseModel):
    """禁言抽卡单条配置。

    Attributes:
        time_mins: 禁言时长（分钟），0 表示 miss。
        stars: 星级，用于结果展示。
        prob: 抽中概率权重。
    """

    time_mins: int
    stars: int
    prob: float


class Config(BaseModel):
    """nonebot-plugin-ban-tools 插件配置。

    Attributes:
        mute_roll_config: 禁言抽卡概率表，每项包含时长、星级和权重。
    """

    mute_roll_config: list[MuteRollItem] = [
        MuteRollItem(time_mins=0, stars=0, prob=0.82),
        MuteRollItem(time_mins=1, stars=1, prob=0.10),
        MuteRollItem(time_mins=2, stars=2, prob=0.05),
        MuteRollItem(time_mins=10, stars=3, prob=0.018),
        MuteRollItem(time_mins=30, stars=4, prob=0.008),
        MuteRollItem(time_mins=120, stars=5, prob=0.0025),
        MuteRollItem(time_mins=1440, stars=6, prob=0.0012),
        MuteRollItem(time_mins=43200, stars=10, prob=0.0003),
    ]


plugin_config = get_plugin_config(Config)
