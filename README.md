# qi-api-gas

NoneBot2 API 调用与触发插件，支持自由添加 API 结构、获取数据、解析返回样式，并根据触发方式自动触发对应 API 获取数据并按对应格式发送。

## 功能特性

- 支持通过命令添加、编辑、删除、查看 API 配置
- 支持多种触发方式：消息触发、定时触发
- 支持自定义 API 请求参数、请求头、请求体
- 支持自定义响应解析规则
- 支持自定义响应格式化
- 支持 GET 和 POST 请求方法

## 安装

1. 克隆本仓库到 NoneBot2 项目的插件目录
2. 安装依赖

```bash
pip install -r requirements.txt
```

3. 在 NoneBot2 配置文件中启用插件

```python
# config.py
plugins = [
    "qi_api_gas"
]
```

## 使用方法

### API 管理

#### 添加 API

```
/api add <name> <url> <method> <headers> <params> <data> <parse_rule> <response_format>
```

**参数说明：**
- `name`：API 名称，用于标识 API
- `url`：API 地址
- `method`：请求方法，支持 GET 和 POST
- `headers`：请求头，JSON 格式字符串，如 `{"Content-Type": "application/json"}`
- `params`：请求参数，JSON 格式字符串，如 `{"key": "value"}`
- `data`：请求体，JSON 格式字符串，如 `{"key": "value"}`
- `parse_rule`：响应解析规则，如 `data.items[0].name`
- `response_format`：响应格式化模板，如 `名称：{name}，值：{value}`

#### 编辑 API

```
/api edit <name> <key> <value>
```

**参数说明：**
- `name`：API 名称
- `key`：要修改的配置项，如 `url`、`method` 等
- `value`：新的配置值

#### 删除 API

```
/api delete <name>
```

**参数说明：**
- `name`：API 名称

#### 查看 API 列表

```
/api list
```

### 触发方式管理

#### 添加触发方式

```
/trigger add <api_name> <trigger_type> <trigger_config>
```

**参数说明：**
- `api_name`：API 名称
- `trigger_type`：触发类型，支持 `message`（消息触发）和 `cron`（定时触发）
- `trigger_config`：触发配置，JSON 格式字符串
  - 消息触发配置：`{"keywords": ["关键词1", "关键词2"]}`
  - 定时触发配置：`{"second": "0", "minute": "0", "hour": "8"}`（每天 8:00 触发）

#### 删除触发方式

```
/trigger delete <index>
```

**参数说明：**
- `index`：触发方式索引，可通过 `/trigger list` 查看

#### 查看触发方式列表

```
/trigger list
```

## 示例

### 添加一个天气 API

```
/api add weather https://api.example.com/weather GET {"Content-Type": "application/json"} {"city": "北京"} {} data.temperature "当前温度：{temperature}℃"
```

### 添加消息触发

```
/trigger add weather message {"keywords": ["天气", "温度"]}
```

### 添加定时触发

```
/trigger add weather cron {"second": "0", "minute": "0", "hour": "8"}
```

## 注意事项

1. 本插件依赖 `nonebot-plugin-apscheduler` 插件用于定时触发
2. 请确保输入的 JSON 格式字符串是有效的
3. 解析规则支持点号分隔的路径和数组索引，如 `data.items[0].name`
4. 响应格式化支持 `{key}` 占位符，如 `名称：{name}`

## 许可证

MIT
