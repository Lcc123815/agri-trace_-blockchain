/**
 * 全局配置文件
 */

/*
2026-03-15
部署时需要允许前端走同源 API，这样后台直接托管静态资源时不必再额外配一层反向代理。
因此这里不能再用简单的 `||` 回退，否则传空字符串时会被误判成开发地址。
*/
const rawApiBaseUrl = import.meta.env.VITE_API_BASE_URL
const defaultBaseUrl = typeof window !== 'undefined' ? window.location.origin : ''

// API基础地址
export const API_BASE_URL = rawApiBaseUrl === undefined ? defaultBaseUrl : rawApiBaseUrl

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
