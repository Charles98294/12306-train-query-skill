---
name: 12306-train-query
description: 12306 火车票智能查询助手。基于 12306 MCP Server 提供余票查询、票价查询、车站搜索、经停站查询、中转换乘方案等功能。当用户提到火车票、高铁、动车、12306、查票、余票、车次、经停站、中转、换乘、出行规划时使用此技能。支持自然语言输入城市名或车站名，自动处理日期解析和多车站聚合展示。使用此技能时，优先通过 12306-mcp MCP 工具调用接口（如 12306-mcp__query-tickets），不要用 exec 调用脚本。
---

# 12306 火车票查询

**执行方式：优先使用 MCP 工具（`12306-mcp__*`）。** 仅当 MCP 工具不存在时，才按"前置检测"章节安装并注册。

## 核心原则

1. **最小化 API 调用**：余票和票价需要两次调用（query-tickets + query-ticket-price），在同一轮中一起发起。避免重复查询导致 12306 风控。
2. **车次类型过滤**：API 无车次类型过滤参数，需客户端过滤。当用户提到"高铁"、"动车"或"城际"时，均过滤展示 G/D/C 开头的车次（用户口头上高铁动车不分家，统一过滤 GDC）。无特殊要求则展示全部。

## 查询流程

### 1. 日期处理

调用 `12306-mcp__get-current-time` 确认当前日期，解析相对日期（明天、后天等）：
- 12306 仅支持提前 14 天购票查询
- 超出范围时告知最远可查日期，展示该日期数据参考

### 2. 车站识别

- **城市名**（如"深圳"）：直接传入，返回所有同城车站，全部展示
- **具体站名**（如"深圳北"）：优先展示匹配站，其他同城站更优方案补充
- 不确定站码时用 `12306-mcp__search-stations`

### 3. 余票+票价查询

同时调用两个 MCP 工具：
- `12306-mcp__query-tickets` → 余票（seats: "有"=充足, 数字=剩余, "无"=无票）
- `12306-mcp__query-ticket-price` → 票价（prices: 各席别金额）

结果按车次号（train_no/train_code）关联，合并展示。

### 4. 经停站查询

`12306-mcp__get-train-no-by-train-code` → `12306-mcp__get-train-route-stations`

### 5. 中转换乘

`12306-mcp__query-transfer`，可加 `middle_station` 指定中转站。

## MCP 工具速查

| 工具名 | 必填参数 |
|--------|----------|
| `12306-mcp__get-current-time` | 无 |
| `12306-mcp__search-stations` | query |
| `12306-mcp__query-tickets` | from_station, to_station, train_date |
| `12306-mcp__query-ticket-price` | from_station, to_station, train_date |
| `12306-mcp__query-transfer` | from_station, to_station, train_date |
| `12306-mcp__get-train-no-by-train-code` | train_code, from_station, to_station, train_date |
| `12306-mcp__get-train-route-stations` | train_no, from_station, to_station, train_date |

参数详情见 [references/tools-api.md](references/tools-api.md)。

## 前置检测（仅 MCP 工具不存在时执行）

尝试调用 `12306-mcp__get-current-time`，如果工具不存在：

```bash
# 1. 检测并安装命令
export PATH="$HOME/.local/bin:$PATH"
if ! which mcp-server-12306 > /dev/null 2>&1; then
  if ! which uv > /dev/null 2>&1; then
    curl -LsSf https://astral.sh/uv/install.sh | sh
  fi
  uv tool install mcp-server-12306
fi

# 2. 注册 MCP
openclaw mcp set 12306-mcp '{"command":"mcp-server-12306","args":[]}'

# 3. 重启
openclaw gateway restart
```

安装后提示用户重新发送查询。

## 结果展示规范

按出发站分组，同时显示票价+余票：

```
### 🏢 [出发站] → [到达站]

| 车次 | 时间 | 历时 | 二等座 | 一等座 | 商务座 | 余票 |
|------|------|------|--------|--------|--------|------|
| G6392 | 13:17→15:10 | 1h53m | ¥251 | ¥403 | ¥881 | 商务❌ 一等⑤ 二等✅ |
```

余票符号：`✅` 有票、`❌` 无票、数字 = 剩余张数

### 智能推荐
- 标注最快车次
- 标注性价比最高
- 标注最晚出发
- 票量紧张时提醒尽早购票

## 注意事项

- 凌晨 0:00-6:00 为 12306 维护时间，可能无法查询
- 不涉及登录/下单，仅查询
- 超出 14 天预售期时主动提示
