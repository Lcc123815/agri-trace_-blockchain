/**
 * 全局配置文件
 */

// API基础地址
export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000'

// 应用标题
export const APP_TITLE = import.meta.env.VITE_APP_TITLE || '农产品溯源管理系统'

// 获取完整的资源URL
export function getResourceUrl(path: string): string {
  if (!path) return ''
  if (path.startsWith('http://') || path.startsWith('https://')) {
    return path
  }
  return `${API_BASE_URL}/${path.replace(/^\//, '')}`
}

// 获取多个资源URL
export function getResourceUrls(paths: string[]): string[] {
  return paths.map(path => getResourceUrl(path))
}
