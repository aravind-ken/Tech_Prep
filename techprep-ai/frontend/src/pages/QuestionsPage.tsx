import React, { useState, useEffect } from 'react';
import { useForm } from 'react-hook-form';
import { z } from 'zod';
import { zodResolver } from '@hookform/resolvers/zod';
import { useTechnologies, useCategories, useTopics, useCreateQuestion } from '../hooks/useApi';
import { Link, useNavigate } from 'react-router-dom';
import { Loader2, Database, Plus, BookOpen, Search, Filter, ChevronDown } from 'lucide-react';

export default function QuestionsPage() {
  const { data: techData, isLoading: techLoading } = useTechnologies();
  const { data: catData, isLoading: catLoading } = useCategories('');
  const { data: topicData, isLoading: topicLoading } = useTopics('');
  const createMutation = useCreateQuestion();
  const navigate = useNavigate();
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedDifficulty, setSelectedDifficulty] = useState<string | undefined>(undefined);
  const [selectedStatus, setSelectedStatus] = useState<string | undefined>(undefined);
  const [selectedTopic, setSelectedTopic] = useState<string | undefined>(undefined);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [success, setSuccess] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<{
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
  }>({
    resolver: zodResolver(
      z.object({
        topic_id: z.string().min(1, 'Topic is required'),
        question: z.string().min(5, 'Question is required').max(2000),
        short_answer: z.string().optional(),
        detailed_answer: z.string().optional(),
        practical_example: z.string().optional(),
        real_world_use_case: z.string().optional(),
        common_mistakes: z.string().optional(),
        difficulty: z.enum(['beginner', 'intermediate', 'advanced', 'expert']).optional(),
        question_type: z.enum(['theoretical', 'coding', 'scenario-based', 'system-design', 'debugging', 'multiple-choice', 'project-experience']).optional(),
        experience_level: z.string().optional(),
        estimated_reading_minutes: z.number().int().positive().optional(),
        status: z.enum(['draft', 'published', 'archived']).optional(),
        is_frequently_asked: z.boolean().optional(),
        visibility: z.enum(['global', 'private']).optional(),
      })
    ),
  });

  const technologies = techData?.technologies || [];
  const categories = catData?.categories || [];
  const topics = topicData?.topics || [];

  // Wait for data to load
  if (techLoading || catLoading || topicLoading) {
    return (
      <div className="flex justify-center items-center min-h-[400px]">
        <Loader2 className="h-8 w-8 animate-spin" />
      </div>
    );
  }

  const onSubmit = async (data: {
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
  }) => {
    setIsSubmitting(true);
    setSuccess(false);

    try {
      const result = await createMutation.mutateAsync({
        topic_id: data.topic_id,
        question: data.question,
        short_answer: data.short_answer,
        detailed_answer: data.detailed_answer,
        practical_example: data.practical_example,
        real_world_use_case: data.real_world_use_case,
        common_mistakes: data.common_mistakes,
        difficulty: data.difficulty || 'beginner',
        question_type: data.question_type || 'theoretical',
        experience_level: data.experience_level,
        estimated_reading_minutes: data.estimated_reading_minutes || 5,
        status: data.status || 'draft',
        is_frequently_asked: data.is_frequently_asked || false,
        visibility: data.visibility || 'global',
      });

      setSuccess(true);
      setIsSubmitting(false);
      navigate('/questions', { replace: true });
    } catch (err: any) {
      setIsSubmitting(false);
      setError(err.message || 'Failed to create question');
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-b from-slate-50 to-slate-100 p-4">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="mb-6">
          <h1 className="text-3xl font-bold text-slate-900">
            Interview Questions
          </h1>
          <p className="text-slate-600 mt-1">
            Browse and manage interview questions for technical preparation
          </p>
        </div>

        {/* Create Question Button */}
        <div className="mb-4">
          <Link
            to="/questions/create"
            className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-blue-600 text-white font-medium hover:bg-blue-700 transition-colors"
          >
            <Plus className="h-4 w-4" />
            Create Question
          </Link>
        </div>

        {/* Filter and Search Panel */}
        <div className="bg-white rounded-lg border border-slate-200 p-4 mb-6 shadow-sm">
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
            {/* Search */}
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">
                Search questions
              </label>
              <div className="relative">
                <Search className="absolute left-3 top-3 h-4 w-4 text-slate-400" />
                <input
                  type="text"
                  placeholder="Search questions..."
                  className={`w-full px-4 py-2 border rounded-lg pl-10 focus:ring-2 focus:ring-blue-500 focus-border-transparent`}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  defaultValue={searchQuery}
                />
              </div>
            </div>

            {/* Difficulty Filter */}
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">
                Difficulty
              </label>
              <div className="flex gap-2">
                <select
                  onChange={(e) => setSelectedDifficulty(e.target.value || undefined)}
                  className="px-4 py-2 rounded-lg border border-slate-300 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                >
                  <option value="">All</option>
                  <option value="beginner" selected={selectedDifficulty === 'beginner'}>
                    Beginner
                  </option>
                  <option value="intermediate" selected={selectedDifficulty === 'intermediate'}>
                    Intermediate
                  </option>
                  <option value="advanced" selected={selectedDifficulty === 'advanced'}>
                    Advanced
                  </option>
                  <option value="expert" selected={selectedDifficulty === 'expert'}>
                    Expert
                  </option>
                </select>
              </div>
            </div>

            {/* Status Filter */}
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">
                Status
              </label>
              <div className="flex gap-2">
                <select
                  onChange={(e) => setSelectedStatus(e.target.value || undefined)}
                  className="px-4 py-2 rounded-lg border border-slate-300 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                >
                  <option value="">All</option>
                  <option value="draft" selected={selectedStatus === 'draft'}>
                    Draft
                  </option>
                  <option value="published" selected={selectedStatus === 'published'}>
                    Published
                  </option>
                  <option value="archived" selected={selectedStatus === 'archived'}>
                    Archived
                  </option>
                </select>
              </div>
            </div>

            {/* Topic Filter */}
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">
                Topic
              </label>
              <div className="flex gap-2">
                <select
                  onChange={(e) => setSelectedTopic(e.target.value || undefined)}
                  className="px-4 py-2 rounded-lg border border-slate-300 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                >
                  <option value="">All Topics</option>
                  {topics.map((topic: any) => (
                    <option
                      key={topic.id}
                      value={topic.id}
                      selected={selectedTopic === topic.id.toString()}
                    >
                      {topic.name}
                    </option>
                  ))}
                </select>
              </div>
            </div>
          </div>
        </div>

        {/* Questions List */}
        <div className="bg-white rounded-lg border border-slate-200 p-6 shadow-sm">
          {topics.length === 0 && !searchQuery && !selectedDifficulty && !selectedStatus && !selectedTopic ? (
            <div className="text-center py-12">
              <Database className="h-12 w-12 text-slate-300 mx-auto mb-4" />
              <h3 className="text-lg font-medium text-slate-900 mb-2">
                No questions found
              </h3>
              <p className="text-slate-500">
                Create your first question using the filter above or click "Create Question"
              </p>
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full min-w-max">
                <thead>
                  <tr className="border-b border-slate-200">
                    <th className="text-left p-3 text-xs font-medium text-slate-500 uppercase tracking-wider">
                      Question
                    </th>
                    <th className="text-left p-3 text-xs font-medium text-slate-500 uppercase tracking-wider">
                      Topic
                    </th>
                    <th className="text-left p-3 text-xs font-medium text-slate-500 uppercase tracking-wider">
                      Difficulty
                    </th>
                    <th className="text-left p-3 text-xs font-medium text-slate-500 uppercase tracking-wider">
                      Status
                    </th>
                    <th className="text-left p-3 text-xs font-medium text-slate-500 uppercase tracking-wider">
                      Type
                    </th>
                    <th className="text-right p-3 text-xs font-medium text-slate-500 uppercase tracking-wider">
                      Actions
                    </th>
                  </tr>
                </thead>
                <tbody>
                  {/* Questions will be rendered here */}
                  <tr>
                    <td className="p-3" colSpan={6}>
                      <p className="text-slate-400">
                        No questions match your filters. Try adjusting the search criteria.
                      </p>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          )}

          {/* Error state */}
          {error && (
            <div className="mt-4 p-3 bg-red-50 border border-red-200 rounded-lg">
              <p className="text-red-700">
                {(error as any).message || 'Failed to load questions'}
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}