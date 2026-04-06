# 飞书推送接口文档


## 接口列表

### 1. 推送统计报告

**接口地址**: `POST /api/admin/system-settings/feishu/push-stats`

**鉴权**: 需要

**用途**: 手动推送平台统计报告到飞书群

**请求参数**: 无

**响应参数**:

```json
{
  "success": true,
  "message": "推送成功",
  "data": {
    "code": 0,
    "msg": "success"
  }
}
```

| 字段 | 类型 | 说明 |
|------|------|------|
| success | boolean | 是否推送成功 |
| message | string | 推送结果消息 |
| data | object | 飞书返回的原始响应（可选） |

**推送内容**:

- 商品统计：总数、今日新增、完成率
- 状态分布：各状态商品数量
- 用户统计：总数、角色分布
- 溯源统计：环节数、区块链记录、扫码次数

---

### 2. 测试连通性

**接口地址**: `POST /api/admin/system-settings/feishu/test`

**鉴权**: 需要

**用途**: 发送测试消息验证配置是否正确

**请求参数**: 无

**响应参数**:

```json
{
  "success": true,
  "message": "测试消息发送成功，请检查飞书群是否收到消息",
  "data": {
    "code": 0,
    "msg": "success"
  }
}
```

---

## 系统配置

### 配置字段

在系统设置中新增以下飞书配置字段：

| 字段 | 类型 | 说明 |
|------|------|------|
| feishu_webhook_url | string | 飞书 Webhook 地址 |
| feishu_webhook_secret | string | 签名校验密钥（可选） |
| feishu_push_enabled | boolean | 是否启用定时推送 |

### 更新系统设置

**接口地址**: `PUT /api/admin/system-settings`

**请求参数**:

```json
{
  "system_name": "农产品溯源管理系统",
  "feishu_webhook_url": "https://open.feishu.cn/open-apis/bot/v2/hook/xxx",
  "feishu_webhook_secret": "your-sign-secret",
  "feishu_push_enabled": true
}
```

---

## 富文本消息格式

推送的消息采用飞书富文本格式（post），包含以下元素：

- **标题**: `农产品溯源平台日报 - YYYY-MM-DD`
- **商品统计**: 总数、今日新增、完成率
- **状态分布**: 各状态商品数量列表
- **用户统计**: 总数、角色分布
- **溯源统计**: 环节数、区块链记录、扫码/查看次数
- **时间戳**: 推送时间

### 消息示例

```
农产品溯源平台日报 - 2026-04-06

商品统计
商品总数: 156 个
今日新增: 12 个
溯源完成率: 64.7%

商品状态分布
  • 待农户填写: 12 个
  • 待运输扫码: 8 个
  • 运输中: 15 个
  • 溯源完成: 101 个

用户统计
用户总数: 45 人
角色分布: 管理员: 3 | 农户: 15 | 运输方: 8 | 工厂: 10 | 商店: 9

溯源统计
溯源环节: 523 条
区块链记录: 523 个
总扫码次数: 1256 次
总查看次数: 3521 次

推送时间: 2026-04-06 09:00:00
```

---