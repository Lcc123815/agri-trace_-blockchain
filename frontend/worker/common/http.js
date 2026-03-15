import { API_BASE_URL } from './config'
import { clearSession, getToken } from './auth'

function request(options) {
  const token = getToken()

  return new Promise((resolve, reject) => {
    uni.request({
      ...options,
      url: `${API_BASE_URL}${options.url}`,
      header: {
        ...(options.header || {}),
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
      },
      success: (res) => {
        if (res.statusCode >= 200 && res.statusCode < 300) {
          resolve(res.data)
          return
        }

        if (res.statusCode === 401) {
          clearSession()
          uni.reLaunch({ url: '/pages/login/index' })
        }

        reject(res.data)
      },
      fail: reject,
    })
  })
}

export function get(url, data) {
  return request({ url, method: 'GET', data })
}

export function postForm(url, form) {
  const payload = Object.entries(form)
    .map(([key, value]) => `${encodeURIComponent(key)}=${encodeURIComponent(value ?? '')}`)
    .join('&')

  return request({
    url,
    method: 'POST',
    data: payload,
    header: {
      'Content-Type': 'application/x-www-form-urlencoded',
    },
  })
}

export function post(url, data) {
  return request({
    url,
    method: 'POST',
    data,
    header: {
      'Content-Type': 'application/json',
    },
  })
}

export function put(url, data) {
  return request({
    url,
    method: 'PUT',
    data,
    header: {
      'Content-Type': 'application/json',
    },
  })
}

export function upload(url, formData, filePaths = []) {
  const token = getToken()
  const files = filePaths.map((path, index) => ({
    name: 'images',
    uri: path,
  }))

  return new Promise((resolve, reject) => {
    uni.uploadFile({
      url: `${API_BASE_URL}${url}`,
      files,
      formData,
      header: token ? { Authorization: `Bearer ${token}` } : {},
      success: (res) => {
        const data = JSON.parse(res.data || '{}')
        if (res.statusCode >= 200 && res.statusCode < 300) {
          resolve(data)
          return
        }
        reject(data)
      },
      fail: reject,
    })
  })
}

export function uploadSingle(url, filePath, fieldName = 'file', formData = {}) {
  const token = getToken()

  return new Promise((resolve, reject) => {
    uni.uploadFile({
      url: `${API_BASE_URL}${url}`,
      filePath,
      name: fieldName,
      formData,
      header: token ? { Authorization: `Bearer ${token}` } : {},
      success: (res) => {
        const data = JSON.parse(res.data || '{}')
        if (res.statusCode >= 200 && res.statusCode < 300) {
          resolve(data)
          return
        }
        reject(data)
      },
      fail: reject,
    })
  })
}
