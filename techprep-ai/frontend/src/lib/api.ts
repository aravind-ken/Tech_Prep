import axios, { AxiosInstance, AxiosRequestConfig, AxiosResponse } from 'axios';
import type {
  Bookmark,
  Category,
  Question,
  QuestionMetaOptions,
  SummaryStats,
  Technology,
  Topic,
  User,
} from '../types';

export function getErrorMessage(err: any, fallback = 'Something went wrong'): string {
  const detail = err?.response?.data?.detail;
  if (typeof detail === 'string') return detail;
  if (Array.isArray(detail) && detail.length > 0) {
    return detail.map((d: any) => d.msg || String(d)).join(', ');
  }
  return err?.response?.data?.message || err?.message || fallback;
}

const apiClient: AxiosInstance = axios.create({
  baseURL: import.meta.env.VITE_API_URL || '/v1',
  timeout: 30000,
  withCredentials: true,
  headers: {
    'Content-Type': 'application/json',
  },
});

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

apiClient.interceptors.response.use(
  (response: AxiosResponse) => response,
  (error) => {
    if (error.response?.status === 401) {
      const url = error.config?.url || '';
      const isAuthEndpoint = url.includes('/auth/login') || url.includes('/auth/register');
      if (!isAuthEndpoint) {
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        if (window.location.pathname !== '/login' && window.location.pathname !== '/register') {
          window.location.href = '/login';
        }
      }
    }
    return Promise.reject(error);
  }
);

export const request = {
  get: <T = any>(url: string, config?: AxiosRequestConfig) =>
    apiClient.get<T>(url, config).then((res) => res.data),

  post: <T = any>(url: string, data?: any, config?: AxiosRequestConfig) =>
    apiClient.post<T>(url, data, config).then((res) => res.data),

  put: <T = any>(url: string, data?: any, config?: AxiosRequestConfig) =>
    apiClient.put<T>(url, data, config).then((res) => res.data),

  patch: <T = any>(url: string, data?: any, config?: AxiosRequestConfig) =>
    apiClient.patch<T>(url, data, config).then((res) => res.data),

  delete: <T = any>(url: string, config?: AxiosRequestConfig) =>
    apiClient.delete<T>(url, config).then((res) => res.data),
};

export const authApi = {
  register: (data: { username: string; email: string; password: string; full_name?: string }) =>
    request.post<User>('/auth/register', data),

  login: (data: { email: string; password: string }) =>
    request.post<{ access_token: string; token_type: string; user: User }>('/auth/login', data),

  logout: () => request.post<{ message: string }>('/auth/logout'),

  me: () => request.get<User>('/auth/me'),

  refresh: (refreshToken: string) =>
    request.post<{ access_token: string; token_type: string }>('/auth/refresh', null, {
      params: { refresh_token: refreshToken },
    }),
};

export const technologiesApi = {
  list: (params?: { visibility?: string; is_active?: boolean }) =>
    request.get<{ technologies: Technology[]; total: number }>('/technologies', { params }),

  listGlobal: () =>
    request.get<{ technologies: Technology[]; total: number }>('/technologies/global'),

  getStats: () => request.get<SummaryStats>('/technologies/stats/summary'),

  get: (id: string) => request.get<Technology>(`/technologies/${id}`),

  create: (data: {
    name: string;
    slug: string;
    description?: string;
    icon?: string;
    colour?: string;
    visibility?: 'global' | 'private';
    is_active?: boolean;
  }) => request.post<Technology>('/technologies', data),

  update: (
    id: string,
    data: Partial<{
      name: string;
      slug: string;
      description: string;
      icon: string;
      colour: string;
      visibility: 'global' | 'private';
      is_active: boolean;
    }>
  ) => request.put<Technology>(`/technologies/${id}`, data),

  delete: (id: string) => request.delete<{ message: string; technology_id: string }>(`/technologies/${id}`),

  restore: (id: string) => request.post(`/technologies/${id}/restore`),

  activate: (id: string) => request.post(`/technologies/${id}/activate`),
};

export const categoriesApi = {
  listAll: (params?: { technology_id?: string; is_active?: boolean }) =>
    request.get<{ categories: Category[]; total: number }>('/categories', { params }),

  list: (technologyId: string) =>
    request.get<{ categories: Category[]; total: number }>(`/categories/technologies/${technologyId}`),

  get: (id: string) => request.get<Category>(`/categories/${id}`),

  create: (data: {
    technology_id: string;
    name: string;
    description?: string;
    visibility?: 'global' | 'private';
    is_active?: boolean;
  }) => request.post<Category>('/categories', data),

  update: (
    id: string,
    data: Partial<{ name: string; description: string; visibility: 'global' | 'private'; is_active: boolean }>
  ) => request.put<Category>(`/categories/${id}`, data),

  delete: (id: string) => request.delete(`/categories/${id}`),
};

export const topicsApi = {
  listAll: (params?: { category_id?: string; technology_id?: string; is_active?: boolean }) =>
    request.get<{ topics: Topic[]; total: number }>('/topics', { params }),

  list: (categoryId: string) =>
    request.get<{ topics: Topic[]; total: number }>(`/topics/categories/${categoryId}`),

  get: (id: string) => request.get<Topic>(`/topics/${id}`),

  create: (data: {
    category_id: string;
    name: string;
    description?: string;
    is_active?: boolean;
  }) => request.post<Topic>('/topics', data),

  update: (id: string, data: Partial<{ name: string; description: string; is_active: boolean }>) =>
    request.put<Topic>(`/topics/${id}`, data),

  delete: (id: string) => request.delete(`/topics/${id}`),
};

export const questionsApi = {
  getMetaOptions: () => request.get<QuestionMetaOptions>('/questions/meta/options'),

  listAll: (params?: {
    technology_id?: string;
    category_id?: string;
    topic_id?: string;
    difficulty?: string;
    question_type?: string;
    status?: string;
    visibility?: string;
    search?: string;
  }) => request.get<{ questions: Question[]; total: number }>('/questions', { params }),

  list: (
    topicId: string,
    params?: { difficulty?: string; question_type?: string; status?: string; visibility?: string }
  ) => request.get<{ questions: Question[]; total: number; topic_id: string }>(`/questions/topics/${topicId}`, { params }),

  get: (id: string) => request.get<Question>(`/questions/${id}`),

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
  }) => request.post<Question>('/questions', data),

  update: (
    id: string,
    data: Partial<{
      topic_id: string;
      question: string;
      short_answer: string;
      detailed_answer: string;
      practical_example: string;
      real_world_use_case: string;
      common_mistakes: string;
      difficulty: string;
      question_type: string;
      experience_level: string;
      estimated_reading_minutes: number;
      status: string;
      is_frequently_asked: boolean;
      visibility: string;
    }>
  ) => request.put<Question>(`/questions/${id}`, data),

  delete: (id: string) => request.delete<{ message: string; question_id: string }>(`/questions/${id}`),

  restore: (id: string) => request.post(`/questions/${id}/restore`),

  toggleFAQ: (id: string) => request.post(`/questions/${id}/toggle-frequently-asked`),
};

export const bookmarksApi = {
  toggle: (questionId: string) =>
    request.post<{ message: string; question_id: string; is_bookmarked: boolean }>(`/bookmarks/questions/${questionId}`),

  listMine: () => request.get<{ bookmarks: Bookmark[]; total: number }>('/bookmarks/me'),
};

export default apiClient;
