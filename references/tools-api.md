# 12306 MCP 工具参数详解

## get-current-time

获取当前日期时间，无必填参数。

返回：`{ date, time, datetime, timezone, timestamp }`

## search-stations

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| query | string | ✅ | 搜索关键词（中文/拼音/简拼） |
| limit | number | ❌ | 返回数量，默认 10 |

## query-tickets

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| from_station | string | ✅ | 出发站（中文站名或三字码） |
| to_station | string | ✅ | 到达站 |
| train_date | string | ✅ | 出发日期 YYYY-MM-DD |

返回 `trains[]`，每项包含：
- `train_no`：车次号（如 G6392）
- `from_station` / `to_station`：实际出发/到达站名
- `start_time` / `arrive_time`：出发/到达时间
- `duration`：历时（如 "02:11"）
- `seats`：各席别余票，值为 `"有"` / `"无"` / 数字

## query-ticket-price

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| from_station | string | ✅ | 出发站 |
| to_station | string | ✅ | 到达站 |
| train_date | string | ✅ | 出发日期 |
| train_code | string | ❌ | 指定车次号 |

返回 `data[]`，每项包含：
- `train_code`：车次号
- `from_station` / `to_station`
- `prices`：`{ "二等座": "148.0", "一等座": "237.0", "商务座": "519.0" }`

## query-transfer

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| from_station | string | ✅ | 出发站 |
| to_station | string | ✅ | 到达站 |
| train_date | string | ✅ | 出发日期 |
| middle_station | string | ❌ | 指定中转站 |

## get-train-no-by-train-code

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| train_code | string | ✅ | 车次号（如 G6392） |
| from_station | string | ✅ | 出发站 |
| to_station | string | ✅ | 到达站 |
| train_date | string | ✅ | 出发日期 |

返回官方唯一编号 `train_no`，用于经停站查询。

## get-train-route-stations

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| train_no | string | ✅ | 官方编号（非车次号） |
| from_station | string | ✅ | 出发站 |
| to_station | string | ✅ | 到达站 |
| train_date | string | ✅ | 出发日期 |

返回经停站列表，包含站名、到站时间、发车时间、停留时间。
