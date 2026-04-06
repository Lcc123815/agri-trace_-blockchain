/**
 * 农产品区块链溯源系统 API  * 
 * 使用:
 *   npx ts-node scripts/client.ts <command> [options]
 * 
 * 命令列表:
 *   login <username> <password>  - 登录获取Token
 *   me                           - 获取当前用户信息
 *   products [action] [args]     - 商品管理
 *   trace <action> [args]        - 溯源操作
 *   users [action] [args]        - 用户管理
 *   blockchain                   - 区块链概览
 *   settings [action] [args]     - 系统设置
 *   logs                         - 操作日志
 *   approval <action> [args]     - 审核管理
 * 
 * 环境变量:
 *   AGRI_TRACE_BASE_URL - API基础地址 
 *   AGRI_TRACE_TOKEN    - JWT Token (登录后自动设置)
 */

import ZAI from 'z-ai-web-dev-sdk';

// API配置
const BASE_URL = process.env.AGRI_TRACE_BASE_URL || 'https://yyy.mytx.fun';
let TOKEN = process.env.AGRI_TRACE_TOKEN || '';

// HTTP请求封装
async function request(
  method: string,
  path: string,
  data?: Record<string, unknown>,
  headers?: Record<string, string>
): Promise<unknown> {
  const url = `${BASE_URL}${path}`;
  const defaultHeaders: Record<string, string> = {
    'Content-Type': 'application/json',
    ...headers,
  };

  if (TOKEN) {
    defaultHeaders['Authorization'] = `Bearer ${TOKEN}`;
  }

  const response = await fetch(url, {
    method,
    headers: defaultHeaders,
    body: data ? JSON.stringify(data) : undefined,
  });

  const result = await response.json();

  if (!response.ok) {
    throw new Error(`API Error: ${JSON.stringify(result)}`);
  }

  return result;
}

// ==================== 认证接口 ====================

/**
 * 登录获取Token
 */
async function login(username: string, password: string): Promise<{ access_token: string; token_type: string }> {
  const formData = new URLSearchParams();
  formData.append('username', username);
  formData.append('password', password);
  formData.append('grant_type', 'password');

  const response = await fetch(`${BASE_URL}/api/auth/token`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/x-www-form-urlencoded',
    },
    body: formData,
  });

  const result = await response.json();

  if (!response.ok) {
    throw new Error(`Login failed: ${JSON.stringify(result)}`);
  }

  TOKEN = result.access_token;
  return result;
}

/**
 * 获取当前用户信息
 */
async function getCurrentUser(): Promise<unknown> {
  return request('GET', '/api/auth/me');
}

/**
 * 更新用户资料
 */
async function updateProfile(data: {
  real_name?: string;
  company_name?: string;
  contact_phone?: string;
  current_password?: string;
  new_password?: string;
}): Promise<unknown> {
  return request('PUT', '/api/auth/me', data);
}

// ==================== 商品管理接口 ====================

/**
 * 创建商品
 */
async function createProduct(data: {
  product_name: string;
  category?: string;
  description?: string;
}, images?: File[]): Promise<unknown> {
  if (images && images.length > 0) {
    // 文件上传需要使用FormData
    const formData = new FormData();
    formData.append('product_name', data.product_name);
    if (data.category) formData.append('category', data.category);
    if (data.description) formData.append('description', data.description);
    images.forEach((file, index) => {
      formData.append(`images`, file);
    });

    const response = await fetch(`${BASE_URL}/api/admin/products/create`, {
      method: 'POST',
      headers: TOKEN ? { 'Authorization': `Bearer ${TOKEN}` } : {},
      body: formData,
    });

    return response.json();
  }

  return request('POST', '/api/admin/products/create', data);
}

/**
 * 获取商品列表
 */
async function getProducts(status?: string): Promise<unknown> {
  const params = status ? `?status=${status}` : '';
  return request('GET', `/api/admin/products/list${params}`);
}

/**
 * 获取商品详情
 */
async function getProduct(productCode: string): Promise<unknown> {
  return request('GET', `/api/admin/products/${productCode}`);
}

/**
 * 下发商品给农户
 */
async function assignProduct(productCode: string, farmerId: number): Promise<unknown> {
  return request('POST', `/api/admin/products/${productCode}/assign`, { farmer_id: farmerId });
}

// ==================== 溯源接口 ====================

/**
 * 扫码获取商品信息
 */
async function scanProduct(productCode: string): Promise<unknown> {
  return request('GET', `/api/trace/scan/${productCode}`);
}

/**
 * 农户提交种植信息
 */
async function farmerSubmit(data: {
  product_code: string;
  planting_date: string;
  harvest_date: string;
  planting_location: string;
  planting_area: string;
  fertilizer_info?: string;
  pesticide_info?: string;
  notes?: string;
}): Promise<unknown> {
  return request('POST', '/api/trace/farmer/submit', data);
}

/**
 * 运输方提交物流信息
 */
async function logisticsSubmit(data: {
  product_code: string;
  transport_company: string;
  vehicle_number: string;
  driver_name: string;
  driver_phone: string;
  departure_time: string;
  arrival_time: string;
  departure_location: string;
  arrival_location: string;
  temperature?: string;
  notes?: string;
}): Promise<unknown> {
  return request('POST', '/api/trace/logistics/submit', data);
}

/**
 * 工厂提交加工信息
 */
async function factorySubmit(data: {
  product_code: string;
  factory_name: string;
  processing_date: string;
  processing_method: string;
  quality_check_result: string;
  batch_number: string;
  production_license?: string;
  notes?: string;
}): Promise<unknown> {
  return request('POST', '/api/trace/factory/submit', data);
}

/**
 * 商店提交入库信息
 */
async function storeSubmit(data: {
  product_code: string;
  store_name: string;
  store_address: string;
  contact_phone: string;
  storage_condition: string;
  shelf_life: string;
  price: string;
  notes?: string;
}): Promise<unknown> {
  return request('POST', '/api/trace/store/submit', data);
}

// ==================== 用户管理接口 ====================

/**
 * 获取用户列表
 */
async function getUsers(role?: string): Promise<unknown> {
  const params = role ? `?role=${role}` : '';
  return request('GET', `/api/admin/users${params}`);
}

/**
 * 创建用户
 */
async function createUser(data: {
  username: string;
  password: string;
  role: string;
  real_name?: string;
  company_name?: string;
  contact_phone?: string;
}): Promise<unknown> {
  return request('POST', '/api/admin/users', data);
}

/**
 * 更新用户
 */
async function updateUser(userId: number, data: {
  real_name?: string;
  company_name?: string;
  contact_phone?: string;
  is_active?: boolean;
}): Promise<unknown> {
  return request('PUT', `/api/admin/users/${userId}`, data);
}

/**
 * 删除用户
 */
async function deleteUser(userId: number): Promise<unknown> {
  return request('DELETE', `/api/admin/users/${userId}`);
}

// ==================== 区块链接口 ====================

/**
 * 获取区块链概览
 */
async function getBlockchainOverview(): Promise<unknown> {
  return request('GET', '/api/admin/blockchain/overview');
}

// ==================== 系统设置接口 ====================

/**
 * 获取系统设置
 */
async function getSystemSettings(): Promise<unknown> {
  return request('GET', '/api/admin/system-settings');
}

/**
 * 更新系统设置
 */
async function updateSystemSettings(data: {
  system_name: string;
  system_subtitle?: string;
  company_name?: string;
  contact_phone?: string;
  contact_email?: string;
  service_model_name?: string;
  service_model_provider?: string;
  service_model_base_url?: string;
  service_model_api_key?: string;
  service_knowledge_base?: string;
}): Promise<unknown> {
  return request('PUT', '/api/admin/system-settings', data);
}

/**
 * 测试客服聊天
 */
async function testChat(message: string, history?: Array<{ role: string; content: string }>): Promise<unknown> {
  return request('POST', '/api/admin/system-settings/test-chat', { message, history });
}

/**
 * 公开客服聊天
 */
async function publicChat(message: string, history?: Array<{ role: string; content: string }>): Promise<unknown> {
  return request('POST', '/api/admin/system-settings/public-chat', { message, history });
}

// ==================== 操作日志接口 ====================

/**
 * 获取操作日志
 */
async function getOperationLogs(params?: {
  username?: string;
  action?: string;
  resource_type?: string;
  limit?: number;
}): Promise<unknown> {
  const searchParams = new URLSearchParams();
  if (params?.username) searchParams.append('username', params.username);
  if (params?.action) searchParams.append('action', params.action);
  if (params?.resource_type) searchParams.append('resource_type', params.resource_type);
  if (params?.limit) searchParams.append('limit', params.limit.toString());

  const queryString = searchParams.toString();
  return request('GET', `/api/admin/logs/operations${queryString ? `?${queryString}` : ''}`);
}

// ==================== 审核管理接口 ====================

/**
 * 提交资料修改申请
 */
async function createProfileChangeRequest(data: {
  real_name?: string;
  company_name?: string;
  contact_phone?: string;
  reason?: string;
}): Promise<unknown> {
  return request('POST', '/api/profile-change-requests', data);
}

/**
 * 获取我的资料修改申请
 */
async function getMyProfileChangeRequests(): Promise<unknown> {
  return request('GET', '/api/profile-change-requests/me');
}

/**
 * 获取资料修改申请列表(管理员)
 */
async function getProfileChangeRequests(status?: string): Promise<unknown> {
  const params = status ? `?status_filter=${status}` : '';
  return request('GET', `/api/admin/profile-change-requests${params}`);
}

/**
 * 审核资料修改申请
 */
async function reviewProfileChangeRequest(requestId: number, action: 'approved' | 'rejected', comment?: string): Promise<unknown> {
  return request('POST', `/api/admin/profile-change-requests/${requestId}/review`, { action, comment });
}

/**
 * 创建入驻邀请
 */
async function createOnboardingInvite(data: {
  role: string;
  department_name?: string;
  note?: string;
  expires_in_days?: number;
}): Promise<unknown> {
  return request('POST', '/api/admin/onboarding-invites', data);
}

/**
 * 获取入驻邀请列表
 */
async function getOnboardingInvites(): Promise<unknown> {
  return request('GET', '/api/admin/onboarding-invites');
}

/**
 * 获取入驻邀请详情
 */
async function getOnboardingInvite(token: string): Promise<unknown> {
  return request('GET', `/api/onboarding/invites/${token}`);
}

/**
 * 提交入驻申请
 */
async function applyOnboarding(token: string, data: {
  username: string;
  password: string;
  real_name: string;
  company_name: string;
  contact_phone: string;
  qualification_docs?: string[];
}): Promise<unknown> {
  return request('POST', `/api/onboarding/invites/${token}/apply`, data);
}

/**
 * 获取入驻申请列表
 */
async function getOnboardingApplications(status?: string): Promise<unknown> {
  const params = status ? `?status_filter=${status}` : '';
  return request('GET', `/api/admin/onboarding-applications${params}`);
}

/**
 * 审核入驻申请
 */
async function reviewOnboardingApplication(applicationId: number, action: 'approved' | 'rejected', comment?: string): Promise<unknown> {
  return request('POST', `/api/admin/onboarding-applications/${applicationId}/review`, { action, comment });
}

// ==================== 农户/运输/工厂/商店接口 ====================

/**
 * 获取农户待处理商品
 */
async function getFarmerAssignedProducts(): Promise<unknown> {
  return request('GET', '/api/farmer/assigned-products');
}

/**
 * 获取农户已完成任务
 */
async function getFarmerCompletedTasks(): Promise<unknown> {
  return request('GET', '/api/farmer/completed-tasks');
}

/**
 * 获取运输方已完成任务
 */
async function getLogisticsCompletedTasks(): Promise<unknown> {
  return request('GET', '/api/logistics/completed-tasks');
}

/**
 * 获取工厂已完成任务
 */
async function getFactoryCompletedTasks(): Promise<unknown> {
  return request('GET', '/api/factory/completed-tasks');
}

/**
 * 获取商店已完成任务
 */
async function getStoreCompletedTasks(): Promise<unknown> {
  return request('GET', '/api/store/completed-tasks');
}

// ==================== CLI 命令处理 ====================

async function main() {
  const args = process.argv.slice(2);
  const command = args[0];

  try {
    switch (command) {
      case 'login':
        if (args.length < 3) {
          console.log('Usage: client.ts login <username> <password>');
          process.exit(1);
        }
        const loginResult = await login(args[1], args[2]);
        console.log(JSON.stringify(loginResult, null, 2));
        break;

      case 'me':
        const me = await getCurrentUser();
        console.log(JSON.stringify(me, null, 2));
        break;

      case 'products':
        const productAction = args[1] || 'list';
        switch (productAction) {
          case 'list':
            const products = await getProducts(args[2]);
            console.log(JSON.stringify(products, null, 2));
            break;
          case 'get':
            if (!args[2]) {
              console.log('Usage: client.ts products get <product_code>');
              process.exit(1);
            }
            const product = await getProduct(args[2]);
            console.log(JSON.stringify(product, null, 2));
            break;
          case 'create':
            console.log('Usage: client.ts products create <json_data>');
            break;
          case 'assign':
            if (args.length < 4) {
              console.log('Usage: client.ts products assign <product_code> <farmer_id>');
              process.exit(1);
            }
            const assignResult = await assignProduct(args[2], parseInt(args[3]));
            console.log(JSON.stringify(assignResult, null, 2));
            break;
          default:
            console.log('Unknown products action:', productAction);
        }
        break;

      case 'trace':
        const traceAction = args[1];
        switch (traceAction) {
          case 'scan':
            if (!args[2]) {
              console.log('Usage: client.ts trace scan <product_code>');
              process.exit(1);
            }
            const scanResult = await scanProduct(args[2]);
            console.log(JSON.stringify(scanResult, null, 2));
            break;
          default:
            console.log('Unknown trace action:', traceAction);
        }
        break;

      case 'users':
        const userAction = args[1] || 'list';
        switch (userAction) {
          case 'list':
            const users = await getUsers(args[2]);
            console.log(JSON.stringify(users, null, 2));
            break;
          case 'create':
          case 'update':
          case 'delete':
            console.log(`Usage: client.ts users ${userAction} ...`);
            break;
          default:
            console.log('Unknown users action:', userAction);
        }
        break;

      case 'blockchain':
        const blockchain = await getBlockchainOverview();
        console.log(JSON.stringify(blockchain, null, 2));
        break;

      case 'settings':
        const settingsAction = args[1] || 'get';
        switch (settingsAction) {
          case 'get':
            const settings = await getSystemSettings();
            console.log(JSON.stringify(settings, null, 2));
            break;
          default:
            console.log('Unknown settings action:', settingsAction);
        }
        break;

      case 'logs':
        const logs = await getOperationLogs();
        console.log(JSON.stringify(logs, null, 2));
        break;

      case 'approval':
        const approvalAction = args[1];
        switch (approvalAction) {
          case 'invites':
            const invites = await getOnboardingInvites();
            console.log(JSON.stringify(invites, null, 2));
            break;
          case 'applications':
            const applications = await getOnboardingApplications(args[2]);
            console.log(JSON.stringify(applications, null, 2));
            break;
          default:
            console.log('Unknown approval action:', approvalAction);
        }
        break;

      case 'farmer':
        const farmerAction = args[1] || 'assigned';
        switch (farmerAction) {
          case 'assigned':
            const assigned = await getFarmerAssignedProducts();
            console.log(JSON.stringify(assigned, null, 2));
            break;
          case 'completed':
            const completed = await getFarmerCompletedTasks();
            console.log(JSON.stringify(completed, null, 2));
            break;
          default:
            console.log('Unknown farmer action:', farmerAction);
        }
        break;

      case 'help':
      default:
        console.log(`
农产品区块链溯源系统 API 客户端

使用:
  npx ts-node scripts/client.ts <command> [options]

命令列表:
  login <username> <password>  登录获取Token
  me                           获取当前用户信息
  products [list|get|assign]   商品管理
  trace scan <code>            扫码溯源
  users [list]                 用户管理
  blockchain                   区块链概览
  settings [get]               系统设置
  logs                         操作日志
  approval [invites|apps]      审核管理
  farmer [assigned|completed]  农户任务

环境变量:
  AGRI_TRACE_BASE_URL  API基础地址
  AGRI_TRACE_TOKEN     JWT Token
        `);
    }
  } catch (error) {
    console.error('Error:', error instanceof Error ? error.message : error);
    process.exit(1);
  }
}

main();
