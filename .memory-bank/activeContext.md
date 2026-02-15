# 当前工作上下文

## 当前任务
时间解析已替换为 JioNLP，所有代码通过 ruff 检查。

## 近期变更
- 将原 `mute10rolls` 子包扁平化合并进顶层模块
- 重构为 `__init__.py` + `config.py` + `service.py` + `dependencies.py` + `handlers.py` 五文件结构
- `service.py` 包含纯业务逻辑（时间解析、抽卡、名单管理），不依赖 NoneBot
- `dependencies.py` 封装 NoneBot API 调用（@提取、权限检查、禁言执行）
- 时间解析从手写 `parse_chinese_number()` + `UNIT_MAP` 替换为 JioNLP `parse_time`
- 新增 `parse_duration()` 函数，支持中文时间表达与英文缩写（s/min/h/d/M）
- `handlers.py` 中 `handle_ban()` 不再使用正则提取时间，改为调用 `parse_duration(arg)`
- 统一代码风格：现代类型注解、Google docstring、region 折叠标记

## 待办
- 补充完整的单元测试
- 考虑使用 `nonebot_plugin_localstore` 替代硬编码 `data/` 路径
- README 内容完善（功能说明、配置项、命令表）
- 依赖声明整理（`nonebot-adapter-onebot` 需取消注释）
