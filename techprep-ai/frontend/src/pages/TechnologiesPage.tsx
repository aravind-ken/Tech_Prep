import React from 'react';
import { useTechnologies, useCreateTechnology } from '../hooks/useApi';
import { Loader2, Database, Plus, Edit, Archive } from 'lucide-react';
import { Link } from 'react-router-dom';

export default function TechnologiesPage() {
  const { data, isLoading, error } = useTechnologies();
  const createMutation = useCreateTechnology();

  if (isLoading) {
    return (
      <div className="flex justify-center items-center min-h-[400px]">
        <Loader2 className="h-8 w-8 animate-spin" />
      </div>
    );
  }

  const technologies = data?.technologies || [];

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Technologies</h1>
          <p className="text-slate-600 mt-1">
            Technical domains for interview preparation
          </p>
        </div>
        <Link
          to="/technologies/create"
          className="flex items-center gap-2 px-4 py-2 rounded-lg bg-blue-600 text-white font-medium hover:bg-blue-700 transition-colors"
        >
          <Plus className="h-4 w-4" />
          Create Technology
        </Link>
      </div>

      {/* Technologies Grid */}
      {technologies.length === 0 ? (
        <div className="bg-white rounded-lg border border-slate-200 p-8 text-center">
          <Database className="h-12 w-12 text-slate-300 mx-auto mb-4" />
          <h3 className="text-lg font-medium text-slate-900 mb-2">
            No technologies found
          </h3>
          <p className="text-slate-500 mb-4">
            Create your first technology to start building interview questions.
          </p>
          <Link
            to="/technologies/create"
            className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-blue-600 text-white font-medium hover:bg-blue-700"
          >
            <Plus className="h-4 w-4" />
            Create Technology
          </Link>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {technologies.map((tech) => (
            <div key={tech.id} className="bg-white rounded-lg border border-slate-200 p-4 hover:shadow-sm transition-shadow">
              <div className="flex items-start justify-between">
                <div className="flex-1">
                  <h3 className="font-medium text-slate-900">{tech.name}</h3>
                  {tech.description && (
                    <p className="text-sm text-slate-500 mt-1 line-clamp-2">
                      {tech.description}
                    </p>
                  )}
                </div>
                {tech.is_active ? (
                  <Archive className="h-4 w-4 text-slate-400 mt-1" />
                ) : (
                  <div className="w-2 h-2 rounded-full bg-gray-400 mt-1" />
                )}
              </div>
              
              <div className="mt-4 flex items-center justify-between text-xs text-slate-500">
                <span>{tech.visibility}</span>
                <Link
                  to={`/technologies/${tech.id}`}
                  className="text-blue-600 hover:text-blue-700"
                >
                  View Details
                </Link>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Error state */}
      {error && (
        <div className="bg-red-50 border border-red-200 rounded-lg p-4">
          <p className="text-red-700">
            {(error as any).message || 'Failed to load technologies'}
          </p>
        </div>
      )}
    </div>
  );
}