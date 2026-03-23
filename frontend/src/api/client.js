import axios from 'axios'

const api = axios.create({ baseURL: 'http://localhost:8000' })

export async function predictImage(file) {
  const form = new FormData()
  form.append('file', file)
  const res = await api.post('/api/image/predict', form, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
  return res.data
}

export async function predictTabular(payload) {
  const res = await api.post('/api/tabular/predict', payload)
  return res.data
}

export async function generateReport(payload) {
  const res = await api.post('/api/report/generate', payload, {
    responseType: 'blob',
  })
  return res.data
}

export default api
