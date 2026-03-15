/*
2026-03-12
移动端统一配置入口。
二维码和提交接口都依赖这里的 API 地址，切换联调环境时只改这一处。
*/
export const API_BASE_URL = 'http://127.0.0.1:8000'

export function toAbsoluteUrl(path) {
  if (!path) {
    return ''
  }
  if (/^https?:\/\//.test(path)) {
    return path
  }
  return `${API_BASE_URL}/${String(path).replace(/^\//, '')}`
}
