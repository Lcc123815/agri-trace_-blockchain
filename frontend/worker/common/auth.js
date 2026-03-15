const TOKEN_KEY = 'traceability_mobile_token'
const USER_KEY = 'traceability_mobile_user'

export function getToken() {
  return uni.getStorageSync(TOKEN_KEY) || ''
}

export function setToken(token) {
  uni.setStorageSync(TOKEN_KEY, token)
}

export function clearSession() {
  uni.removeStorageSync(TOKEN_KEY)
  uni.removeStorageSync(USER_KEY)
}

export function getUser() {
  return uni.getStorageSync(USER_KEY) || null
}

export function setUser(user) {
  uni.setStorageSync(USER_KEY, user)
}

export function mergeUserProfile(profile) {
  const current = getUser() || {}
  const next = {
    ...current,
    ...profile,
  }
  setUser(next)
  return next
}
