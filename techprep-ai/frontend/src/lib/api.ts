import axios, { AxiosInstance, AxiosRequestConfig, AxiosResponse } from 'axios';
import { ApiResponse } from '../types';

// Create axios instance
const apiClient: AxiosInstance = axios.create({
  baseURL: import.meta.env.VITE_API_URL || '/v1',
  timeout: 30000,
  withCredentials: true,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor for adding auth token
apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');
    if (token && config.headers) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Response interceptor for handling errors and refreshing tokens
apiClient.interceptors.response.use(
  (response: AxiosResponse) => response,
  async (error) => {
    const originalRequest = error.config;

    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;

      try {
        const refreshToken = localStorage.getItem('refresh_token') || 
                            document.cookie.split('refresh_token=')[1]?.split(';')[0];

        if (refreshToken) {
          const response = await apiClient.post<ApiResponse<any>>('/auth/refresh', {
            refresh_token: refreshToken,
          });

          if (response.data.access_token) {
            localStorage.setItem('access_token', response.data.access_token);
            originalRequest.headers.Authorization = `Bearer ${response.data.access_token}`;
            return apiClient(originalRequest);
          }
        }
      } catch (refreshError) {
        // Clear tokens and redirect to login
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        window.location.href = '/login';
        return Promise.reject(refreshError);
      }
    }

    return Promise.reject(error);
  }
);

// Generic request methods
export const request = {
  get: <T = any>(url: string, config?: AxiosRequestConfig) =>
    apiClient.get<ApiResponse<T>>(url, config).then(res => res.data),

  post: <T = any>(url: string, data?: any, config?: AxiosRequestConfig) =>
    apiClient.post<ApiResponse<T>>(url, data, config).then(res => res.data),

  put: <T = any>(url: string, data?: any, config?: AxiosRequestConfig) =>
    apiClient.put<ApiResponse<T>>(url, data, config).then(res => res.data),

  patch: <T = any>(url: string, data?: any, config?: AxiosRequestConfig) =>
    apiClient.patch<ApiResponse<T>>(url, data, config).then(res => res.data),

  delete: <T = any>(url: string, config?: AxiosRequestConfig) =>
    apiClient.delete<ApiResponse<T>>(url, config).then(res => res.data),
};

// Auth endpoints
export const authApi = {
  register: (data: { username: string; email: string; password: string; full_name?: string }) =>
    request.post('/auth/register', data),

  login: (data: { email: string; password: string }) =>
    request.post<{ access_token: string; token_type: string; user: any }>('/auth/login', data),

  logout: () => request.post('/auth/logout'),

  me: () => request.get('/auth/me'),

  refresh: (refreshToken: string) =>
    request.post('/auth/refresh', { refresh_token: refreshToken }),
};

// Technologies endpoints
export const technologiesApi = {
  list: (params?: { visibility?: string; is_active?: boolean }) =>
    request.get<{ technologies: any[]; total: number }>('/technologies', { params }),

  listGlobal: () =>
    request.get<{ technologies: any[]; total: number }>('/technologies/global'),

  get: (id: string) =>
    request.get(`/technologies/${id}`),

  create: (data: {
    name: string;
    slug: string;
    description?: string;
    icon?: string;
    colour?: string;
    visibility?: string;
  }) => request.post('/technologies', data),

  update: (id: string, data: Partial<{
    name: string;
    description: string;
    visibility: string;
    is_active: boolean;
  }>) => request.put(`/technologies/${id}`, data),

  delete: (id: string) => request.delete(`/technologies/${id}`),

  restore: (id: string) => request.post(`/technologies/${id}/restore`),

  activate: (id: string) => request.post(`/technologies/${id}/activate`),
};

// Categories endpoints
export const categoriesApi = {
  list: (technologyId: string) =>
    request.get<{ categories: any[]; total: number }>(`/categories/technologies/${technologyId}`),

  get: (id: string) =>
    request.get(`/categories/${id}`),

  create: (data: {
    technology_id: string;
    name: string;
    description?: string;
    visibility?: string;
  }) => request.post('/categories', data),

  update: (id: string, data: Partial<{ name: string; description: string; visibility: string; is_active: boolean }>) =>
    request.put(`/categories/${id}`, data),

  delete: (id: string) => request.delete(`/categories/${id}`),
};

// Topics endpoints
export const topicsApi = {
  list: (categoryId: string) =>
    request.get<{ topics: any[]; total: number }>(`/topics/categories/${categoryId}`),

  get: (id: string) =>
    request.get(`/topics/${id}`),

  create: (data: {
    category_id: string;
    name: string;
    description?: string;
  }) => request.post('/topics', data),

  update: (id: string, data: Partial<{ name: string; description: string; is_active: boolean }>) =>
    request.put(`/topics/${id}`, data),

  delete: (id: string) => request.delete(`/topics/${id}`),
};

// Questions endpoints
export const questionsApi = {
  list: (topicId: string, params?: { difficulty?: string; status?: string; visibility?: string }) =>
    request.get<{ questions: any[]; total: number }>(`/questions/topics/${topicId}`, { params }),

  get: (id: string) =>
    request.get<{
      id: string;
      topic_id: string;
      question: string;
      short_answer?: string;
      detailed_answer?: string;
      practical_example?: string;
      real_world_use_case?: string;
      common_mistakes?: string;
      difficulty: string;
      question_type: string;
      experience_level?: string;
      estimated_reading_minutes: number;
      status: string;
      is_frequently_asked: boolean;
      visibility: string;
      created_by?: string;
      topic_name?: string;
      category_name?: string;
      technology_name?: string;
      created_at?: string;
      updated_at?: string;
    }>(`/questions/${id}`),

  create: (data: {
    topic_id: string;
    question: string;
    short_answer?: string;
    detailed_answer?: string;
    practical_example?: string;
    real_world_use_case?: string;
    common_mistakes?: string;
    difficulty?: string;
    question_type?: string;
    experience_level?: string;
    estimated_reading_minutes?: number;
    status?: string;
    is_frequently_asked?: boolean;
    visibility?: string;
  }) => request.post('/questions', data),

  update: (id: string, data: Partial<{
    difficulty: string;
    status: string;
    is_frequently_asked: boolean;
    visibility: string;
  }>) => request.put(`/questions/${id}`, data),

  delete: (id: string) => request.delete(`/questions/${id}`),

  restore: (id: string) => request.post(`/questions/${id}/restore`),

  toggleFAQ: (id: string) => request.post(`/questions/${id}/toggle-frequently-asked`),
};

// Progress endpoints
export const progressApi = {
  get: (questionId: string) =>
    request.get(`/progress/questions/${questionId}`),

  update: (questionId: string, data: Partial<{
    status: 'not_started' | 'learning' | 'completed' | 'needs_revision';
    confidence_level: number;
  }>) => request.patch(`/progress/questions/${questionId}`, data),
};

export default apiClient;