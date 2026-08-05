import axios from 'axios'

const api = axios.create({ baseURL: '/api' })

export const tasksApi = {
  list: (status?: string) => api.get('/tasks', { params: { status } }),
  create: (data: any) => api.post('/tasks', data),
  update: (id: string, data: any) => api.put(`/tasks/${id}`, data),
  delete: (id: string) => api.delete(`/tasks/${id}`),
  stats: () => api.get('/tasks/stats/summary'),
}

export const learningsApi = {
  list: (category?: string) => api.get('/learnings', { params: { category } }),
  create: (data: any, file?: File) => {
    const fd = new FormData()
    fd.append('title', data.title || '')
    fd.append('content', data.content || '')
    fd.append('category', data.category || 'other')
    fd.append('source_url', data.source_url || '')
    fd.append('tags', (data.tags || []).join(','))
    if (file) fd.append('file', file)
    return api.post('/learnings', fd)
  },
  update: (id: string, data: any) => api.put(`/learnings/${id}`, data),
  delete: (id: string) => api.delete(`/learnings/${id}`),
  stats: () => api.get('/learnings/stats/summary'),
}

export const documentsApi = {
  list: (type?: string) => api.get('/documents', { params: { type } }),
  addUrl: (url: string, tags?: string[]) => api.post('/documents/url', { url, tags }),
  upload: (file: File) => { const f = new FormData(); f.append('file', file); return api.post('/documents/upload', f) },
  get: (id: string) => api.get(`/documents/${id}`),
  delete: (id: string) => api.delete(`/documents/${id}`),
  search: (q: string) => api.get('/documents/search/semantic', { params: { q } }),
}

export const reportsApi = {
  list: (type?: string) => api.get('/reports', { params: { type } }),
  generate: (type: string) => api.post('/reports/generate', { type }),
  update: (id: string, content: string) => api.put(`/reports/${id}`, { content }),
  delete: (id: string) => api.delete(`/reports/${id}`),
}

export const goalsApi = {
  list: (type?: string) => api.get('/goals', { params: { type } }),
  create: (data: any) => api.post('/goals', data),
  update: (id: string, data: any) => api.put(`/goals/${id}`, data),
  delete: (id: string) => api.delete(`/goals/${id}`),
}

export const agentApi = {
  chat: (message: string) => api.post('/agent/chat', { message }),
}

export const authApi = {
  register: (username: string, password: string) => api.post('/auth/register', { username, password }),
  login: (username: string, password: string) => api.post('/auth/login', { username, password }),
  logout: () => api.post('/auth/logout'),
  me: () => api.get('/auth/me'),
}

api.interceptors.response.use(
  (res) => res,
  (err) => {
    if (err.response?.status === 401 && window.location.pathname !== '/login') {
      window.location.href = '/login'
    }
    return Promise.reject(err)
  }
)
