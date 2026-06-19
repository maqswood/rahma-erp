import api from './axios'
export const getSuppliers = (params?: object) => api.get('/suppliers/', { params })
export const createSupplier = (data: object) => api.post('/suppliers/', data)
export const updateSupplier = (id: string, data: object) => api.patch(`/suppliers/${id}/`, data)
