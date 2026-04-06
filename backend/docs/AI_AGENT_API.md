# Agent 接口文档

## 接口列表

### 1. 公共客服对话

**接口地址**: `POST /api/admin/system-settings/public-chat`

**鉴权**: 无需鉴权

**用途**: H5 溯源页客服入口

**请求参数**:

```json
{
  "message": "帮我查一下这个商品的溯源链是否完整",
  "history": [
    {"role": "user", "content": "你好"},
    {"role": "assistant", "content": "您好！我是农产品溯源平台的智能客服..."}
  ],
  "product_id": 123,
  "product_code": "PRD202603150001"
}
```

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| message | string | 是 | 用户消息 |
| history | array | 否 | 历史对话，最多保留8轮 |
| product_id | integer | 否 | 当前查看的商品ID |
| product_code | string | 否 | 当前查看的商品编号 |

**响应参数**:

```json
{
  "model": "",
  "reply": "该商品溯源链完整。共4个环节：农户种植→运输→工厂加工→商店入库。区块链验证通过，哈希链条连续，数据未被篡改。",
  "tool_calls": [
    {
      "tool": "product_lookup",
      "tool_input": {"product_code": "PRD202603150001"},
      "output_preview": "{\"product_id\": 123, \"product_name\": \"有机苹果\"..."
    },
    {
      "tool": "trace_stages",
      "tool_input": {"product_code": "PRD202603150001"},
      "output_preview": "{\"total_stages\": 4, \"stages\": [...}"
    },
    {
      "tool": "blockchain_verify",
      "tool_input": {"product_code": "PRD202603150001"},
      "output_preview": "{\"verified\": true, \"total_blocks\": 4..."
    }
  ],
  "error": null
}
```

| 字段 | 类型 | 说明 |
|------|------|------|
| model | string | 使用的模型名称 |
| reply | string | Agent 回复（展示给用户） |
| tool_calls | array | 工具调用摘要（可用于调试或展示"正在思考..."） |
| error | string | 错误信息（如有），正常情况为 null |

---

### 2. 管理后台测试对话

**接口地址**: `POST /api/admin/system-settings/test-chat`

**鉴权**: 需要管理员权限（Bearer Token）

**用途**: 管理后台测试 AI 配置

**请求参数**: 与 `public-chat` 相同

**响应参数**: 与 `public-chat` 相同

---

## Agent 可用工具

Agent 可自主调用以下工具，前端无需关心调用细节：

| 工具名称 | 功能 | 参数 |
|---------|------|------|
| `product_lookup` | 查询商品详情 | `product_code` 或 `product_id` |
| `product_search` | 搜索商品列表 | `status`, `category`, `keyword` |
| `trace_stages` | 获取溯源环节 | `product_code` |
| `blockchain_verify` | 验证区块链完整性 | `product_code` |
| `stats_summary` | 系统统计 | 无参数 |
| `user_query` | 查询用户信息 | `user_id`, `username`, `role` |
| `log_search` | 搜索操作日志 | `action`, `username`, `limit` |

---

## 典型对话场景

### 场景1: 查询商品溯源链完整性

**用户输入**:
```
帮我查一下 PRD202603150001 的溯源链是否完整
```

**Agent 执行**:
1. 调用 `product_lookup` → 获取商品基本信息
2. 调用 `trace_stages` → 获取溯源环节
3. 调用 `blockchain_verify` → 验证区块链
4. 整合结果回复用户

**返回示例**:
```json
{
  "reply": "该商品溯源链完整。共4个环节：农户种植→运输→工厂加工→商店入库。区块链验证通过，哈希链条连续，数据未被篡改。",
  "tool_calls": [...]
}
```

### 场景2: 统计商品状态

**用户输入**:
```
现在系统里有多少商品？各状态分布怎样？
```

**Agent 执行**:
1. 调用 `stats_summary` → 获取统计数据
2. 整合结果回复用户

**返回示例**:
```json
{
  "reply": "当前系统共有156个商品。状态分布：\n- 已创建待农户填写: 12个\n- 农户已填写待运输: 8个\n- ... \n溯源链完成率 64.7%",
  "tool_calls": [{"tool": "stats_summary", ...}]
}
```

### 场景3: H5溯源页咨询

**用户在H5页面对着商品咨询**:

前端请求时传入 `product_code`:
```json
{
  "message": "这个苹果是哪里产的？",
  "product_code": "PRD202603150001",
  "history": []
}
```

Agent ：
1. 获取商品上下文（前端传入的 product_code）
2. 调用 `trace_stages` 查询种植信息
3. 回复用户产地、种植时间等信息

