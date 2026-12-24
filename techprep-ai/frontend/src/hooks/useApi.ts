import { useState, useEffect, useCallback } from 'react';
import {
  useQuery,
  useMutation,
  useQueryClient,
  QueryClient,
  QueryClientProvider,
} from '@tanstack/react-query';
import {
  authApi,
  bookmarksApi,
  categoriesApi,
  getErrorMessage,
  questionsApi,
  technologiesApi,
  topicsApi,
} from '../lib/api';
import type { User } from '../types';

const TOKEN_KEY = 'access_token';

export const getToken = () => localStorage.getItem(TOKEN_KEY);
export const setToken = (token: string) => localStorage.setItem(TOKEN_KEY, token);
export const removeToken = () => localStorage.removeItem(TOKEN_KEY);

export function useAuth() {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  const fetchMe = useCallback(async () => {
    try {
      const token = getToken();
      if (!token) {
        setUser(null);
        setLoading(false);
        return;
      }
      const response = await authApi.me();
      if (response?.id) {
        setUser(response);
      } else {
        removeToken();
        setUser(null);
      }
    } catch {
      removeToken();
      setUser(null);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchMe();
  }, [fetchMe]);

  const login = async (email: string, password: string) => {
    try {
      const response = await authApi.login({ email, password });
      if (response?.access_token) {
        setToken(response.access_token);
        setUser(response.user);
        return { success: true };
      }
      return { success: false, error: 'Invalid credentials' };
    } catch (err: any) {
      return { success: false, error: getErrorMessage(err, 'Invalid email or password') };
    }
  };

  const register = async (data: {
    username: string;
    email: string;
    password: string;
    full_name?: string;
  }) => {
    return authApi.register(data);
  };

  const logout = async () => {
    try {
      await authApi.logout();
    } finally {
      removeToken();
      setUser(null);
      window.location.href = '/login';
    }
  };

  return {
    user,
    loading,
    login,
    register,
    logout,
    isAuthenticated: !!user,
  };
}

// Stats
export function useSummaryStats() {
  return useQuery({
    queryKey: ['summary-stats'],
    queryFn: () => technologiesApi.getStats(),
    staleTime: 60 * 1000,
  });
}

// Dropdown metadata from database
export function useQuestionOptions() {
  return useQuery({
    queryKey: ['question-options'],
    queryFn: () => questionsApi.getMetaOptions(),
    staleTime: 60 * 1000,
  });
}

// Technologies
export function useTechnologies(visibility?: 'global' | 'private') {
  return useQuery({
    queryKey: ['technologies', visibility],
    queryFn: () =>
      visibility === 'global' ? technologiesApi.listGlobal() : technologiesApi.list({ visibility }),
    staleTime: 60 * 1000,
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
    mutationFn: (data: {
      name: string;
      slug: string;
      description?: string;
      icon?: string;
      colour?: string;
      visibility?: 'global' | 'private';
      is_active?: boolean;
    }) => technologiesApi.create(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['technologies'] });
      queryClient.invalidateQueries({ queryKey: ['question-options'] });
      queryClient.invalidateQueries({ queryKey: ['summary-stats'] });
    },
  });
}

export function useUpdateTechnology() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({
      id,
      data,
    }: {
      id: string;
      data: Partial<{
        name: string;
        slug: string;
        description: string;
        icon: string;
        colour: string;
        visibility: 'global' | 'private';
        is_active: boolean;
      }>;
    }) => technologiesApi.update(id, data),
    onSuccess: (_, variables) => {
      queryClient.invalidateQueries({ queryKey: ['technologies'] });
      queryClient.invalidateQueries({ queryKey: ['technology', variables.id] });
      queryClient.invalidateQueries({ queryKey: ['question-options'] });
      queryClient.invalidateQueries({ queryKey: ['summary-stats'] });
    },
  });
}

export function useArchiveTechnology() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => technologiesApi.delete(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['technologies'] });
      queryClient.invalidateQueries({ queryKey: ['question-options'] });
      queryClient.invalidateQueries({ queryKey: ['summary-stats'] });
      queryClient.invalidateQueries({ queryKey: ['questions'] });
    },
  });
}

// Categories
export function useCategories(technologyId: string) {
  return useQuery({
    queryKey: ['categories', technologyId],
    queryFn: () => categoriesApi.list(technologyId),
    enabled: !!technologyId,
    staleTime: 60 * 1000,
  });
}

export function useAllCategories(technologyId?: string) {
  return useQuery({
    queryKey: ['all-categories', technologyId || 'all'],
    queryFn: () => categoriesApi.listAll(technologyId ? { technology_id: technologyId } : undefined),
    staleTime: 60 * 1000,
  });
}

export function useCreateCategory() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (data: {
      technology_id: string;
      name: string;
      description?: string;
      visibility?: 'global' | 'private';
    }) => categoriesApi.create(data),
    onSuccess: (_, variables) => {
      queryClient.invalidateQueries({ queryKey: ['categories', variables.technology_id] });
      queryClient.invalidateQueries({ queryKey: ['all-categories'] });
      queryClient.invalidateQueries({ queryKey: ['question-options'] });
      queryClient.invalidateQueries({ queryKey: ['technologies'] });
      queryClient.invalidateQueries({ queryKey: ['summary-stats'] });
    },
  });
}

// Topics
export function useTopics(categoryId: string) {
  return useQuery({
    queryKey: ['topics', categoryId],
    queryFn: () => topicsApi.list(categoryId),
    enabled: !!categoryId,
    staleTime: 60 * 1000,
  });
}

export function useAllTopics(categoryId?: string, technologyId?: string) {
  return useQuery({
    queryKey: ['all-topics', categoryId || 'all', technologyId || 'all'],
    queryFn: () =>
      topicsApi.listAll({
        ...(categoryId ? { category_id: categoryId } : {}),
        ...(technologyId ? { technology_id: technologyId } : {}),
      }),
    staleTime: 60 * 1000,
  });
}

export function useCreateTopic() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (data: { category_id: string; name: string; description?: string }) =>
      topicsApi.create(data),
    onSuccess: (_, variables) => {
      queryClient.invalidateQueries({ queryKey: ['topics', variables.category_id] });
      queryClient.invalidateQueries({ queryKey: ['all-topics'] });
      queryClient.invalidateQueries({ queryKey: ['categories'] });
      queryClient.invalidateQueries({ queryKey: ['question-options'] });
      queryClient.invalidateQueries({ queryKey: ['summary-stats'] });
    },
  });
}

// Questions
export function useAllQuestions(filters?: {
  technology_id?: string;
  category_id?: string;
  topic_id?: string;
  difficulty?: string;
  question_type?: string;
  status?: string;
  visibility?: string;
  search?: string;
}) {
  const cleanFilters = Object.fromEntries(
    Object.entries(filters || {}).filter(([, v]) => v !== undefined && v !== '')
  );
  return useQuery({
    queryKey: ['questions', cleanFilters],
    queryFn: () => questionsApi.listAll(cleanFilters),
    staleTime: 30 * 1000,
  });
}

export function useQuestions(
  topicId: string,
  filters?: { difficulty?: string; question_type?: string; status?: string; visibility?: string }
) {
  return useQuery({
    queryKey: ['questions-by-topic', topicId, filters],
    queryFn: () => questionsApi.list(topicId, filters),
    enabled: !!topicId,
    staleTime: 30 * 1000,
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
    mutationFn: (data: Parameters<typeof questionsApi.create>[0]) => questionsApi.create(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['questions'] });
      queryClient.invalidateQueries({ queryKey: ['questions-by-topic'] });
      queryClient.invalidateQueries({ queryKey: ['question-options'] });
      queryClient.invalidateQueries({ queryKey: ['technologies'] });
      queryClient.invalidateQueries({ queryKey: ['summary-stats'] });
    },
  });
}

export function useUpdateQuestion() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({ id, data }: { id: string; data: Parameters<typeof questionsApi.update>[1] }) =>
      questionsApi.update(id, data),
    onSuccess: (_, variables) => {
      queryClient.invalidateQueries({ queryKey: ['questions'] });
      queryClient.invalidateQueries({ queryKey: ['questions-by-topic'] });
      queryClient.invalidateQueries({ queryKey: ['question', variables.id] });
      queryClient.invalidateQueries({ queryKey: ['question-options'] });
    },
  });
}

export function useArchiveQuestion() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => questionsApi.delete(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['questions'] });
      queryClient.invalidateQueries({ queryKey: ['questions-by-topic'] });
      queryClient.invalidateQueries({ queryKey: ['technologies'] });
      queryClient.invalidateQueries({ queryKey: ['summary-stats'] });
    },
  });
}

// Bookmarks
export function useMyBookmarks() {
  return useQuery({
    queryKey: ['my-bookmarks'],
    queryFn: () => bookmarksApi.listMine(),
    enabled: !!getToken(),
    staleTime: 30 * 1000,
  });
}

export function useToggleBookmark() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (questionId: string) => bookmarksApi.toggle(questionId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['my-bookmarks'] });
    },
  });
}

export const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      retry: 1,
      staleTime: 60 * 1000,
      refetchOnWindowFocus: false,
    },
    mutations: {
      retry: 0,
    },
  },
});

export default QueryClientProvider;
