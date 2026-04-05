/*
2026-03-15
部署时移动端需要支持同源 API，否则一旦改成由后端直接托管静态资源，就还得额外配代理。
这里不能用简单的 `||` 回退，因为构建阶段显式传空字符串时应该保留为空，不能再掉回 127.0.0.1。
*/
const rawApiBaseUrl = import.meta.env.VITE_API_BASE_URL
const defaultBaseUrl = typeof window !== 'undefined' ? window.location.origin : ''

export const API_BASE_URL = rawApiBaseUrl === undefined ? defaultBaseUrl : rawApiBaseUrl

export function toAbsoluteUrl(path) {
  if (!path) {
    return ''
  }
  if (/^https?:\/\//.test(path)) {
    return path
  }
  return `${API_BASE_URL}/${String(path).replace(/^\//, '')}`
}
