# 技术上下文

## 语言与运行时
- **Python ≥ 3.11**
- 类型注解使用 3.9+ 现代语法（`list[int]`、`X | None`）

## 核心依赖
| 包 | 用途 |
|----|------|
| nonebot2 ≥ 2.4.2 | 机器人框架 |
| nonebot-adapter-onebot ≥ 2.4.6 | OneBot V11 协议适配器（运行时必需） |

## 开发工具链
| 工具 | 用途 |
|------|------|
| uv | 包管理器 / 构建后端 (`uv_build`) |
| ruff | 代码格式化与静态检查 |
| basedpyright | 类型检查 (`standard` 模式) |
| pytest + nonebug | 测试框架 |
| pytest-asyncio | 异步测试支持 |
| git-cliff | Changelog 生成 |
| commitizen | 规范化提交 |

## 构建
- 构建后端：`uv_build`
- 入口声明：`[tool.nonebot.plugins]` 中的 `nonebot_plugin_ban_tools`

## 代码规范
- Google 风格 docstring（中文）
- `# region / # endregion` 折叠标记
- 路径使用 `pathlib.Path`
- 抽象容器类型从 `collections.abc` 导入
