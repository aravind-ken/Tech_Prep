import React, { useState } from 'react';
import { useForm } from 'react-hook-form';
import { z } from 'zod';
import { zodResolver } from '@hookform/resolvers/zod';
import { useTechnologies, useCreateTechnology } from '../hooks/useApi';
import { Link, useNavigate } from 'react-router-dom';
import { Plus, Loader2, Database, AlertCircle } from 'lucide-react';

const technologySchema = z.object({
  name: z.string().min(2, 'Technology name is required').max(120),
  slug: z.string().min(2, 'Slug is required').max(120).regex(/^[a-z0-9-]+$/, 'Slug must contain only lowercase letters, numbers, and hyphens'),
  description: z.string().optional(),
  icon: z.string().optional(),
  colour: z.string().optional(),
  visibility: z.enum(['global', 'private']),
});

type TechnologyFormData = z.infer<typeof technologySchema>;

export default function CreateTechnologyPage() {
  const { data, isLoading, error } = useTechnologies();
  const createMutation = useCreateTechnology();
  const navigate = useNavigate();
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [success, setSuccess] = useState(false);
  const [submitError, setSubmitError] = useState<string | null>(null);

  // Extract technology names from fetched data for reference
  const technologies = data?.technologies || [];

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<TechnologyFormData>({
    resolver: zodResolver(technologySchema),
  });

  const onSubmit = async (data: TechnologyFormData) => {
    setIsSubmitting(true);
    setSuccess(false);
    
    try {
      // Check if technology with same name/slug already exists
      const existing = technologies.find(
        (t: any) => t.name.toLowerCase() === data.name.toLowerCase() || t.slug === data.slug
      );
      
      if (existing) {
        setIsSubmitting(false);
        setError('A technology with this name or slug already exists');
        return;
      }
      
      await createMutation.mutateAsync({
        name: data.name,
        slug: data.slug,
        description: data.description,
        icon: data.icon,
        colour: data.colour,
        visibility: data.visibility,
      });
      
      setSuccess(true);
      setIsSubmitting(false);
      navigate('/technologies', { replace: true });
    } catch (err: any) {
      setIsSubmitting(false);
      setError(err.message || 'Failed to create technology');
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-b from-slate-50 to-slate-100 flex items-center justify-center p-4">
      <div className="w-full max-w-2xl bg-white rounded-2xl shadow-2xl p-8">
        {/* Header */}
        <div className="text-center mb-8">
          <h1 className="text-3xl font-bold text-slate-900 mb-2">
            Create Technology
          </h1>
          <p className="text-slate-600">
            Add a new technical domain for interview preparation
          </p>
        </div>

        {/* Success State */}
        {success && (
          <div className="mb-6 p-4 bg-green-100 border border-green-200 rounded-lg">
            <span className="text-green-600 text-sm">
              Technology created successfully!
            </span>
          </div>
        )}

        {/* Error State */}
        {error && (
          <div className="mb-6 p-3 bg-red-50 border border-red-200 rounded-lg flex items-center gap-3">
            <AlertCircle className="h-5 w-5 text-red-500" />
            <span className="text-red-700 text-sm">{error}</span>
          </div>
        )}

        {/* Form */}
        {(!success || isSubmitting) && (
          <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
            {/* Technology Name */}
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-2">
                Technology Name
              </label>
              <div className="relative">
                <div className="absolute left-3 top-3 h-5 w-5 text-slate-400">
                  <Plus className="h-4 w-4 text-slate-400" />
                </div>
                <input
                  type="text"
                  {...register('name')}
                  className={`w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent ${
                    errors.name ? 'border-red-300' : 'border-slate-300'
                  }`}
                  placeholder="e.g. Python Engineer, AI Engineer"
                  required
                  autoComplete="off"
                />
                {errors.name && (
                  <p className="mt-1 text-sm text-red-600">{errors.name.message}</p>
                )}
              </div>
            </div>

            {/* Slug */}
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-2">
                Slug (URL identifier)
              </label>
              <p className="text-xs text-slate-500 mb-1">
                Used in the URL (e.g., /technologies/python-engineer). Must be lowercase with hyphens.
              </p>
              <div className="relative">
                <div className="absolute left-3 top-3 h-5 w-5 text-slate-400">
                  <Plus className="h-4 w-4 text-slate-400" />
                </div>
                <input
                  type="text"
                  {...register('slug')}
                  className={`w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent ${
                    errors.slug ? 'border-red-300' : 'border-slate-300'
                  }`}
                  placeholder="python-engineer, ai-engineer"
                  required
                  autoComplete="off"
                />
                {errors.slug && (
                  <p className="mt-1 text-sm text-red-600">{errors.slug.message}</p>
                )}
              </div>
            </div>

            {/* Description */}
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-2">
                Description
              </label>
              <p className="text-xs text-slate-500 mb-1">
                Optional description of what this technology covers
              </p>
              <div className="relative">
                <div className="absolute left-3 top-3 h-5 w-5 text-slate-400">
                  <Plus className="h-4 w-4 text-slate-400" />
                </div>
                <textarea
                  {...register('description', {})}
                  rows={3}
                  className={`w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent ${
                    errors.description ? 'border-red-300' : 'border-slate-300'
                  }`}
                  placeholder="e.g. Interview questions for Python engineering roles"
                  autoComplete="off"
                />
                {errors.description && (
                  <p className="mt-1 text-sm text-red-600">{errors.description.message}</p>
                )}
              </div>
            </div>

            {/* Icon */}
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-2">
                Icon (optional)
              </label>
              <p className="text-xs text-slate-500 mb-1">
                Lucide icon name or custom icon path
              </p>
              <div className="relative">
                <div className="absolute left-3 top-3 h-5 w-5 text-slate-400">
                  <Plus className="h-4 w-4 text-slate-400" />
                </div>
                <input
                  type="text"
                  {...register('icon', {})}
                  className={`w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent ${
                    errors.icon ? 'border-red-300' : 'border-slate-300'
                  }`}
                  placeholder="code, database, etc."
                  autoComplete="off"
                />
                {errors.icon && (
                  <p className="mt-1 text-sm text-red-600">{errors.icon.message}</p>
                )}
              </div>
            </div>

            {/* Colour */}
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-2">
                Colour (optional, for UI tabs)
              </label>
              <p className="text-xs text-slate-500 mb-1">
                Tailwind colour class (e.g., blue, purple, green)
              </p>
              <div className="relative">
                <div className="absolute left-3 top-3 h-5 w-5 text-slate-400">
                  <Plus className="h-4 w-4 text-slate-400" />
                </div>
                <input
                  type="text"
                  {...register('colour', {})}
                  className={`w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent ${
                    errors.colour ? 'border-red-300' : 'border-slate-300'
                  }`}
                  placeholder="blue"
                  autoComplete="off"
                />
                {errors.colour && (
                  <p className="mt-1 text-sm text-red-600">{errors.colour.message}</p>
                )}
              </div>
            </div>

            {/* Visibility */}
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-2">
                Visibility
              </label>
              <div className="flex gap-2">
                <label className="flex items-center gap-2 px-3 py-1 rounded-full border border-slate-300 ${
                  (error || undefined) && errors.visibility ? 'border-red-300' : 'border-slate-300'
                } focus:ring-2 focus:ring-blue-500 focus:ring-offset-2">
                  <input
                    type="radio"
                    {...register('visibility', { value: 'global' } as any)}
                    value="global"
                    className="rounded border-slate-500"
                  />
                  <span className="text-slate-700 text-sm">Global</span>
                </label>
                <label className="flex items-center gap-2 px-3 py-1 rounded-full border border-slate-300 ${
                  (error || undefined) && errors.visibility ? 'border-red-300' : 'border-slate-300'
                } focus:ring-2 focus:ring-blue-500 focus:ring-offset-2">
                  <input
                    type="radio"
                    {...register('visibility', { value: 'private' } as any)}
                    value="private"
                    className="rounded border-slate-500"
                  />
                  <span className="text-slate-700 text-sm">Private</span>
                </label>
              </div>
              {errors.visibility && (
                <p className="mt-1 text-sm text-red-600">{errors.visibility.message}</p>
              )}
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
                  'Create Technology'
                )}
              </button>
            </div>
          </form>
        )}
      </div>
    </div>
  );
}