import React, { useState } from 'react';
import { useForm } from 'react-hook-form';
import { z } from 'zod';
import { zodResolver } from '@hookform/resolvers/zod';
import { useAuth, useCreateTechnology, useTechnologies } from '../hooks/useApi';
import { getErrorMessage } from '../lib/api';
import { Link, useNavigate } from 'react-router-dom';
import { AlertCircle, ArrowLeft, CheckCircle2, Loader2 } from 'lucide-react';

const technologySchema = z.object({
  name: z.string().min(2, 'Technology name is required').max(120),
  slug: z
    .string()
    .min(2, 'Slug is required')
    .max(120)
    .regex(/^[a-z0-9-]+$/, 'Slug must contain only lowercase letters, numbers, and hyphens'),
  description: z.string().optional(),
  icon: z.string().optional(),
  colour: z.string().optional(),
  visibility: z.enum(['global', 'private']),
});

type TechnologyFormData = z.infer<typeof technologySchema>;

const slugify = (val: string) =>
  val
    .toLowerCase()
    .trim()
    .replace(/[^a-z0-9\s-]/g, '')
    .replace(/\s+/g, '-')
    .replace(/-+/g, '-');

export default function CreateTechnologyPage() {
  const { user } = useAuth();
  const { data } = useTechnologies();

  if (user?.role !== 'admin') {
    return (
      <div className="max-w-2xl mx-auto bg-red-50 border border-red-200 rounded-lg p-6 text-red-700">
        <p className="font-medium">Admin access required.</p>
        <p className="text-sm mt-2">Only administrators can create technologies.</p>
        <Link to="/technologies" className="text-sm underline mt-4 inline-block">
          Back to technologies
        </Link>
      </div>
    );
  }
  const createMutation = useCreateTechnology();
  const navigate = useNavigate();
  const [slugTouched, setSlugTouched] = useState(false);
  const [submitError, setSubmitError] = useState<string | null>(null);
  const [success, setSuccess] = useState(false);

  const technologies = data?.technologies || [];

  const {
    register,
    handleSubmit,
    setValue,
    formState: { errors, isSubmitting },
  } = useForm<TechnologyFormData>({
    resolver: zodResolver(technologySchema),
    defaultValues: {
      name: '',
      slug: '',
      description: '',
      icon: 'code',
      colour: 'blue',
      visibility: 'global',
    },
  });

  const onSubmit = async (formData: TechnologyFormData) => {
    setSubmitError(null);
    setSuccess(false);

    const existing = technologies.find(
      (t) =>
        t.name.toLowerCase() === formData.name.trim().toLowerCase() ||
        t.slug === formData.slug.trim()
    );
    if (existing) {
      setSubmitError('A technology with this name or slug already exists.');
      return;
    }

    try {
      await createMutation.mutateAsync({
        name: formData.name.trim(),
        slug: formData.slug.trim(),
        description: formData.description || undefined,
        icon: formData.icon || undefined,
        colour: formData.colour || undefined,
        visibility: formData.visibility,
      });
      setSuccess(true);
      setTimeout(() => navigate('/technologies', { replace: true }), 400);
    } catch (err: any) {
      setSubmitError(getErrorMessage(err, 'Failed to create technology'));
    }
  };

  return (
    <div className="max-w-2xl mx-auto">
      <div className="mb-6 flex items-center gap-3">
        <Link
          to="/technologies"
          className="p-2 rounded-lg hover:bg-slate-200 text-slate-600 transition-colors"
        >
          <ArrowLeft className="h-5 w-5" />
        </Link>
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Create Technology</h1>
          <p className="text-sm text-slate-600">Add a new technical domain to PostgreSQL.</p>
        </div>
      </div>

      <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-6 md:p-8">
        {success && (
          <div className="mb-6 p-3 bg-green-50 border border-green-200 rounded-lg flex items-center gap-2 text-green-700 text-sm">
            <CheckCircle2 className="h-4 w-4 shrink-0" />
            <span>Technology created successfully! Redirecting...</span>
          </div>
        )}

        {submitError && (
          <div className="mb-6 p-3 bg-red-50 border border-red-200 rounded-lg flex items-center gap-2 text-red-700 text-sm">
            <AlertCircle className="h-4 w-4 shrink-0" />
            <span>{submitError}</span>
          </div>
        )}

        <form onSubmit={handleSubmit(onSubmit)} className="space-y-5">
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1.5">
              Technology Name *
            </label>
            <input
              type="text"
              {...register('name', {
                onChange: (e) => {
                  if (!slugTouched) {
                    setValue('slug', slugify(e.target.value), { shouldValidate: true });
                  }
                },
              })}
              className={`w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 ${
                errors.name ? 'border-red-400' : 'border-slate-300'
              }`}
              placeholder="e.g. Kubernetes Engineer"
            />
            {errors.name && <p className="mt-1 text-xs text-red-600">{errors.name.message}</p>}
          </div>

          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1.5">Slug *</label>
            <input
              type="text"
              {...register('slug', { onChange: () => setSlugTouched(true) })}
              className={`w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 ${
                errors.slug ? 'border-red-400' : 'border-slate-300'
              }`}
              placeholder="e.g. kubernetes-engineer"
            />
            {errors.slug && <p className="mt-1 text-xs text-red-600">{errors.slug.message}</p>}
          </div>

          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1.5">Description</label>
            <textarea
              {...register('description')}
              rows={3}
              className="w-full px-3 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500"
              placeholder="What does this technology cover?"
            />
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1.5">Icon</label>
              <select
                {...register('icon')}
                className="w-full px-3 py-2 border border-slate-300 rounded-lg bg-white focus:ring-2 focus:ring-blue-500"
              >
                <option value="code">Code</option>
                <option value="database">Database</option>
                <option value="brain">Brain / AI</option>
                <option value="sparkles">Sparkles / GenAI</option>
                <option value="layers">Layers</option>
                <option value="git-branch">Git Branch</option>
              </select>
            </div>

            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1.5">Colour</label>
              <select
                {...register('colour')}
                className="w-full px-3 py-2 border border-slate-300 rounded-lg bg-white focus:ring-2 focus:ring-blue-500"
              >
                <option value="blue">Blue</option>
                <option value="purple">Purple</option>
                <option value="cyan">Cyan</option>
                <option value="green">Green</option>
                <option value="indigo">Indigo</option>
                <option value="orange">Orange</option>
                <option value="teal">Teal</option>
                <option value="emerald">Emerald</option>
                <option value="amber">Amber</option>
                <option value="rose">Rose</option>
                <option value="violet">Violet</option>
              </select>
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-slate-700 mb-2">Visibility</label>
            <div className="flex gap-3">
              <label className="inline-flex items-center gap-2 px-3 py-1.5 rounded-lg border border-slate-300 cursor-pointer hover:bg-slate-50 text-sm">
                <input type="radio" {...register('visibility')} value="global" />
                <span>Global</span>
              </label>
              <label className="inline-flex items-center gap-2 px-3 py-1.5 rounded-lg border border-slate-300 cursor-pointer hover:bg-slate-50 text-sm">
                <input type="radio" {...register('visibility')} value="private" />
                <span>Private</span>
              </label>
            </div>
          </div>

          <div className="flex items-center justify-end gap-3 pt-4 border-t border-slate-200">
            <Link
              to="/technologies"
              className="px-4 py-2 rounded-lg border border-slate-300 text-slate-700 font-medium hover:bg-slate-50"
            >
              Cancel
            </Link>
            <button
              type="submit"
              disabled={isSubmitting || createMutation.isPending}
              className="inline-flex items-center gap-2 px-5 py-2 rounded-lg bg-blue-600 text-white font-medium hover:bg-blue-700 disabled:opacity-50"
            >
              {(isSubmitting || createMutation.isPending) && (
                <Loader2 className="h-4 w-4 animate-spin" />
              )}
              Create Technology
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
