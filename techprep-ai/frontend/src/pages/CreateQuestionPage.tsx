import React, { useState } from 'react';
import { useForm } from 'react-hook-form';
import { z } from 'zod';
import { zodResolver } from '@hookform/resolvers/zod';
import { useTechnologies, useCategories, useTopics, useCreateQuestion } from '../hooks/useApi';
import { Link, useNavigate } from 'react-router-dom';
import { Plus, Loader2, Database, AlertCircle } from 'lucide-react';

const questionSchema = z.object({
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
  estimated_reading_minutes: z.number().int().positive().default(5),
  status: z.enum(['draft', 'published', 'archived']).default('draft'),
  is_frequently_asked: z.boolean().default(false),
  visibility: z.enum(['global', 'private']).default('global'),
});

type QuestionFormData = z.infer<typeof questionSchema>;

export default function CreateQuestionPage() {
  const { data: techData } = useTechnologies();
  // Categories and topics are loaded based on technology/category selection
  // For now, initialize with empty data - user will select technology first
  const createMutation = useCreateQuestion();
  const navigate = useNavigate();
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [success, setSuccess] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [selectedDifficulty, setSelectedDifficulty] = useState<string>('beginner');

  const technologies = techData?.technologies || [];
  const categories = []; // Will be populated after technology selection
  const topics = []; // Will be populated after category selection

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<QuestionFormData>({
    resolver: zodResolver(questionSchema),
  });

  const onSubmit = async (data: QuestionFormData) => {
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
    <div className="min-h-screen bg-gradient-to-b from-slate-50 to-slate-100 flex items-center justify-center p-4">
      <div className="w-full max-w-3xl bg-white rounded-2xl shadow-2xl p-8">
        {/* Header */}
        <div className="text-center mb-8">
          <h1 className="text-3xl font-bold text-slate-900 mb-2">
            Create Question
          </h1>
          <p className="text-slate-600">
            Add a new interview question to the portal
          </p>
        </div>

        {/* Success State */}
        {success && (
          <div className="mb-6 p-4 bg-green-100 border border-green-200 rounded-lg">
            <span className="text-green-600 text-sm">
              Question created successfully!
            </span>
          </div>
        )}

        {/* Form */}
        {(success || isSubmitting) ? (
          <p>Creating question...</p>
        ) : (
          <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
            {/* Topic Selection */}
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-2">
                Topic
              </label>
              <div className="relative">
                <div className="absolute left-3 top-3 h-5 w-5 text-slate-400">
                  <Database className="h-4 w-4 text-slate-400" />
                </div>
                <select
                  {...register('topic_id')}
                  className={`w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent ${
                    errors.topic_id ? 'border-red-300' : 'border-slate-300'
                  }`}
                  required
                  autoComplete="off"
                >
                  <option value="">Select a topic</option>
                  {topics.map((topic: any) => (
                    <option
                      key={topic.id}
                      value={topic.id}
                      selected={false}
                    >
                      {topic.name}
                    </option>
                  ))}
                </select>
                {errors.topic_id && (
                  <p className="mt-1 text-sm text-red-600">{errors.topic_id.message}</p>
                )}
              </div>
            </div>

            {/* Question Text */}
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-2">
                Question
              </label>
              <p className="text-xs text-slate-500 mb-1">
                The interview question text
              </p>
              <div className="relative">
                <div className="absolute left-3 top-3 h-5 w-5 text-slate-400">
                  <Database className="h-4 w-4 text-slate-400" />
                </div>
                <textarea
                  {...register('question')}
                  rows={4}
                  className={`w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent ${
                    errors.question ? 'border-red-300' : 'border-slate-300'
                  }`}
                  placeholder="Enter the interview question here..."
                  required
                  autoComplete="off"
                />
                {errors.question && (
                  <p className="mt-1 text-sm text-red-600">{errors.question.message}</p>
                )}
              </div>
            </div>

            {/* Short Answer */}
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-2">
                Short Answer (optional)
              </label>
              <p className="text-xs text-slate-500 mb-1">
                Brief one-paragraph answer
              </p>
              <div className="relative">
                <div className="absolute left-3 top-3 h-5 w-5 text-slate-400">
                  <Database className="h-4 w-4 text-slate-400" />
                </div>
                <textarea
                  {...register('short_answer', {})}
                  rows={2}
                  className={`w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent ${
                    errors.short_answer ? 'border-red-300' : 'border-slate-300'
                  }`}
                  placeholder="Brief answer summary..."
                  autoComplete="off"
                />
                {errors.short_answer && (
                  <p className="mt-1 text-sm text-red-600">{errors.short_answer.message}</p>
                )}
              </div>
            </div>

            {/* Detailed Answer */}
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-2">
                Detailed Answer (optional)
              </label>
              <p className="text-xs text-slate-500 mb-1">
                Comprehensive answer with explanation
              </p>
              <div className="relative">
                <div className="absolute left-3 top-3 h-5 w-5 text-slate-400">
                  <Database className="h-4 w-4 text-slate-400" />
                </div>
                <textarea
                  {...register('detailed_answer', {})}
                  rows={5}
                  className={`w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent ${
                    errors.detailed_answer ? 'border-red-300' : 'border-slate-300'
                  }`}
                  placeholder="Enter detailed answer with key points..."
                  autoComplete="off"
                />
                {errors.detailed_answer && (
                  <p className="mt-1 text-sm text-red-600">{errors.detailed_answer.message}</p>
                )}
              </div>
            </div>

            {/* Practical Example */}
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-2">
                Practical Example (optional)
              </label>
              <p className="text-xs text-slate-500 mb-1">
                Code example or scenario illustration
              </p>
              <div className="relative">
                <div className="absolute left-3 top-3 h-5 w-5 text-slate-400">
                  <Database className="h-4 w-4 text-slate-400" />
                </div>
                <textarea
                  {...register('practical_example', {})}
                  rows={3}
                  className={`w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent ${
                    errors.practical_example ? 'border-red-300' : 'border-slate-300'
                  }`}
                  placeholder="Code example or practical scenario..."
                  autoComplete="off"
                />
                {errors.practical_example && (
                  <p className="mt-1 text-sm text-red-600">{errors.practical_example.message}</p>
                )}
              </div>
            </div>

            {/* Real World Use Case */}
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-2">
                Real World Use Case (optional)
              </label>
              <p className="text-xs text-slate-500 mb-1">
                How this is used in production
              </p>
              <div className="relative">
                <div className="absolute left-3 top-3 h-5 w-5 text-slate-400">
                  <Database className="h-4 w-4 text-slate-400" />
                </div>
                <textarea
                  {...register('real_world_use_case', {})}
                  rows={3}
                  className={`w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent ${
                    errors.real_world_use_case ? 'border-red-300' : 'border-slate-300'
                  }`}
                  placeholder="Production use case..."
                  autoComplete="off"
                />
                {errors.real_world_use_case && (
                  <p className="mt-1 text-sm text-red-600">{errors.real_world_use_case.message}</p>
                )}
              </div>
            </div>

            {/* Common Mistakes */}
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-2">
                Common Mistakes (optional)
              </label>
              <p className="text-xs text-slate-500 mb-1">
                Typical errors candidates make
              </p>
              <div className="relative">
                <div className="absolute left-3 top-3 h-5 w-5 text-slate-400">
                  <Database className="h-4 w-4 text-slate-400" />
                </div>
                <textarea
                  {...register('common_mistakes', {})}
                  rows={3}
                  className={`w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent ${
                    errors.common_mistakes ? 'border-red-300' : 'border-slate-300'
                  }`}
                  placeholder="Common pitfalls..."
                  autoComplete="off"
                />
                {errors.common_mistakes && (
                  <p className="mt-1 text-sm text-red-600">{errors.common_mistakes.message}</p>
                )}
              </div>
            </div>

            {/* Difficulty */}
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-2">
                Difficulty
              </label>
              <div className="flex gap-2">
                <select
                  {...register('difficulty')}
                  onChange={(e) => setSelectedDifficulty(e.target.value)}
                  className="px-4 py-2 rounded-lg border border-slate-300 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                >
                  <option value="">Select difficulty</option>
                  <option value="beginner">Beginner</option>
                  <option value="intermediate">Intermediate</option>
                  <option value="advanced">Advanced</option>
                  <option value="expert">Expert</option>
                </select>
                {errors.difficulty && (
                  <p className="mt-1 text-sm text-red-600">{errors.difficulty.message}</p>
                )}
              </div>
            </div>

            {/* Question Type */}
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-2">
                Question Type
              </label>
              <div className="flex gap-2">
                <select
                  {...register('question_type')}
                  className="px-4 py-2 rounded-lg border border-slate-300 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                >
                  <option value="">Select question type</option>
                  <option value="theoretical">Theoretical</option>
                  <option value="coding">Coding</option>
                  <option value="scenario-based">Scenario-Based</option>
                  <option value="system-design">System Design</option>
                  <option value="debugging">Debugging</option>
                  <option value="multiple-choice">Multiple Choice</option>
                  <option value="project-experience">Project Experience</option>
                </select>
                {errors.question_type && (
                  <p className="mt-1 text-sm text-red-600">{errors.question_type.message}</p>
                )}
              </div>
            </div>

            {/* Experience Level */}
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-2">
                Experience Level (optional)
              </label>
              <p className="text-xs text-slate-500 mb-1">
                Target experience level
              </p>
              <div className="relative">
                <div className="absolute left-3 top-3 h-5 w-5 text-slate-400">
                  <Database className="h-4 w-4 text-slate-400" />
                </div>
                <input
                  type="text"
                  {...register('experience_level', {})}
                  className={`w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent ${
                    errors.experience_level ? 'border-red-300' : 'border-slate-300'
                  }`}
                  placeholder="e.g. Mid-level, Senior"
                  autoComplete="off"
                />
                {errors.experience_level && (
                  <p className="mt-1 text-sm text-red-600">{errors.experience_level.message}</p>
                )}
              </div>
            </div>

            {/* Estimated Reading Minutes */}
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-2">
                Estimated Reading Minutes
              </label>
              <div className="flex items-center gap-2">
                <select
                  {...register('estimated_reading_minutes')}
                  className="px-4 py-2 rounded-lg border border-slate-300 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                >
                  <option value={5}>5 minutes</option>
                  <option value={10}>10 minutes</option>
                  <option value={15}>15 minutes</option>
                  <option value={30}>30 minutes</option>
                </select>
                {errors.estimated_reading_minutes && (
                  <p className="mt-1 text-sm text-red-600">{errors.estimated_reading_minutes.message}</p>
                )}
              </div>
            </div>

            {/* Status */}
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-2">
                Status
              </label>
              <div className="flex gap-2">
                <label className="flex items-center gap-2 px-3 py-1 rounded-full border border-slate-300 focus:ring-2 focus:ring-blue-500 focus:ring-offset-2">
                  <input
                    type="radio"
                    {...register('status', { value: 'draft' } as any)}
                    value="default"
                    checked
                    className="rounded border-slate-500"
                  />
                  <span className="text-slate-700 text-sm">Draft</span>
                </label>
                <label className="flex items-center gap-2 px-3 py-1 rounded-full border border-slate-300 focus:ring-2 focus:ring-blue-500 focus:ring-offset-2">
                  <input
                    type="radio"
                    {...register('status', { value: 'published' } as any)}
                    value="published"
                    className="rounded border-slate-500"
                  />
                  <span className="text-slate-700 text-sm">Published</span>
                </label>
                <label className="flex items-center gap-2 px-3 py-1 rounded-full border border-slate-300 focus:ring-2 focus:ring-blue-500 focus:ring-offset-2">
                  <input
                    type="radio"
                    {...register('status', { value: 'archived' } as any)}
                    value="archived"
                    className="rounded border-slate-500"
                  />
                  <span className="text-slate-700 text-sm">Archived</span>
                </label>
              </div>
            </div>

            {/* Is Frequently Asked */}
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-2">
                Frequently Asked
              </label>
              <div className="flex items-center gap-2">
                <label className="flex items-center gap-2 px-3 py-1 rounded-full border border-slate-300 focus:ring-2 focus:ring-blue-500 focus:ring-offset-2">
                  <input
                    type="checkbox"
                    {...register('is_frequently_asked', { value: true } as any)}
                    checked
                    className="rounded border-slate-500"
                  />
                  <span className="text-slate-700 text-sm">Yes</span>
                </label>
                <label className="flex items-center gap-2 px-3 py-1 rounded-full border border-slate-300 focus:ring-2 focus:ring-blue-500 focus:ring-offset-2">
                  <input
                    type="checkbox"
                    {...register('is_frequently_asked', { value: false } as any)}
                    unchecked
                    className="rounded border-slate-500"
                  />
                  <span className="text-slate-700 text-sm">No</span>
                </label>
              </div>
            </div>

            {/* Visibility */}
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-2">
                Visibility
              </label>
              <div className="flex gap-2">
                <label className="flex items-center gap-2 px-3 py-1 rounded-full border border-slate-300 focus:ring-2 focus:ring-blue-500 focus:ring-offset-2">
                  <input
                    type="radio"
                    {...register('visibility', { value: 'global' } as any)}
                    value="global"
                    checked
                    className="rounded border-slate-500"
                  />
                  <span className="text-slate-700 text-sm">Global</span>
                </label>
                <label className="flex items-center gap-2 px-3 py-1 rounded-full border border-slate-300 focus:ring-2 focus:ring-blue-500 focus:ring-offset-2">
                  <input
                    type="radio"
                    {...register('visibility', { value: 'private' } as any)}
                    value="private"
                    className="rounded border-slate-500"
                  />
                  <span className="text-slate-700 text-sm">Private</span>
                </label>
              </div>
            </div>

            {/* Submit Button */}
            <div>
              <button
                type="submit"
                disabled={isSubmitting}
                className={`w-full py-2 px-4 rounded-lg bg-blue-600 text-white font-medium hover:bg-blue-700 focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 transition-colors disabled:opacity-50 disabled:cursor-not-allowed`}
              >
                {isSubmitting ? (
                  <span className="flex items-center justify-center gap-2">
                    <Loader2 className="h-4 w-4 animate-spin" />
                    Creating...
                  </span>
                ) : (
                  'Create Question'
                )}
              </button>
            </div>
          </form>
        )}
      </div>
    </div>
  );
}