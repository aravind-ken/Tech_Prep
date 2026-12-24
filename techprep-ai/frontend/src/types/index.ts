export interface ApiResponse<T> {
  success?: boolean;
  message?: string;
  data?: T;
  error?: string;
  detail?: string;
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page?: number;
  limit?: number;
}

export interface User {
  id: string;
  username: string;
  email: string;
  full_name?: string;
  role: 'admin' | 'learner';
  is_active: boolean;
  created_at?: string;
  updated_at?: string;
}

export interface Technology {
  id: string;
  name: string;
  slug: string;
  description?: string;
  icon?: string;
  colour?: string;
  display_order: number;
  visibility: 'global' | 'private';
  is_active: boolean;
  owner_id?: string;
  archived_at?: string;
  created_at?: string;
  updated_at?: string;
}

export interface Category {
  id: string;
  name: string;
  description?: string;
  display_order: number;
  technology_id: string;
  visibility: 'global' | 'private';
  is_active: boolean;
  created_at?: string;
  updated_at?: string;
}

export type DifficultyLevel = 'beginner' | 'intermediate' | 'advanced' | 'expert';
export type QuestionType = 'theoretical' | 'coding' | 'scenario-based' | 'system-design' | 'debugging' | 'multiple-choice' | 'project-experience';
export type QuestionStatus = 'draft' | 'published' | 'archived';

export interface CodeExample {
  id: string;
  question_id: string;
  language: string;
  title: string;
  source_code: string;
  expected_output?: string;
  explanation?: string;
  display_order: number;
}

export interface Followup {
  id: string;
  question_id: string;
  followup_question: string;
  followup_answer?: string;
  display_order: number;
}

export interface Question {
  id: string;
  topic_id: string;
  question: string;
  short_answer?: string;
  detailed_answer?: string;
  practical_example?: string;
  real_world_use_case?: string;
  common_mistakes?: string;
  difficulty: DifficultyLevel;
  question_type: QuestionType;
  experience_level?: string;
  estimated_reading_minutes: number;
  status: QuestionStatus;
  is_frequently_asked: boolean;
  visibility: string;
  created_by?: string;
  topic_name?: string;
  category_name?: string;
  technology_name?: string;
  code_examples: CodeExample[];
  followups: Followup[];
  created_at?: string;
  updated_at?: string;
}

export interface Topic {
  id: string;
  name: string;
  description?: string;
  display_order: number;
  category_id: string;
  is_active: boolean;
  created_at?: string;
  updated_at?: string;
}

export interface Tag {
  id: string;
  name: string;
  slug: string;
  owner_id?: string;
  is_active: boolean;
}

export interface Bookmark {
  id: string;
  question_id: string;
  user_id: string;
  created_at: string;
}

export interface UserNote {
  id: string;
  question_id: string;
  user_id: string;
  note: string;
  created_at: string;
  updated_at: string;
}