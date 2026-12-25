import React, { useMemo, useState } from 'react';
import { useForm } from 'react-hook-form';
import { z } from 'zod';
import { zodResolver } from '@hookform/resolvers/zod';
import { useAuth, useCreateQuestion, useQuestionOptions } from '../hooks/useApi';
import { getErrorMessage } from '../lib/api';
import { Link, useNavigate } from 'react-router-dom';
import { ArrowLeft, AlertCircle, CheckCircle2, Loader2 } from 'lucide-react';

const questionSchema = z.object({
  topic_id: z.string().min(1, 'Topic is required'),
  question: z.string().min(5, 'Question must be at least 5 characters').max(2000),
  short_answer: z.string().optional(),
  detailed_answer: z.string().optional(),
  practical_example: z.string().optional(),
  real_world_use_case: z.string().optional(),
  common_mistakes: z.string().optional(),
  difficulty: z.enum(['beginner', 'intermediate', 'advanced', 'expert']),
  question_type: z.enum([
    'theoretical',
    'coding',
    'scenario-based',
    'system-design',
    'debugging',
    'multiple-choice',
    'project-experience',
  ]),
  experience_level: z.string().optional(),
  estimated_reading_minutes: z.coerce.number().int().positive(),
  status: z.enum(['draft', 'published', 'archived']),
  is_frequently_asked: z.boolean().default(false),
  visibility: z.enum(['global', 'private']),
});

type QuestionFormData = z.infer<typeof questionSchema>;

export default function CreateQuestionPage() {
  const { user } = useAuth();

  if (user?.role !== 'admin') {
    return (
      <div className="max-w-3xl mx-auto bg-red-50 border border-red-200 rounded-lg p-6 text-red-700">
        <p className="font-medium">Admin access required.</p>
        <p className="text-sm mt-2">Only administrators can create questions.</p>
        <Link to="/questions" className="text-sm underline mt-4 inline-block">
          Back to questions
        </Link>
      </div>
    );
  }

  const { data: options, isLoading: optionsLoading, error: optionsError } = useQuestionOptions();
  const createMutation = useCreateQuestion();
  const navigate = useNavigate();

  const [selectedTechnology, setSelectedTechnology] = useState<string>('');
  const [selectedCategory, setSelectedCategory] = useState<string>('');
  const [submitError, setSubmitError] = useState<string | null>(null);
  const [success, setSuccess] = useState(false);

  const technologies = options?.technologies || [];
  const filteredCategories = useMemo(() => {
    if (!selectedTechnology) return [];
    return (options?.categories || []).filter((c) => c.technology_id === selectedTechnology);
  }, [options, selectedTechnology]);

  const filteredTopics = useMemo(() => {
    if (!selectedCategory) return [];
    return (options?.topics || []).filter((t) => t.category_id === selectedCategory);
  }, [options, selectedCategory]);

  const {
    register,
    handleSubmit,
    setValue,
    formState: { errors, isSubmitting },
  } = useForm<QuestionFormData>({
    resolver: zodResolver(questionSchema),
    defaultValues: {
      topic_id: '',
      question: '',
      short_answer: '',
      detailed_answer: '',
      practical_example: '',
      real_world_use_case: '',
      common_mistakes: '',
      difficulty: 'beginner',
      question_type: 'theoretical',
      experience_level: '',
      estimated_reading_minutes: 5,
      status: 'draft',
      is_frequently_asked: false,
      visibility: 'global',
    },
  });

  const handleTechnologyChange = (value: string) => {
    setSelectedTechnology(value);
    setSelectedCategory('');
    setValue('topic_id', '', { shouldValidate: false });
  };

  const handleCategoryChange = (value: string) => {
    setSelectedCategory(value);
    setValue('topic_id', '', { shouldValidate: false });
  };

  const onSubmit = async (data: QuestionFormData) => {
    setSubmitError(null);
    setSuccess(false);
    try {
      await createMutation.mutateAsync({
        topic_id: data.topic_id,
        question: data.question,
        short_answer: data.short_answer || undefined,
        detailed_answer: data.detailed_answer || undefined,
        practical_example: data.practical_example || undefined,
        real_world_use_case: data.real_world_use_case || undefined,
        common_mistakes: data.common_mistakes || undefined,
        difficulty: data.difficulty,
        question_type: data.question_type,
        experience_level: data.experience_level || undefined,
        estimated_reading_minutes: data.estimated_reading_minutes,
        status: data.status,
        is_frequently_asked: data.is_frequently_asked,
        visibility: data.visibility,
      });
      setSuccess(true);
      setTimeout(() => navigate('/questions', { replace: true }), 400);
    } catch (err: any) {
      setSubmitError(getErrorMessage(err, 'Failed to create question'));
    }
  };

  if (optionsLoading) {
    return (
      <div className="flex justify-center items-center min-h-[300px]">
        <Loader2 className="h-8 w-8 animate-spin text-blue-600" />
      </div>
    );
  }

  return (
    <div className="max-w-3xl mx-auto">
      <div className="mb-6 flex items-center gap-3">
        <Link
          to="/questions"
          className="p-2 rounded-lg hover:bg-slate-200 text-slate-600 transition-colors"
          aria-label="Back to questions"
        >
          <ArrowLeft className="h-5 w-5" />
        </Link>
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Create Question</h1>
          <p className="text-sm text-slate-600">
            All dropdown options are loaded live from the PostgreSQL database.
          </p>
        </div>
      </div>

      <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-6 md:p-8">
        {optionsError && (
          <div className="mb-6 p-3 bg-red-50 border border-red-200 rounded-lg flex items-center gap-2 text-red-700 text-sm">
            <AlertCircle className="h-4 w-4 shrink-0" />
            <span>{getErrorMessage(optionsError, 'Failed to load dropdown options from server')}</span>
          </div>
        )}

        {submitError && (
          <div className="mb-6 p-3 bg-red-50 border border-red-200 rounded-lg flex items-center gap-2 text-red-700 text-sm">
            <AlertCircle className="h-4 w-4 shrink-0" />
            <span>{submitError}</span>
          </div>
        )}

        {success && (
          <div className="mb-6 p-3 bg-green-50 border border-green-200 rounded-lg flex items-center gap-2 text-green-700 text-sm">
            <CheckCircle2 className="h-4 w-4 shrink-0" />
            <span>Question created successfully! Redirecting...</span>
          </div>
        )}

        <form onSubmit={handleSubmit(onSubmit)} className="space-y-5">
          {/* Cascading Technology / Category / Topic */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1.5">
                Technology *
              </label>
              <select
                value={selectedTechnology}
                onChange={(e) => handleTechnologyChange(e.target.value)}
                className="w-full px-3 py-2 border border-slate-300 rounded-lg bg-white focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              >
                <option value="">Select technology</option>
                {technologies.map((tech) => (
                  <option key={tech.id} value={tech.id}>
                    {tech.name}
                  </option>
                ))}
              </select>
              {technologies.length === 0 && (
                <p className="mt-1 text-xs text-amber-600">
                  No technologies found.{' '}
                  <Link to="/technologies/create" className="underline">
                    Create one first
                  </Link>
                  .
                </p>
              )}
            </div>

            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1.5">
                Category *
              </label>
              <select
                value={selectedCategory}
                onChange={(e) => handleCategoryChange(e.target.value)}
                disabled={!selectedTechnology}
                className="w-full px-3 py-2 border border-slate-300 rounded-lg bg-white focus:ring-2 focus:ring-blue-500 focus:border-transparent disabled:bg-slate-100 disabled:text-slate-400"
              >
                <option value="">
                  {selectedTechnology ? 'Select category' : 'Select technology first'}
                </option>
                {filteredCategories.map((cat) => (
                  <option key={cat.id} value={cat.id}>
                    {cat.name}
                  </option>
                ))}
              </select>
              {selectedTechnology && filteredCategories.length === 0 && (
                <p className="mt-1 text-xs text-amber-600">No categories for this technology yet.</p>
              )}
            </div>

            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1.5">
                Topic *
              </label>
              <select
                {...register('topic_id')}
                disabled={!selectedCategory}
                className={`w-full px-3 py-2 border rounded-lg bg-white focus:ring-2 focus:ring-blue-500 focus:border-transparent disabled:bg-slate-100 disabled:text-slate-400 ${
                  errors.topic_id ? 'border-red-400' : 'border-slate-300'
                }`}
              >
                <option value="">
                  {selectedCategory ? 'Select topic' : 'Select category first'}
                </option>
                {filteredTopics.map((topic) => (
                  <option key={topic.id} value={topic.id}>
                    {topic.name}
                  </option>
                ))}
              </select>
              {errors.topic_id && (
                <p className="mt-1 text-xs text-red-600">{errors.topic_id.message}</p>
              )}
            </div>
          </div>

          {/* Question Text */}
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1.5">
              Question *
            </label>
            <textarea
              {...register('question')}
              rows={3}
              className={`w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent ${
                errors.question ? 'border-red-400' : 'border-slate-300'
              }`}
              placeholder="Enter the interview question..."
            />
            {errors.question && (
              <p className="mt-1 text-xs text-red-600">{errors.question.message}</p>
            )}
          </div>

          {/* Short Answer */}
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1.5">
              Short Answer
            </label>
            <textarea
              {...register('short_answer')}
              rows={2}
              className="w-full px-3 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              placeholder="Brief summary answer..."
            />
          </div>

          {/* Detailed Answer */}
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1.5">
              Detailed Answer
            </label>
            <textarea
              {...register('detailed_answer')}
              rows={4}
              className="w-full px-3 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              placeholder="Comprehensive explanation with key points..."
            />
          </div>

          {/* Practical Example */}
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1.5">
              Practical Example / Code Snippet
            </label>
            <textarea
              {...register('practical_example')}
              rows={3}
              className="w-full px-3 py-2 border border-slate-300 rounded-lg font-mono text-sm focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              placeholder="Code snippet or walkthrough..."
            />
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1.5">
                Real World Use Case
              </label>
              <textarea
                {...register('real_world_use_case')}
                rows={3}
                className="w-full px-3 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                placeholder="Production use case..."
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1.5">
                Common Mistakes
              </label>
              <textarea
                {...register('common_mistakes')}
                rows={3}
                className="w-full px-3 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                placeholder="Typical pitfalls..."
              />
            </div>
          </div>

          {/* Metadata dropdowns from DB */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1.5">
                Difficulty
              </label>
              <select
                {...register('difficulty')}
                className="w-full px-3 py-2 border border-slate-300 rounded-lg bg-white focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              >
                {(options?.difficulties || []).map((opt) => (
                  <option key={opt.value} value={opt.value}>
                    {opt.label}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1.5">
                Question Type
              </label>
              <select
                {...register('question_type')}
                className="w-full px-3 py-2 border border-slate-300 rounded-lg bg-white focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              >
                {(options?.question_types || []).map((opt) => (
                  <option key={opt.value} value={opt.value}>
                    {opt.label}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1.5">
                Experience Level
              </label>
              <select
                {...register('experience_level')}
                className="w-full px-3 py-2 border border-slate-300 rounded-lg bg-white focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              >
                <option value="">Any level</option>
                {(options?.experience_levels || []).map((lvl) => (
                  <option key={lvl} value={lvl}>
                    {lvl}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1.5">
                Reading Time
              </label>
              <select
                {...register('estimated_reading_minutes')}
                className="w-full px-3 py-2 border border-slate-300 rounded-lg bg-white focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              >
                {(options?.reading_minutes || [5, 10, 15, 30]).map((mins) => (
                  <option key={mins} value={mins}>
                    {mins} minutes
                  </option>
                ))}
              </select>
            </div>
          </div>

          {/* Status / Visibility / FAQ */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 pt-2">
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-2">Status</label>
              <div className="flex flex-wrap gap-2">
                {(options?.statuses || []).map((opt) => (
                  <label
                    key={opt.value}
                    className="inline-flex items-center gap-2 px-3 py-1.5 rounded-lg border border-slate-300 cursor-pointer hover:bg-slate-50 text-sm"
                  >
                    <input type="radio" {...register('status')} value={opt.value} />
                    <span>{opt.label}</span>
                  </label>
                ))}
              </div>
            </div>

            <div>
              <label className="block text-sm font-medium text-slate-700 mb-2">Visibility</label>
              <div className="flex flex-wrap gap-2">
                {(options?.visibilities || []).map((opt) => (
                  <label
                    key={opt.value}
                    className="inline-flex items-center gap-2 px-3 py-1.5 rounded-lg border border-slate-300 cursor-pointer hover:bg-slate-50 text-sm"
                  >
                    <input type="radio" {...register('visibility')} value={opt.value} />
                    <span>{opt.label}</span>
                  </label>
                ))}
              </div>
            </div>

            <div>
              <label className="block text-sm font-medium text-slate-700 mb-2">Options</label>
              <label className="inline-flex items-center gap-2 px-3 py-1.5 rounded-lg border border-slate-300 cursor-pointer hover:bg-slate-50 text-sm">
                <input type="checkbox" {...register('is_frequently_asked')} className="rounded" />
                <span>Frequently Asked</span>
              </label>
            </div>
          </div>

          {/* Actions */}
          <div className="flex items-center justify-end gap-3 pt-4 border-t border-slate-200">
            <Link
              to="/questions"
              className="px-4 py-2 rounded-lg border border-slate-300 text-slate-700 font-medium hover:bg-slate-50 transition-colors"
            >
              Cancel
            </Link>
            <button
              type="submit"
              disabled={isSubmitting || createMutation.isPending}
              className="inline-flex items-center gap-2 px-5 py-2 rounded-lg bg-blue-600 text-white font-medium hover:bg-blue-700 focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 transition-colors disabled:opacity-50"
            >
              {(isSubmitting || createMutation.isPending) && (
                <Loader2 className="h-4 w-4 animate-spin" />
              )}
              Create Question
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
