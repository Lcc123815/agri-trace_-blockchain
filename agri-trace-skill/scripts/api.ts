/**
 * 农产品区块链溯源系统 API 函数封装
 */

import ZAI from 'z-ai-web-dev-sdk';

// API配置
const BASE_URL = process.env.AGRI_TRACE_BASE_URL || 'https://yyy.mytx.fun';
let TOKEN = process.env.AGRI_TRACE_TOKEN || '';

// 初始化SDK
let zaiInstance: Awaited<ReturnType<typeof ZAI.create>> | null = null;

async function getZAI() {
  if (!zaiInstance) {
    zaiInstance = await ZAI.create();
  }
  return zaiInstance;
}

/**
 * HTTP请求封装
 */
async function httpRequest(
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

// ==================== 导出的API函数 ====================

export const agriTraceAPI = {
  // ==================== 认证接口 ====================
  
  /**
   * 登录获取Token
   * @param username 用户名
   * @param password 密码
   */
  async login(username: string, password: string): Promise<{ access_token: string; token_type: string }> {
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
  },

  /**
   * 获取当前用户信息
   */
  async getCurrentUser(): Promise<unknown> {
    return httpRequest('GET', '/api/auth/me');
  },

  /**
   * 更新用户资料
   */
  async updateProfile(data: {
    real_name?: string;
    company_name?: string;
    contact_phone?: string;
    current_password?: string;
    new_password?: string;
  }): Promise<unknown> {
    return httpRequest('PUT', '/api/auth/me', data);
  },

  // ==================== 商品管理接口 ====================

  /**
   * 创建商品
   */
  async createProduct(data: {
    product_name: string;
    category?: string;
    description?: string;
  }): Promise<unknown> {
    return httpRequest('POST', '/api/admin/products/create', data);
  },

  /**
   * 获取商品列表
   */
  async getProducts(status?: string): Promise<unknown> {
    const params = status ? `?status=${status}` : '';
    return httpRequest('GET', `/api/admin/products/list${params}`);
  },

  /**
   * 获取商品详情
   */
  async getProduct(productCode: string): Promise<unknown> {
    return httpRequest('GET', `/api/admin/products/${productCode}`);
  },

  /**
   * 下发商品给农户
   */
  async assignProduct(productCode: string, farmerId: number): Promise<unknown> {
    return httpRequest('POST', `/api/admin/products/${productCode}/assign`, { farmer_id: farmerId });
  },

  // ==================== 溯源接口 ====================

  /**
   * 扫码获取商品信息
   */
  async scanProduct(productCode: string): Promise<unknown> {
    return httpRequest('GET', `/api/trace/scan/${productCode}`);
  },

  /**
   * 农户提交种植信息
   */
  async farmerSubmit(data: {
    product_code: string;
    planting_date: string;
    harvest_date: string;
    planting_location: string;
    planting_area: string;
    fertilizer_info?: string;
    pesticide_info?: string;
    notes?: string;
  }): Promise<unknown> {
    return httpRequest('POST', '/api/trace/farmer/submit', data);
  },

  /**
   * 运输方提交物流信息
   */
  async logisticsSubmit(data: {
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
    return httpRequest('POST', '/api/trace/logistics/submit', data);
  },

  /**
   * 工厂提交加工信息
   */
  async factorySubmit(data: {
    product_code: string;
    factory_name: string;
    processing_date: string;
    processing_method: string;
    quality_check_result: string;
    batch_number: string;
    production_license?: string;
    notes?: string;
  }): Promise<unknown> {
    return httpRequest('POST', '/api/trace/factory/submit', data);
  },

  /**
   * 商店提交入库信息
   */
  async storeSubmit(data: {
    product_code: string;
    store_name: string;
    store_address: string;
    contact_phone: string;
    storage_condition: string;
    shelf_life: string;
    price: string;
    notes?: string;
  }): Promise<unknown> {
    return httpRequest('POST', '/api/trace/store/submit', data);
  },

  // ==================== 用户管理接口 ====================

  /**
   * 获取用户列表
   */
  async getUsers(role?: string): Promise<unknown> {
    const params = role ? `?role=${role}` : '';
    return httpRequest('GET', `/api/admin/users${params}`);
  },

  /**
   * 创建用户
   */
  async createUser(data: {
    username: string;
    password: string;
    role: string;
    real_name?: string;
    company_name?: string;
    contact_phone?: string;
  }): Promise<unknown> {
    return httpRequest('POST', '/api/admin/users', data);
  },

  /**
   * 更新用户
   */
  async updateUser(userId: number, data: {
    real_name?: string;
    company_name?: string;
    contact_phone?: string;
    is_active?: boolean;
  }): Promise<unknown> {
    return httpRequest('PUT', `/api/admin/users/${userId}`, data);
  },

  /**
   * 删除用户
   */
  async deleteUser(userId: number): Promise<unknown> {
    return httpRequest('DELETE', `/api/admin/users/${userId}`);
  },

  // ==================== 区块链接口 ====================

  /**
   * 获取区块链概览
   */
  async getBlockchainOverview(): Promise<unknown> {
    return httpRequest('GET', '/api/admin/blockchain/overview');
  },

  // ==================== 系统设置接口 ====================

  /**
   * 获取系统设置
   */
  async getSystemSettings(): Promise<unknown> {
    return httpRequest('GET', '/api/admin/system-settings');
  },

  /**
   * 更新系统设置
   */
  async updateSystemSettings(data: {
    system_name: string;
    system_subtitle?: string;
    company_name?: string;
    contact_phone?: string;
    contact_email?: string;
  }): Promise<unknown> {
    return httpRequest('PUT', '/api/admin/system-settings', data);
  },

  /**
   * 测试客服聊天
   */
  async testChat(message: string, history?: Array<{ role: string; content: string }>): Promise<unknown> {
    return httpRequest('POST', '/api/admin/system-settings/test-chat', { message, history });
  },

  /**
   * 公开客服聊天
   */
  async publicChat(message: string, history?: Array<{ role: string; content: string }>): Promise<unknown> {
    return httpRequest('POST', '/api/admin/system-settings/public-chat', { message, history });
  },

  // ==================== 操作日志接口 ====================

  /**
   * 获取操作日志
   */
  async getOperationLogs(params?: {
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
    return httpRequest('GET', `/api/admin/logs/operations${queryString ? `?${queryString}` : ''}`);
  },

  // ==================== 审核管理接口 ====================

  /**
   * 创建入驻邀请
   */
  async createOnboardingInvite(data: {
    role: string;
    department_name?: string;
    note?: string;
    expires_in_days?: number;
  }): Promise<unknown> {
    return httpRequest('POST', '/api/admin/onboarding-invites', data);
  },

  /**
   * 获取入驻邀请列表
   */
  async getOnboardingInvites(): Promise<unknown> {
    return httpRequest('GET', '/api/admin/onboarding-invites');
  },

  /**
   * 获取入驻邀请详情
   */
  async getOnboardingInvite(token: string): Promise<unknown> {
    return httpRequest('GET', `/api/onboarding/invites/${token}`);
  },

  /**
   * 提交入驻申请
   */
  async applyOnboarding(token: string, data: {
    username: string;
    password: string;
    real_name: string;
    company_name: string;
    contact_phone: string;
    qualification_docs?: string[];
  }): Promise<unknown> {
    return httpRequest('POST', `/api/onboarding/invites/${token}/apply`, data);
  },

  /**
   * 获取入驻申请列表
   */
  async getOnboardingApplications(status?: string): Promise<unknown> {
    const params = status ? `?status_filter=${status}` : '';
    return httpRequest('GET', `/api/admin/onboarding-applications${params}`);
  },

  /**
   * 审核入驻申请
   */
  async reviewOnboardingApplication(applicationId: number, action: 'approved' | 'rejected', comment?: string): Promise<unknown> {
    return httpRequest('POST', `/api/admin/onboarding-applications/${applicationId}/review`, { action, comment });
  },

  // ==================== 角色任务接口 ====================

  /**
   * 获取农户待处理商品
   */
  async getFarmerAssignedProducts(): Promise<unknown> {
    return httpRequest('GET', '/api/farmer/assigned-products');
  },

  /**
   * 获取农户已完成任务
   */
  async getFarmerCompletedTasks(): Promise<unknown> {
    return httpRequest('GET', '/api/farmer/completed-tasks');
  },

  /**
   * 获取运输方已完成任务
   */
  async getLogisticsCompletedTasks(): Promise<unknown> {
    return httpRequest('GET', '/api/logistics/completed-tasks');
  },

  /**
   * 获取工厂已完成任务
   */
  async getFactoryCompletedTasks(): Promise<unknown> {
    return httpRequest('GET', '/api/factory/completed-tasks');
  },

  /**
   * 获取商店已完成任务
   */
  async getStoreCompletedTasks(): Promise<unknown> {
    return httpRequest('GET', '/api/store/completed-tasks');
  },

  // ==================== 工具方法 ====================

  /**
   * 设置Token
   */
  setToken(token: string): void {
    TOKEN = token;
  },

  /**
   * 获取当前Token
   */
  getToken(): string {
    return TOKEN;
  },

  /**
   * 设置基础URL
   */
  setBaseUrl(url: string): void {
    (globalThis as any).AGRI_TRACE_BASE_URL = url;
  },
};

// 默认导出
export default agriTraceAPI;
