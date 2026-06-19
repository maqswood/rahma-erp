import api from './axios'
export const getBranches = (params?: object) => api.get('/branches/', { params })
export const getBranch = (id: string) => api.get(`/branches/${id}/`)
export const createBranch = (data: object) => api.post('/branches/', data)
export const updateBranch = (id: string, data: object) => api.patch(`/branches/${id}/`, data)
export const deleteBranch = (id: string) => api.delete(`/branches/${id}/`)
