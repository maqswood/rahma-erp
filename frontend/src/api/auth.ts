import api from './axios'
export const login = (username: string, password: string) => api.post('/auth/login/', { username, password })
export const logout = (refresh: string) => api.post('/auth/logout/', { refresh })
export const getMe = () => api.get('/auth/me/')
export const changePassword = (data: object) => api.post('/auth/me/change-password/', data)
