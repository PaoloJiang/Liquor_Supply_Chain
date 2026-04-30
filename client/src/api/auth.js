import request from './axios'

export default {
  login(username, password) {
    return request({
      url: '/auth/login',
      method: 'POST',
      data: { username, password }
    }).then(response => {
      // axios interceptor has already unwrapped the response
      if (response.token && response.user) {
        return response
      }
      // Fallback for response.data structure
      if (response.data && response.data.token) {
        return response.data
      }
      throw new Error('登录响应格式错误')
    })
  },
  
  register(data) {
    return request({
      url: '/auth/register',
      method: 'POST',
      data
    })
  },
  
  getCurrentUser() {
    return request({
      url: '/auth/me',
      method: 'GET'
    })
  },
  
  changePassword(data) {
    return request({
      url: '/auth/change-password',
      method: 'POST',
      data
    })
  }
}

export const authAPI = {
  login: async (username, password) => {
    try {
      const response = await request({
        url: '/auth/login',
        method: 'POST',
        data: { username, password }
      })

      // axios interceptor has already unwrapped the response
      // response is already {token, user} structure
      if (response.token && response.user) {
        return {
          token: response.token,
          user: response.user
        }
      }
      // Fallback for case where response still has .data
      if (response.data && response.data.token) {
        return {
          token: response.data.token,
          user: response.data.user
        }
      }
      throw new Error('登录响应格式错误')
    } catch (error) {
      console.error('Login API error:', error)
      throw error
    }
  },
  
  register: (data) => request({
    url: '/auth/register',
    method: 'POST',
    data
  }),
  
  getCurrentUser: () => request({
    url: '/auth/me',
    method: 'GET'
  }),
  
  changePassword: (data) => request({
    url: '/auth/change-password',
    method: 'POST',
    data
  })
}
