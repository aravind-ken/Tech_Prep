import { useState, useEffect, useCallback } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { authApi, technologiesApi, categoriesApi, topicsApi, questionsApi } from '../lib/api';
import { User, Technology, Category, Topic, Question } from '../types';

// Storage keys
const TOKEN_KEY = 'access_token';
const REFRESH_TOKEN_KEY = 'refresh_token';

// Get token from localStorage
export const getToken = () => localStorage.getItem(TOKEN_KEY);
export const setToken = (token: string) => localStorage.setItem(TOKEN_KEY, token);
export const removeToken = () => localStorage.removeItem(TOKEN_KEY);

// Get refresh token from cookies
export const getRefreshToken = () => {
  const match = document.cookie.match(/refresh_token=([^;]+)/);
  return match ? match[1] : null;
};

export const setRefreshToken = (token: string) => {
  document.cookie = `refresh_token=${token}; Path=/; HttpOnly; SameSite=Strict; Max-Age=604800`;
};

export const removeRefreshToken = () => {
  document.cookie = 'refresh_token=; Path=/; Expiry=Thu, 01 Jan 1970 00:00:01 GMT';
};

// Auth hook
export function useAuth() {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  const fetchMe = useCallback(async () => {
    try {
      const token = getToken();
      if (!token) {
        setLoading(false);
        return;
      }

      const response = await authApi.me();
      // Response is user object directly
      if (response?.id) {
        setUser(response as User);
      } else {
        removeToken();
      }
    } catch (error) {
      console.error('Failed to fetch user:', error);
      removeToken();
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchMe();
  }, [fetchMe]);

  const login = async (email: string, password: string) => {
    const response = await authApi.login({ email, password });
    if (response?.access_token) {
      setToken(response.access_token);
      setUser(response.user as User);
      return { success: true };
    }
    return { success: false, error: 'Invalid credentials' };
  };

  const register = async (data: { username: string; email: string; password: string; full_name?: string }) => {
    const response = await authApi.register(data);
    return response;
  };

  const logout = async () => {
    await authApi.logout();
    removeToken();
    removeRefreshToken();
    setUser(null);
  };

  const refreshAccessToken = async () => {
    const refreshToken = getRefreshToken();
    if (!refreshToken) return null;

    const response = await authApi.refresh(refreshToken);
    if (response?.access_token) {
      setToken(response.access_token);
      return response.access_token;
    }
    return null;
  };

  return {
    user,
    loading,
    login,
    register,
    logout,
    refreshToken: refreshAccessToken,
    isAuthenticated: !!user,
  };
}

// Technologies hook
export function useTechnologies(visibility?: 'global' | 'private') {
  return useQuery({
    queryKey: ['technologies', visibility],
    queryFn: async () => {
      if (visibility === 'global') {
        return technologiesApi.listGlobal();
      }
      return technologiesApi.list({ visibility });
    },
    staleTime: 5 * 60 * 1000, // 5 minutes
  });
}

export function useTechnology(id: string) {
  return useQuery({
    queryKey: ['technology', id],
    queryFn: () => technologiesApi.get(id),
    enabled: !!id,
  });
}

export function useCreateTechnology() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (data: Partial<Technology>) => technologiesApi.create(data as any),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['technologies'] });
    },
  });
}

export function useUpdateTechnology() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({ id, data }: { id: string; data: Partial<Technology> }) =>
      technologiesApi.update(id, data as any),
    onSuccess: (_, variables) => {
      queryClient.invalidateQueries({ queryKey: ['technologies'] });
      queryClient.invalidateQueries({ queryKey: ['technology', variables.id] });
    },
  });
}

// Categories hook
export function useCategories(technologyId: string) {
  return useQuery({
    queryKey: ['categories', technologyId],
    queryFn: () => categoriesApi.list(technologyId),
    enabled: !!technologyId,
    staleTime: 5 * 60 * 1000,
  });
}

// Topics hook
export function useTopics(categoryId: string) {
  return useQuery({
    queryKey: ['topics', categoryId],
    queryFn: () => topicsApi.list(categoryId),
    enabled: !!categoryId,
    staleTime: 5 * 60 * 1000,
  });
}

// Questions hook
export function useQuestions(topicId: string, filters?: { difficulty?: string; status?: string; visibility?: string }) {
  return useQuery({
    queryKey: ['questions', topicId, filters],
    queryFn: () => questionsApi.list(topicId, filters),
    enabled: !!topicId,
    staleTime: 5 * 60 * 1000,
  });
}

export function useQuestion(id: string) {
  return useQuery({
    queryKey: ['question', id],
    queryFn: () => questionsApi.get(id),
    enabled: !!id,
  });
}

export function useCreateQuestion() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (data: Partial<Question>) => questionsApi.create(data as any),
    onSuccess: (_, variables) => {
      if (variables.topic_id) {
        queryClient.invalidateQueries({ queryKey: ['questions', variables.topic_id] });
      }
    },
  });
}

export function useUpdateQuestion() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({ id, data }: { id: string; data: Partial<Question> }) =>
      questionsApi.update(id, data as any),
    onSuccess: (_, variables) => {
      queryClient.invalidateQueries({ queryKey: ['question', variables.id] });
    },
  });
}

// React Query provider setup
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      retry: 1,
      staleTime: 5 * 60 * 1000,
      cacheTime: 10 * 60 * 1000,
    },
    mutations: {
      retry: 1,
    },
  },
});

export { queryClient };
export default QueryClientProvider;