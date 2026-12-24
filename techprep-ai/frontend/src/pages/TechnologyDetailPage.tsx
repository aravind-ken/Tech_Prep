import React from 'react';
import { useParams, Link, useNavigate } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { technologiesApi, categoriesApi, topicsApi } from '../lib/api';
import { Loader2, ArrowLeft, Folder, FileText, BarChart3, Edit, Trash2, Plus, AlertTriangle } from 'lucide-react';
import { useAuth } from '../hooks/useApi';

export default function TechnologyDetailPage() {
  const { slug } = useParams<{ slug: string }>();
  const navigate = useNavigate();

  // Fetch technology by slug (we need to fetch all and find by slug)
  const { data: techData, isLoading: isLoadingTech, error: techError } = useQuery({
    queryKey: ['technologies'],
    queryFn: () => technologiesApi.list({ visibility: 'global', is_active: true }),
  });

  const technology = React.useMemo(() => {
    if (!techData?.technologies) return null;
    return techData.technologies.find((t: any) => t.slug === slug || t.id === slug);
  }, [techData, slug]);

  // Fetch categories for this technology
  const { data: catData, isLoading: isLoadingCat, error: catError } = useQuery({
    queryKey: ['categories', technology?.id],
    queryFn: () => categoriesApi.list(technology!.id),
    enabled: !!technology?.id,
  });

  // Fetch topics for each category (we'll show topics on hover or in a separate view)
  const categories = catData?.categories || [];
  const isLoading = isLoadingTech || isLoadingCat;
  const error = techError || catError;

  if (isLoading) {
    return (
      <div className="flex justify-center items-center min-h-[400px]">
        <Loader2 className="h-8 w-8 animate-spin" />
      </div>
    );
  }

  if (error || !technology) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[400px] text-red-600">
        <AlertTriangle className="h-8 w-8 mb-2" />
        <p>Failed to load technology.</p>
      </div>
    );
  }

  const totalTopics = categories.reduce((sum: number, cat: any) => sum + (cat.total_topics || 0), 0);

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center gap-4">
        <Link
          to="/technologies"
          className="text-slate-600 hover:text-slate-900 transition-colors"
        >
          <ArrowLeft className="h-5 w-5" />
        </Link>
        <div className="flex-1">
          <h1 className="text-2xl font-bold text-slate-900">{technology.name}</h1>
          {technology.description && (
            <p className="text-slate-600 mt-1">{technology.description}</p>
          )}
        </div>
        <Link
          to={`/technologies/${technology.id}/edit`}
          className="flex items-center gap-2 px-3 py-2 rounded-lg bg-slate-100 text-slate-700 hover:bg-slate-200 transition-colors"
        >
          <Edit className="h-4 w-4" />
          Edit
        </Link>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="bg-white rounded-lg border border-slate-200 p-4">
          <div className="flex items-center gap-3">
            <div className="p-2 rounded-lg bg-blue-100">
              <Folder className="h-5 w-5 text-blue-600" />
            </div>
            <div>
              <p className="text-sm text-slate-500">Categories</p>
              <p className="text-lg font-semibold text-slate-900">{categories.length}</p>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-lg border border-slate-200 p-4">
          <div className="flex items-center gap-3">
            <div className="p-2 rounded-lg bg-green-100">
              <FileText className="h-5 w-5 text-green-600" />
            </div>
            <div>
              <p className="text-sm text-slate-500">Topics</p>
              <p className="text-lg font-semibold text-slate-900">{totalTopics}</p>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-lg border border-slate-200 p-4">
          <div className="flex items-center gap-3">
            <div className="p-2 rounded-lg bg-purple-100">
              <BarChart3 className="h-5 w-5 text-purple-600" />
            </div>
            <div>
              <p className="text-sm text-slate-500">Status</p>
              <p className="text-lg font-semibold text-slate-900">
                {technology.is_active ? 'Active' : 'Inactive'}
              </p>
            </div>
          </div>
        </div>
      </div>

      {/* Categories Grid */}
      <div>
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-xl font-semibold text-slate-900">Categories</h2>
          <button
            onClick={() => navigate(`/technologies/${technology.id}/categories/create`)}
            className="flex items-center gap-2 px-3 py-2 rounded-lg bg-blue-600 text-white font-medium hover:bg-blue-700 transition-colors"
          >
            <Plus className="h-4 w-4" />
            Add Category
          </button>
        </div>

        {categories.length === 0 ? (
          <div className="bg-white rounded-lg border border-slate-200 p-6 text-center">
            <Folder className="h-12 w-12 text-slate-300 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-slate-900 mb-2">
              No categories yet
            </h3>
            <p className="text-slate-500">
              Create categories to organize your interview questions.
            </p>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {categories.map((category: any) => (
              <Link
                key={category.id}
                to={`/categories/${category.id}`}
                className="bg-white rounded-lg border border-slate-200 p-4 hover:shadow-sm transition-shadow"
              >
                <h3 className="font-medium text-slate-900">{category.name}</h3>
                {category.description && (
                  <p className="text-sm text-slate-500 mt-1 line-clamp-2">
                    {category.description}
                  </p>
                )}
                <div className="mt-3 text-xs text-slate-400">
                  <span>Active: {category.is_active ? 'Yes' : 'No'}</span>
                </div>
              </Link>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

function AlertTriangle({ className }: { className?: string }) {
  return (
    <svg className={className} fill="none" stroke="currentColor" viewBox="0 0 24 24">
      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.73 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
    </svg>
  );
}