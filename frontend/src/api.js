import axios from 'axios'

const API_BASE_URL = process.env.NODE_ENV === 'production' ? '' : 'http://localhost:5000'

const api = axios.create({
  baseURL: API_BASE_URL + '/api',
  timeout: 10000
})

// 請求攔截器
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('auth_token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// 回應攔截器
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('auth_token')
      // 通知 App.vue 更新登入狀態
      if (window.updateAuthStatus) {
        window.updateAuthStatus(false)
      }
      window.location.href = '/'
    }
    return Promise.reject(error)
  }
)

// 認證 API
export const authAPI = {
  login: (credentials) => api.post('/auth/login', credentials)
}

// 食物類別 API
export const foodCategoryAPI = {
  getAll: () => api.get('/food-categories'),
  create: (data) => api.post('/food-categories', data),
  update: (id, data) => api.put(`/food-categories/${id}`, data),
  delete: (id) => api.delete(`/food-categories/${id}`)
}

// 食物 API
export const foodAPI = {
  getAll: (params) => api.get('/foods', { params }),
  create: (data) => api.post('/foods', data),
  update: (id, data) => api.put(`/foods/${id}`, data),
  delete: (id) => api.delete(`/foods/${id}`)
}

// 飲食紀錄 API
export const mealRecordAPI = {
  getAll: (params) => api.get('/meal-records', { params }),
  create: (data) => api.post('/meal-records', data),
  update: (id, data) => api.put(`/meal-records/${id}`, data),
  delete: (id) => api.delete(`/meal-records/${id}`)
}

// 統計 API
export const statisticsAPI = {
  get: (params) => api.get('/statistics', { params })
}

export default api