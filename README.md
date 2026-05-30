# 12306 火车票查询 Skill

OpenClaw Skill，用于查询 12306 火车票余票、票价、经停站、中转换乘方案等信息。

## 功能

- 余票查询（支持按车次、出发/到达站、日期查询）
- 票价查询
- 车站搜索（支持中文、拼音、简拼、三字码）
- 经停站查询
- 中转换乘方案
- 自然语言输入城市名或车站名，自动处理多车站聚合

## 底层依赖

本 Skill 封装了开源项目 [drfccv/mcp-server-12306](https://github.com/drfccv/mcp-server-12306) 提供的 MCP 接口，在其基础上增加了决策层逻辑，优化了查询体验。

## 安装

将 `SKILL.md`、`references/`、`scripts/` 目录放置到 OpenClaw workspace 的 `skills/12306-train-query/` 下即可。

## License

MIT
