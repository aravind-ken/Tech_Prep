import React from 'react';
import { useAuth, useArchiveTechnology, useTechnologies } from '../hooks/useApi';
import { getErrorMessage } from '../lib/api';
import { AlertCircle, Archive, Database, Edit, Loader2, Plus } from 'lucide-react';
import { Link } from 'react-router-dom';

export default function TechnologiesPage() {
  const { user } = useAuth();
  const { data, isLoading, error } = useTechnologies();
  const archiveMutation = useArchiveTechnology();

  const technologies = data?.technologies || [];

  const handleArchive = async (id: string, name: string) => {
    if (!window.confirm(`Archive "${name}" and its categories/topics/questions?`)) return;
    await archiveMutation.mutateAsync(id);
  };

  if (isLoading) {
    return (
      <div className="flex justify-center items-center min-h-[300px]">
        <Loader2 className="h-8 w-8 animate-spin text-blue-600" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Technologies</h1>
          <p className="text-slate-600 text-sm mt-1">
            {technologies.length} active technical domain{technologies.length === 1 ? '' : 's'}
          </p>
        </div>
        {user?.role === 'admin' && (
          <Link
            to="/technologies/create"
            className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-blue-600 text-white font-medium hover:bg-blue-700 transition-colors"
          >
            <Plus className="h-4 w-4" />
            Create Technology
          </Link>
        )}
      </div>

      {error && (
        <div className="bg-red-50 border border-red-200 rounded-lg p-4 flex items-center gap-2 text-red-700 text-sm">
          <AlertCircle className="h-4 w-4 shrink-0" />
          <p>{getErrorMessage(error, 'Failed to load technologies')}</p>
        </div>
      )}

      {technologies.length === 0 ? (
        <div className="bg-white rounded-xl border border-slate-200 p-10 text-center">
          <Database className="h-12 w-12 text-slate-300 mx-auto mb-3" />
          <h3 className="text-lg font-medium text-slate-900 mb-2">No technologies found</h3>
          <p className="text-slate-500 text-sm mb-4">
            Create your first technology to start organizing interview questions.
          </p>
          {user?.role === 'admin' && (
            <Link
              to="/technologies/create"
              className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-blue-600 text-white text-sm font-medium hover:bg-blue-700"
            >
              <Plus className="h-4 w-4" />
              Create Technology
            </Link>
          )}
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {technologies.map((tech) => (
            <div
              key={tech.id}
              className="bg-white rounded-xl border border-slate-200 p-5 hover:shadow-sm transition-shadow flex flex-col justify-between gap-4"
            >
              <div>
                <div className="flex items-start justify-between gap-2">
                  <Link
                    to={`/technologies/${tech.slug}`}
                    className="font-semibold text-slate-900 hover:text-blue-600"
                  >
                    {tech.name}
                  </Link>
                  <span className="px-2 py-0.5 rounded-full text-[11px] font-medium bg-slate-100 text-slate-600 capitalize">
                    {tech.visibility}
                  </span>
                </div>
                {tech.description && (
                  <p className="text-sm text-slate-500 mt-1.5 line-clamp-2">{tech.description}</p>
                )}
                <div className="mt-3 flex items-center gap-4 text-xs text-slate-500">
                  <span>{tech.category_count ?? 0} categories</span>
                  <span>{tech.question_count ?? 0} questions</span>
                </div>
              </div>

              <div className="flex items-center justify-between pt-3 border-t border-slate-100 text-sm">
                <Link
                  to={`/technologies/${tech.slug}`}
                  className="text-blue-600 font-medium hover:text-blue-700"
                >
                  Manage →
                </Link>
                {user?.role === 'admin' && (
                  <div className="flex items-center gap-1">
                    <Link
                      to={`/technologies/${tech.id}/edit`}
                      className="p-1.5 rounded-lg text-slate-500 hover:text-amber-600 hover:bg-amber-50"
                      title="Edit"
                    >
                      <Edit className="h-4 w-4" />
                    </Link>
                    <button
                      type="button"
                      onClick={() => handleArchive(tech.id, tech.name)}
                      disabled={archiveMutation.isPending}
                      className="p-1.5 rounded-lg text-slate-500 hover:text-red-600 hover:bg-red-50 disabled:opacity-50"
                      title="Archive"
                    >
                      <Archive className="h-4 w-4" />
                    </button>
                  </div>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
