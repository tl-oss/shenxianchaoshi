import { defineStore } from 'pinia'
import { login, logout, getUserInfo, changePassword } from '@/api/auth'
import { getToken, setToken, removeToken } from '@/utils/auth'
import { asyncRoutes, constantRoutes, resetRouter } from '@/router'

const hasPermission = (roles, route) => {
  if (route.meta && route.meta.roles) {
    return roles.some(role => route.meta.roles.includes(role))
  }
  return true
}

const filterAsyncRoutes = (routes, roles) => {
  const res = []
  routes.forEach(route => {
    const tmp = { ...route }
    if (hasPermission(roles, tmp)) {
      if (tmp.children) {
        tmp.children = filterAsyncRoutes(tmp.children, roles)
      }
      res.push(tmp)
    }
  })
  return res
}

export const useUserStore = defineStore('user', {
  state: () => ({
    token: getToken() || '',
    userInfo: {},
    roles: [],
    permissions: [],
    routes: [],
    addRoutes: []
  }),
  actions: {
    async login(userInfo) {
      const { username, password, rememberMe } = userInfo
      try {
        // #region debug-point H2
        fetch('http://127.0.0.1:7777/event', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            sessionId: 'frontend-login-error',
            runId: 'run-2-post-fix',
            hypothesisId: 'H2',
            location: 'frontend/src/stores/user.js:login',
            message: 'Frontend login request (FIXED: using account field)',
            level: 'info',
            timestamp: Date.now(),
            data: {
              requestField: 'account',
              requestValue: username.trim(),
              requestData: { account: username.trim(), password: '***' }
            }
          })
        }).catch(() => {})
        // #endregion
        const res = await login({ account: username.trim(), password })
        // #region debug-point H3
        fetch('http://127.0.0.1:7777/event', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            sessionId: 'frontend-login-error',
            runId: 'run-2-post-fix',
            hypothesisId: 'H3',
            location: 'frontend/src/stores/user.js:login',
            message: 'Frontend login response (FIXED: reading access_token)',
            level: 'info',
            timestamp: Date.now(),
            data: {
              responseCode: res.code,
              responseMessage: res.message,
              hasAccessToken: !!res.data?.access_token,
              hasToken: !!res.data?.token,
              dataKeys: Object.keys(res.data || {})
            }
          })
        }).catch(() => {})
        // #endregion
        const { access_token, user } = res.data
        this.token = access_token
        this.userInfo = user
        this.roles = user.role ? [user.role.code] : []
        this.permissions = user.role?.permissions?.map(p => p.code) || []
        setToken(access_token, rememberMe)
        return res
      } catch (error) {
        // #region debug-point H3
        fetch('http://127.0.0.1:7777/event', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            sessionId: 'frontend-login-error',
            runId: 'run-2-post-fix',
            hypothesisId: 'H3',
            location: 'frontend/src/stores/user.js:login',
            message: 'Frontend login error',
            level: 'error',
            timestamp: Date.now(),
            data: {
              errorMessage: error.message,
              errorResponse: error.response?.data
            }
          })
        }).catch(() => {})
        // #endregion
        return Promise.reject(error)
      }
    },
    async getUserInfo() {
      try {
        const res = await getUserInfo()
        const user = res.data
        this.userInfo = user
        this.roles = user.role ? [user.role.code] : []
        this.permissions = user.role?.permissions?.map(p => p.code) || []
        return res
      } catch (error) {
        return Promise.reject(error)
      }
    },
    async generateRoutes() {
      let accessedRoutes
      if (this.roles.includes('admin')) {
        accessedRoutes = asyncRoutes || []
      } else {
        accessedRoutes = filterAsyncRoutes(asyncRoutes, this.roles)
      }
      this.addRoutes = accessedRoutes
      this.routes = constantRoutes.concat(accessedRoutes)
      return accessedRoutes
    },
    async changePassword(data) {
      try {
        const res = await changePassword(data)
        return res
      } catch (error) {
        return Promise.reject(error)
      }
    },
    async logout() {
      try {
        await logout()
      } catch (error) {
        console.error('Logout error:', error)
      } finally {
        this.token = ''
        this.userInfo = {}
        this.roles = []
        this.permissions = []
        this.routes = []
        this.addRoutes = []
        removeToken()
        resetRouter()
      }
    },
    async resetToken() {
      this.token = ''
      this.userInfo = {}
      this.roles = []
      this.permissions = []
      this.routes = []
      this.addRoutes = []
      removeToken()
    }
  },
  persist: {
    key: 'user-store',
    storage: localStorage,
    paths: ['token', 'userInfo', 'roles', 'permissions']
  }
})
