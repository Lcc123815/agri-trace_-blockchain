# 飞书接口文档

## 一、Webhook 推送

用于单向推送统计报告到飞书群，无需企业应用，只需群机器人的 Webhook URL。

### 1.1 获取配置

```
GET /api/admin/system-settings/feishu-config
```

**响应**:
```json
{
  "feishu_webhook_url": "https://open.feishu.cn/open-apis/bot/v2/hook/xxx",
  "feishu_webhook_secret": null,
  "feishu_push_enabled": false,
  "updated_at": "2026-04-08T10:00:00"
}
```

### 1.2 更新配置

```
PUT /api/admin/system-settings/feishu-config
```

**请求体**:
```json
{
  "feishu_webhook_url": "https://open.feishu.cn/open-apis/bot/v2/hook/xxx",
  "feishu_webhook_secret": "your-secret",
  "feishu_push_enabled": true
}
```

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| feishu_webhook_url | string | 是 | 群机器人 Webhook 地址 |
| feishu_webhook_secret | string | 否 | 签名密钥，用于验证消息来源 |
| feishu_push_enabled | boolean | 否 | 是否启用推送，默认 false |

### 1.3 推送统计报告

```
POST /api/admin/system-settings/feishu/push-stats
```

推送平台统计数据（商品数量、用户数量、溯源记录等），富文本卡片格式。

**响应**:
```json
{
  "success": true,
  "message": "推送成功",
  "data": {
    "product_count": 100,
    "user_count": 50,
    "trace_count": 200
  }
}
```

### 1.4 测试连通性

```
POST /api/admin/system-settings/feishu/test
```

发送测试消息到飞书群，验证 Webhook 配置是否正确。

**响应**:
```json
{
  "success": true,
  "message": "测试消息发送成功，请检查飞书群是否收到消息"
}
```

---

## 二、飞书渠道

用于双向交互，用户在飞书群中查询溯源信息。需要飞书企业自建应用。

### 2.1 获取配置

```
GET /api/admin/system-settings/feishu-channel
```

**响应**:
```json
{
  "feishu_app_id": "cli_xxx",
  "feishu_app_secret": "xxx",
  "feishu_channel_enabled": false,
  "updated_at": "2026-04-08T10:00:00"
}
```

### 2.2 更新配置

```
PUT /api/admin/system-settings/feishu-channel
```

**请求体**:
```json
{
  "feishu_app_id": "cli_xxx",
  "feishu_app_secret": "your-app-secret",
  "feishu_channel_enabled": true
}
```

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| feishu_app_id | string | 是 | 飞书应用 ID |
| feishu_app_secret | string | 是 | 飞书应用密钥 |
| feishu_channel_enabled | boolean | 否 | 是否启用渠道，默认 false |

### 2.3 测试连接

```
POST /api/admin/system-settings/feishu-channel/test
```

验证 App ID 和 App Secret 是否正确，调用飞书 API 获取 tenant_access_token。

**响应**:
```json
{
  "success": true,
  "message": "飞书渠道配置验证成功，连接正常"
}
```

**失败响应**:
```json
{
  "success": false,
  "message": "验证失败: app_id or app_secret invalid"
}
```

### 2.4 获取群聊列表

```
GET /api/admin/system-settings/feishu-channel/chats
```

获取机器人所在的群聊列表，用于选择目标群发送消息。

**响应**:
```json
{
  "success": true,
  "message": "获取到 5 个群聊",
  "chats": [
    {
      "chat_id": "oc_xxx",
      "name": "溯源通知群",
      "owner_id": "ou_xxx",
      "avatar": "https://...",
      "chat_type": "group"
    },
    {
      "chat_id": "oc_yyy",
      "name": "运营管理群",
      "owner_id": "ou_yyy",
      "avatar": "https://...",
      "chat_type": "group"
    }
  ]
}
```

| 字段 | 类型 | 说明 |
|------|------|------|
| chat_id | string | 群聊 ID，发送消息时使用 |
| name | string | 群名称 |
| owner_id | string | 群主 ID |
| avatar | string | 群头像 URL |
| chat_type | string | 类型，固定为 "group" |

### 2.5 机器人服务管理

飞书机器人服务用于监听群消息并调用 AI Agent 自动回复。

#### 获取服务状态

```
GET /api/admin/system-settings/feishu-channel/bot/status
```

**响应**:
```json
{
  "running": true,
  "active_chats": 3,
  "message": null
}
```

| 字段 | 类型 | 说明 |
|------|------|------|
| running | boolean | 服务是否运行中 |
| active_chats | int | 活跃会话数量 |

#### 启动机器人服务

```
POST /api/admin/system-settings/feishu-channel/bot/start
```

启动后，机器人会监听飞书群消息，用户 @机器人 发送消息时自动调用 AI Agent 回复。

**响应**:
```json
{
  "success": true,
  "message": "飞书机器人服务启动成功"
}
```

#### 停止机器人服务

```
POST /api/admin/system-settings/feishu-channel/bot/stop
```

**响应**:
```json
{
  "success": true,
  "message": "飞书机器人服务已停止"
}
```

#### 清除会话历史

```
POST /api/admin/system-settings/feishu-channel/bot/clear-history?chat_id=oc_xxx
```

清除指定会话的对话历史，不传 `chat_id` 则清除所有。

**响应**:
```json
{
  "success": true,
  "message": "已清除会话 oc_xxx 的历史"
}
```

---

## 三、使用流程

### 3.1 Webhook 推送流程

1. 在飞书群中添加自定义机器人，获取 Webhook URL
2. 调用 `PUT /feishu-config` 配置 Webhook URL
3. 调用 `POST /feishu/test` 测试连通性
4. 调用 `POST /feishu/push-stats` 推送统计报告

### 3.2 飞书渠道流程

1. 在飞书开放平台创建企业自建应用
2. 配置权限：`im:message`, `im:message:read`, `im:chat:readonly`
3. 调用 `PUT /feishu-channel` 配置 App ID 和 Secret
4. 调用 `POST /feishu-channel/test` 验证配置
5. 调用 `GET /feishu-channel/chats` 获取群列表
6. 调用 `POST /feishu-channel/bot/start` 启动机器人服务
7. 用户在群里 @机器人 发送消息，AI Agent 自动回复

---

## 四、完整接口列表

### Webhook 推送

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/admin/system-settings/feishu-config` | 获取配置 |
| PUT | `/api/admin/system-settings/feishu-config` | 更新配置 |
| POST | `/api/admin/system-settings/feishu/push-stats` | 推送统计报告 |
| POST | `/api/admin/system-settings/feishu/test` | 测试连通性 |

### 飞书渠道

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/admin/system-settings/feishu-channel` | 获取配置 |
| PUT | `/api/admin/system-settings/feishu-channel` | 更新配置 |
| POST | `/api/admin/system-settings/feishu-channel/test` | 测试连接 |
| GET | `/api/admin/system-settings/feishu-channel/chats` | 获取群聊列表 |
| GET | `/api/admin/system-settings/feishu-channel/bot/status` | 获取机器人状态 |
| POST | `/api/admin/system-settings/feishu-channel/bot/start` | 启动机器人服务 |
| POST | `/api/admin/system-settings/feishu-channel/bot/stop` | 停止机器人服务 |
| POST | `/api/admin/system-settings/feishu-channel/bot/clear-history` | 清除会话历史 |

