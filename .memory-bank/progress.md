# 进度跟踪

## 已完成
- [x] 记忆库初始化
- [x] 代码结构重构（`__init__.py` / `config.py` / `handler.py`）
- [x] 删除旧 `mute10rolls` 子包
- [x] 测试文件适配新元数据
- [x] 拆分 `service.py` + `dependencies.py`
- [x] 时间解析替换为 JioNLP（`parse_duration` 替代 `parse_chinese_number` + `UNIT_MAP`）

## 进行中
（无）

## 未开始
- [ ] 补充各功能模块的单元测试
- [ ] 引入 `nonebot_plugin_localstore` 管理持久化数据路径
- [ ] 完善 README 文档
- [ ] 取消注释 `nonebot-adapter-onebot` 运行时依赖
- [ ] 添加 CI/CD 配置

## 已知问题
- `get_group_shut_list` 为非标准 OneBot V11 API，仅部分实现支持
- 禁言轮盘游戏状态存储在内存中，Bot 重启后丢失
- 名单数据使用相对路径 `data/Focus_namelist.json`，缺少可配置性
