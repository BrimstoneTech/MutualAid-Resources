import axios, { AxiosInstance, AxiosError } from 'axios'

// Create axios instance
const api: AxiosInstance = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000',
  headers: {
    'Content-Type': 'application/json',
  },
})

// Add request interceptor to include token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token')
    if (token && config.headers) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Add response interceptor to handle errors
api.interceptors.response.use(
  (response) => response,
  (error: AxiosError) => {
    if (error.response) {
      const { status } = error.response
      
      if (status === 401) {
        // Token expired or invalid
        localStorage.removeItem('token')
        localStorage.removeItem('user')
        window.location.href = '/login'
      }
    }
    
    return Promise.reject(error)
  }
)

// Auth endpoints
export const authApi = {
  register: (data: any) => api.post('/auth/register', data),
  login: (data: { email: string; password: string }) => 
    api.post('/auth/token', `username=${data.email}&password=${data.password}`, {
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    }),
  verify: (email: string, code: string) => api.post('/auth/verify', { email, code }),
  resendVerification: (email: string) => api.post('/auth/resend-verification', { email }),
  me: () => api.get('/auth/me'),
  refresh: () => api.post('/auth/refresh'),
}

// User endpoints
export const userApi = {
  getMe: () => api.get('/users/me'),
  updateMe: (data: any) => api.put('/users/me', data),
  uploadAvatar: (file: File) => {
    const formData = new FormData()
    formData.append('file', file)
    return api.post('/users/me/avatar', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  },
  getById: (id: number) => api.get(`/users/${id}`),
  list: (params?: any) => api.get('/users', { params }),
  updateReputation: (userId: number, amount: number) => 
    api.put(`/users/${userId}/reputation`, { amount }),
}

// Post endpoints
export const postApi = {
  create: (data: any) => api.post('/posts', data),
  list: (params?: any) => api.get('/posts', { params }),
  nearby: (params: { latitude: number; longitude: number; radius_km?: number; limit?: number }) => 
    api.get('/posts/nearby', { params }),
  getById: (id: number) => api.get(`/posts/${id}`),
  update: (id: number, data: any) => api.put(`/posts/${id}`, data),
  delete: (id: number) => api.delete(`/posts/${id}`),
  uploadImages: (id: number, files: File[]) => {
    const formData = new FormData()
    files.forEach((file) => formData.append('files', file))
    return api.post(`/posts/${id}/images`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  },
  deleteImage: (postId: number, imageId: number) => 
    api.delete(`/posts/${postId}/images/${imageId}`),
  claim: (id: number) => api.post(`/posts/${id}/claim`),
  complete: (id: number) => api.post(`/posts/${id}/complete`),
}

// Category endpoints
export const categoryApi = {
  list: () => api.get('/categories'),
  getById: (id: number) => api.get(`/categories/${id}`),
  create: (data: any) => api.post('/categories', data),
  update: (id: number, data: any) => api.put(`/categories/${id}`, data),
  delete: (id: number) => api.delete(`/categories/${id}`),
}

// Message endpoints
export const messageApi = {
  createConversation: (data: { recipient_id: number; content: string; post_id?: number }) => 
    api.post('/messages/conversations', data),
  listConversations: () => api.get('/messages/conversations'),
  getConversation: (id: number) => api.get(`/messages/conversations/${id}`),
  sendMessage: (conversationId: number, data: { content: string }) => 
    api.post(`/messages/conversations/${conversationId}/messages`, data),
  listMessages: (params?: { conversation_id?: number }) => api.get('/messages', { params }),
  markAsRead: (id: number) => api.put(`/messages/${id}/read`),
  getUnreadCount: () => api.get('/messages/unread/count'),
}

// Health check
export const healthApi = {
  check: () => api.get('/health'),
  dbCheck: () => api.get('/health/db'),
}

export default api
