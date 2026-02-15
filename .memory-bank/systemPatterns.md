# 系统模式与架构

## 项目结构（重构后）
```
src/nonebot_plugin_ban_tools/
├── __init__.py        # 插件元数据 + 导入 handlers 触发注册
├── config.py          # Pydantic 配置模型 + 插件配置加载
├── service.py         # 纯业务逻辑（不依赖 NoneBot 运行时）
├── dependencies.py    # NoneBot 依赖注入辅助：事件提取、权限检查、API 封装
└── handlers.py        # 命令注册与事件处理（从 service/dependencies 导入）
```

## 关键设计决策
- **扁平模块结构**：将原来的 `mute10rolls` 子包合并到顶层，减少不必要的嵌套
- **四层职责分离**：
  - `config.py` — 配置模型
  - `service.py` — 纯业务逻辑（中文数字解析、抽卡概率、名单读写、时间单位映射），不导入 NoneBot
  - `dependencies.py` — NoneBot API 封装（@提取、权限检查、禁言执行）
  - `handlers.py` — 命令注册与 handler 函数，组合 service + dependencies
- **代码折叠区域**：使用 `# region / # endregion` 标记各功能模块边界

## 命令权限模型
| 命令 | 权限要求 |
|------|---------|
| 禁言 / 解禁 / 添加名单 / 解禁全部 / 天弃之子 | SUPERUSER \| GROUP_ADMIN \| GROUP_OWNER |
| 禁言列表 | 任何群成员 |
| 禁言单抽 / 十连 / 一井 | 任何群成员（管理员免疫禁言） |
| 禁言轮盘 / 开枪 / 重新装弹 | 任何群成员（需先开始游戏） |

## 状态管理
- **名单数据**：JSON 文件持久化（`data/Focus_namelist.json`）
- **轮盘状态**：模块级字典 `_roulette_bullet` / `_roulette_shot`，按群号隔离
- **抽卡配置**：通过 NoneBot2 `get_plugin_config()` 从 `.env` 加载

## NoneBot2 集成
- 使用 `on_command` 注册命令
- 使用 `PluginMetadata` 声明插件信息
- 配置继承自 `BaseModel`，通过 `get_plugin_config()` 注入
