---
name: agri-trace
description: 农产品区块链溯源系统API调用技能。用于与农产品溯源区块链后端服务进行交互，支持商品管理、溯源链操作、用户管理、区块链查询等功能。当用户需要查询农产品溯源信息、管理溯源链路、操作区块链数据时使用此技能。
---

# Agri-Trace Blockchain API Skill

农产品区块链溯源系统API调用技能，用于与农产品溯源区块链后端服务进行交互。

## 概述

此技能封装了农产品区块链溯源系统的所有API接口，支持完整的溯源链操作流程。

## 功能模块

### 认证管理
- 用户登录获取JWT Token
- 获取当前用户信息
- 更新用户资料

### 商品管理
- 创建商品模板
- 查询商品列表
- 查看商品详情
- 下发商品给农户

### 溯源链操作
- 扫码获取商品溯源信息
- 农户提交种植信息
- 运输方提交物流信息
- 工厂提交加工信息
- 商店提交入库信息

### 用户管理
- 用户列表查询
- 用户创建/更新/删除

### 区块链管理
- 查看区块链概览
- 查看区块详情

### 系统设置
- 获取/更新系统配置
- 客服聊天测试

### 审核管理
- 资料修改审核
- 入驻邀请管理
- 入驻申请审核

使用前需要配置以下环境变量：

```bash
export AGRI_TRACE_BASE_URL="https://yyy.mytx.fun"
```

## CLI 使用

### 基本命令

```bash
# 登录获取Token
npx ts-node scripts/client.ts login admin admin123

# 获取当前用户信息
npx ts-node scripts/client.ts me

# 获取商品列表
npx ts-node scripts/client.ts products list

# 扫码溯源
npx ts-node scripts/client.ts trace scan PRD20240101001

# 查看区块链概览
npx ts-node scripts/client.ts blockchain

# 获取用户列表
npx ts-node scripts/client.ts users list

# 获取操作日志
npx ts-node scripts/client.ts logs
```

### 审核管理命令

```bash
# 获取入驻邀请列表
npx ts-node scripts/client.ts approval invites

# 获取入驻申请列表
npx ts-node scripts/client.ts approval applications
```

### 农户任务命令

```bash
# 获取待处理商品
npx ts-node scripts/client.ts farmer assigned

# 获取已完成任务
npx ts-node scripts/client.ts farmer completed
```

## SDK 使用

### 导入API模块

```typescript
import agriTraceAPI from './skills/agri-trace/scripts/api';

// 登录
const loginResult = await agriTraceAPI.login('admin', 'admin123');
console.log('Token:', loginResult.access_token);

// 获取商品列表
const products = await agriTraceAPI.getProducts();
console.log('Products:', products);

// 扫码溯源
const traceInfo = await agriTraceAPI.scanProduct('PRD20240101001');
console.log('Trace Info:', traceInfo);
```

### 认证示例

```typescript
import agriTraceAPI from './skills/agri-trace/scripts/api';

async function auth() {
  // 登录获取Token
  const result = await agriTraceAPI.login('admin', 'admin123');
  
  // 设置Token（自动设置，也可手动设置）
  agriTraceAPI.setToken(result.access_token);
  
  // 获取当前用户信息
  const user = await agriTraceAPI.getCurrentUser();
  console.log('Current User:', user);
  
  return user;
}
```

### 商品管理示例

```typescript
import agriTraceAPI from './skills/agri-trace/scripts/api';

async function manageProducts() {
  // 创建商品
  const newProduct = await agriTraceAPI.createProduct({
    product_name: '有机苹果',
    category: '水果',
    description: '来自XX农场的有机苹果'
  });
  console.log('Created Product:', newProduct);
  
  // 获取商品列表
  const products = await agriTraceAPI.getProducts();
  console.log('Products:', products);
  
  // 获取商品详情
  const product = await agriTraceAPI.getProduct('PRD20240101001');
  console.log('Product Detail:', product);
  
  // 下发给农户
  const assignResult = await agriTraceAPI.assignProduct('PRD20240101001', 2);
  console.log('Assign Result:', assignResult);
}
```

### 溯源链操作示例

```typescript
import agriTraceAPI from './skills/agri-trace/scripts/api';

async function traceOperation() {
  // 扫码获取信息
  const scanResult = await agriTraceAPI.scanProduct('PRD20240101001');
  console.log('Scan Result:', scanResult);
  
  // 农户提交种植信息
  const farmerResult = await agriTraceAPI.farmerSubmit({
    product_code: 'PRD20240101001',
    planting_date: '2024-01-15',
    planting_location: '山东省烟台市',
    planting_area: '10亩',
    planting_method: '有机种植',
    fertilizer_info: '有机肥料',
    pesticide_info: '无农药',
    remarks: '阳光充足，水源清洁'
  });
  console.log('Farmer Submit Result:', farmerResult);
  
  // 运输方提交物流信息
  const logisticsResult = await agriTraceAPI.logisticsSubmit({
    product_code: 'PRD20240101001',
    transport_date: '2024-03-15',
    transport_vehicle: '冷链车',
    transport_route: '烟台-青岛',
    temperature: '5°C',
    humidity: '85%',
    remarks: '全程冷链运输'
  });
  console.log('Logistics Submit Result:', logisticsResult);
  
  // 工厂提交加工信息
  const factoryResult = await agriTraceAPI.factorySubmit({
    product_code: 'PRD20240101001',
    processing_date: '2024-03-16',
    processing_method: '清洗分级包装',
    quality_check: '合格',
    batch_number: 'BATCH20240316001',
    remarks: '符合食品安全标准'
  });
  console.log('Factory Submit Result:', factoryResult);
  
  // 商店提交入库信息
  const storeResult = await agriTraceAPI.storeSubmit({
    product_code: 'PRD20240101001',
    storage_date: '2024-03-17',
    storage_location: '青岛市南区门店',
    storage_condition: '冷藏柜',
    shelf_life: '2024-04-17',
    price: '15.8元/斤',
    remarks: '新鲜上架'
  });
  console.log('Store Submit Result:', storeResult);
}
```

### 区块链查询示例

```typescript
import agriTraceAPI from './skills/agri-trace/scripts/api';

async function queryBlockchain() {
  // 获取区块链概览
  const overview = await agriTraceAPI.getBlockchainOverview();
  console.log('Blockchain Overview:', overview);
  
  // 查看区块数据
  overview.blocks.forEach(block => {
    console.log(`Block ${block.block_index}: ${block.hash}`);
    console.log(`  Product: ${block.product_code}`);
    console.log(`  Stage: ${block.stage_type}`);
    console.log(`  Time: ${block.timestamp}`);
  });
}
```

### 用户管理示例

```typescript
import agriTraceAPI from './skills/agri-trace/scripts/api';

async function manageUsers() {
  // 获取用户列表
  const users = await agriTraceAPI.getUsers();
  console.log('Users:', users);
  
  // 创建用户
  const newUser = await agriTraceAPI.createUser({
    username: 'farmer2',
    password: 'farmer123',
    role: 'farmer',
    real_name: '张三',
    company_name: '张三农场',
    contact_phone: '13800138000'
  });
  console.log('Created User:', newUser);
  
  // 更新用户
  const updatedUser = await agriTraceAPI.updateUser(newUser.id, {
    real_name: '张三丰',
    company_name: '张三丰有机农场'
  });
  console.log('Updated User:', updatedUser);
}
```

## API接口列表

### 认证接口 `/api/auth`
| 方法 | 路径 | 描述 |
|------|------|------|
| POST | /token | 登录获取Token |
| GET | /me | 获取当前用户信息 |
| PUT | /me | 更新用户资料 |
| POST | /me/avatar | 上传头像 |

### 商品管理 `/api/admin/products`
| 方法 | 路径 | 描述 |
|------|------|------|
| POST | /create | 创建商品 |
| GET | /list | 商品列表 |
| GET | /{product_code} | 商品详情 |
| POST | /{product_code}/assign | 下发给农户 |

### 溯源接口 `/api/trace`
| 方法 | 路径 | 描述 |
|------|------|------|
| GET | /scan/{product_code} | 扫码获取信息 |
| POST | /farmer/submit | 农户提交 |
| POST | /logistics/submit | 运输方提交 |
| POST | /factory/submit | 工厂提交 |
| POST | /store/submit | 商店提交 |

### 用户管理 `/api/admin/users`
| 方法 | 路径 | 描述 |
|------|------|------|
| GET | / | 用户列表 |
| POST | / | 创建用户 |
| PUT | /{user_id} | 更新用户 |
| DELETE | /{user_id} | 删除用户 |

### 区块链 `/api/admin/blockchain`
| 方法 | 路径 | 描述 |
|------|------|------|
| GET | /overview | 区块链概览 |

### 系统设置 `/api/admin/system-settings`
| 方法 | 路径 | 描述 |
|------|------|------|
| GET | / | 获取设置 |
| PUT | / | 更新设置 |
| POST | /test-chat | 测试聊天 |
| POST | /public-chat | 公开聊天 |

### 操作日志 `/api/admin/logs`
| 方法 | 路径 | 描述 |
|------|------|------|
| GET | /operations | 操作日志列表 |

### 审核管理 `/api`
| 方法 | 路径 | 描述 |
|------|------|------|
| POST | /profile-change-requests | 提交资料修改申请 |
| GET | /profile-change-requests/me | 我的申请列表 |
| GET | /admin/profile-change-requests | 申请列表(管理员) |
| POST | /admin/profile-change-requests/{id}/review | 审核申请 |
| POST | /admin/onboarding-invites | 创建入驻邀请 |
| GET | /admin/onboarding-invites | 邀请列表 |
| GET | /onboarding/invites/{token} | 邀请详情 |
| POST | /onboarding/invites/{token}/apply | 提交入驻申请 |
| GET | /admin/onboarding-applications | 入驻申请列表 |
| POST | /admin/onboarding-applications/{id}/review | 审核入驻申请 |

## 用户角色

| 角色 | 说明 | 权限 |
|------|------|------|
| super_admin | 超级管理员 | 所有权限 |
| admin | 管理员 | 商品管理、用户管理、审核等 |
| farmer | 农户 | 填写种植信息 |
| logistics | 运输方 | 填写物流信息 |
| factory | 工厂 | 填写加工信息 |
| store | 商店 | 填写入库信息 |
| auditor | 审计员 | 查看日志和区块链数据 |

## 商品状态流转

```
created          # 已创建（管理员创建商品模板）
    ↓
farmer_filled    # 农户已填写
    ↓
farmer_done      # 农户完成（已被运输方扫描）
    ↓
logistics_filled # 运输方已填写
    ↓
logistics_done   # 运输方完成（已被工厂扫描）
    ↓
factory_filled   # 工厂已填写
    ↓
factory_done     # 工厂完成（已被商店扫描）
    ↓
store_done       # 商店完成
    ↓
completed        # 溯源链完成
```

## 错误处理

```typescript
import agriTraceAPI from './skills/agri-trace/scripts/api';

async function safeOperation() {
  try {
    const result = await agriTraceAPI.scanProduct('PRD20240101001');
    console.log('Success:', result);
  } catch (error) {
    console.error('Error:', error.message);
    // 处理错误
  }
}
```

## 注意

1. 大部分接口需要JWT Token认证
2. 不同角色有不同的权限限制
3. 溯源链操作需要按顺序进行
4. 区块链数据一旦上链不可篡改
5. 建议在生产环境使用HTTPS
6. 默认管理员账号: admin / admin123

## 故障排除

**问题**: 认证失败
- **解决方案**: 检查用户名密码是否正确，确认Token是否有效

**问题**: 权限不足
- **解决方案**: 确认用户角色是否有对应接口的访问权限

**问题**: 溯源链操作失败
- **解决方案**: 确认商品状态是否正确，操作顺序是否正确
