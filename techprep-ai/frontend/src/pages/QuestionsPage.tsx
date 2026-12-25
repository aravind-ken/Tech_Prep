import React, { useMemo, useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { useAuth, useAllQuestions, useArchiveQuestion, useQuestionOptions } from '../hooks/useApi';
import { getErrorMessage } from '../lib/api';
import {
  AlertCircle,
  Database,
  Edit,
  Eye,
  Loader2,
  Plus,
  Search,
  Trash2,
  X,
} from 'lucide-react';

const difficultyClasses: Record<string, string> = {
  beginner: 'bg-green-100 text-green-700',
  intermediate: 'bg-blue-100 text-blue-700',
  advanced: 'bg-amber-100 text-amber-700',
  expert: 'bg-red-100 text-red-700',
};

const statusClasses: Record<string, string> = {
  published: 'bg-emerald-100 text-emerald-700',
  draft: 'bg-slate-100 text-slate-700',
  archived: 'bg-rose-100 text-rose-700',
};

export default function QuestionsPage() {
  const { user } = useAuth();
  const [searchParams] = useSearchParams();
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedTechnology, setSelectedTechnology] = useState(searchParams.get('technology_id') || '');
  const [selectedCategory, setSelectedCategory] = useState(searchParams.get('category_id') || '');
  const [selectedTopic, setSelectedTopic] = useState(searchParams.get('topic_id') || '');
  const [selectedDifficulty, setSelectedDifficulty] = useState('');
  const [selectedType, setSelectedType] = useState('');
  const [selectedStatus, setSelectedStatus] = useState('');

  const { data: options } = useQuestionOptions();
  const archiveMutation = useArchiveQuestion();

  const { data: questionsData, isLoading, error } = useAllQuestions({
    technology_id: selectedTechnology || undefined,
    category_id: selectedCategory || undefined,
    topic_id: selectedTopic || undefined,
    difficulty: selectedDifficulty || undefined,
    question_type: selectedType || undefined,
    status: selectedStatus || undefined,
    search: searchQuery.trim() || undefined,
  });

  const technologies = options?.technologies || [];
  const filteredCategories = useMemo(() => {
    const all = options?.categories || [];
    return selectedTechnology ? all.filter((c) => c.technology_id === selectedTechnology) : all;
  }, [options, selectedTechnology]);

  const filteredTopics = useMemo(() => {
    const all = options?.topics || [];
    if (selectedCategory) return all.filter((t) => t.category_id === selectedCategory);
    if (selectedTechnology) {
      const catIds = new Set(filteredCategories.map((c) => c.id));
      return all.filter((t) => catIds.has(t.category_id));
    }
    return all;
  }, [options, selectedCategory, selectedTechnology, filteredCategories]);

  const questions = questionsData?.questions || [];

  const hasFilters = Boolean(
    searchQuery ||
      selectedTechnology ||
      selectedCategory ||
      selectedTopic ||
      selectedDifficulty ||
      selectedType ||
      selectedStatus
  );

  const clearFilters = () => {
    setSearchQuery('');
    setSelectedTechnology('');
    setSelectedCategory('');
    setSelectedTopic('');
    setSelectedDifficulty('');
    setSelectedType('');
    setSelectedStatus('');
  };

  const handleArchive = async (id: string) => {
    if (!window.confirm('Archive this question?')) return;
    await archiveMutation.mutateAsync(id);
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Interview Questions</h1>
          <p className="text-slate-600 text-sm mt-1">
            Showing {questions.length} question{questions.length === 1 ? '' : 's'} from PostgreSQL
          </p>
        </div>
        {user?.role === 'admin' && (
          <Link
            to="/questions/create"
            className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-blue-600 text-white font-medium hover:bg-blue-700 transition-colors"
          >
            <Plus className="h-4 w-4" />
            Create Question
          </Link>
        )}
      </div>

      {/* Filters */}
      <div className="bg-white rounded-xl border border-slate-200 p-4 shadow-sm space-y-3">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-3">
          <div className="lg:col-span-2 relative">
            <Search className="absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Search questions or answers..."
              className="w-full pl-9 pr-3 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent text-sm"
            />
          </div>

          <select
            value={selectedTechnology}
            onChange={(e) => {
              setSelectedTechnology(e.target.value);
              setSelectedCategory('');
              setSelectedTopic('');
            }}
            className="px-3 py-2 border border-slate-300 rounded-lg bg-white text-sm focus:ring-2 focus:ring-blue-500"
          >
            <option value="">All Technologies</option>
            {technologies.map((tech) => (
              <option key={tech.id} value={tech.id}>
                {tech.name}
              </option>
            ))}
          </select>

          <select
            value={selectedCategory}
            onChange={(e) => {
              setSelectedCategory(e.target.value);
              setSelectedTopic('');
            }}
            className="px-3 py-2 border border-slate-300 rounded-lg bg-white text-sm focus:ring-2 focus:ring-blue-500"
          >
            <option value="">All Categories</option>
            {filteredCategories.map((cat) => (
              <option key={cat.id} value={cat.id}>
                {cat.name}
              </option>
            ))}
          </select>

          <select
            value={selectedTopic}
            onChange={(e) => setSelectedTopic(e.target.value)}
            className="px-3 py-2 border border-slate-300 rounded-lg bg-white text-sm focus:ring-2 focus:ring-blue-500"
          >
            <option value="">All Topics</option>
            {filteredTopics.map((topic) => (
              <option key={topic.id} value={topic.id}>
                {topic.name}
              </option>
            ))}
          </select>

          <select
            value={selectedDifficulty}
            onChange={(e) => setSelectedDifficulty(e.target.value)}
            className="px-3 py-2 border border-slate-300 rounded-lg bg-white text-sm focus:ring-2 focus:ring-blue-500"
          >
            <option value="">All Difficulties</option>
            {(options?.difficulties || []).map((opt) => (
              <option key={opt.value} value={opt.value}>
                {opt.label}
              </option>
            ))}
          </select>

          <select
            value={selectedType}
            onChange={(e) => setSelectedType(e.target.value)}
            className="px-3 py-2 border border-slate-300 rounded-lg bg-white text-sm focus:ring-2 focus:ring-blue-500"
          >
            <option value="">All Types</option>
            {(options?.question_types || []).map((opt) => (
              <option key={opt.value} value={opt.value}>
                {opt.label}
              </option>
            ))}
          </select>

          <select
            value={selectedStatus}
            onChange={(e) => setSelectedStatus(e.target.value)}
            className="px-3 py-2 border border-slate-300 rounded-lg bg-white text-sm focus:ring-2 focus:ring-blue-500"
          >
            <option value="">All Statuses</option>
            {(options?.statuses || []).map((opt) => (
              <option key={opt.value} value={opt.value}>
                {opt.label}
              </option>
            ))}
          </select>
        </div>

        {hasFilters && (
          <div className="flex justify-end">
            <button
              type="button"
              onClick={clearFilters}
              className="inline-flex items-center gap-1 text-xs font-medium text-slate-600 hover:text-slate-900"
            >
              <X className="h-3.5 w-3.5" />
              Clear filters
            </button>
          </div>
        )}
      </div>

      {/* Results */}
      <div className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
        {error && (
          <div className="m-4 p-3 bg-red-50 border border-red-200 rounded-lg flex items-center gap-2 text-red-700 text-sm">
            <AlertCircle className="h-4 w-4 shrink-0" />
            <span>{getErrorMessage(error, 'Failed to load questions')}</span>
          </div>
        )}

        {isLoading ? (
          <div className="flex justify-center items-center py-16">
            <Loader2 className="h-8 w-8 animate-spin text-blue-600" />
          </div>
        ) : questions.length === 0 ? (
          <div className="text-center py-16 px-4">
            <Database className="h-12 w-12 text-slate-300 mx-auto mb-3" />
            <h3 className="text-base font-semibold text-slate-900 mb-1">No questions found</h3>
            <p className="text-sm text-slate-500 mb-4">
              {hasFilters
                ? 'Try adjusting or clearing your filters.'
                : 'Create your first interview question to get started.'}
            </p>
            {hasFilters ? (
              <button
                type="button"
                onClick={clearFilters}
                className="px-4 py-2 rounded-lg border border-slate-300 text-sm font-medium text-slate-700 hover:bg-slate-50"
              >
                Clear Filters
              </button>
            ) : (
              user?.role === 'admin' && (
                <Link
                  to="/questions/create"
                  className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-blue-600 text-white text-sm font-medium hover:bg-blue-700"
                >
                  <Plus className="h-4 w-4" />
                  Create Question
                </Link>
              )
            )}
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="bg-slate-50 border-b border-slate-200">
                <tr>
                  <th className="text-left px-4 py-3 text-xs font-semibold text-slate-500 uppercase">
                    Question
                  </th>
                  <th className="text-left px-4 py-3 text-xs font-semibold text-slate-500 uppercase">
                    Technology / Topic
                  </th>
                  <th className="text-left px-4 py-3 text-xs font-semibold text-slate-500 uppercase">
                    Difficulty
                  </th>
                  <th className="text-left px-4 py-3 text-xs font-semibold text-slate-500 uppercase">
                    Type
                  </th>
                  <th className="text-left px-4 py-3 text-xs font-semibold text-slate-500 uppercase">
                    Status
                  </th>
                  <th className="text-right px-4 py-3 text-xs font-semibold text-slate-500 uppercase">
                    Actions
                  </th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200">
                {questions.map((q) => (
                  <tr key={q.id} className="hover:bg-slate-50 transition-colors">
                    <td className="px-4 py-3 max-w-md">
                      <Link
                        to={`/questions/${q.id}`}
                        className="font-medium text-slate-900 hover:text-blue-600 line-clamp-2"
                      >
                        {q.question}
                      </Link>
                      {q.is_frequently_asked && (
                        <span className="inline-block mt-1 text-[11px] font-medium px-1.5 py-0.5 rounded bg-yellow-100 text-yellow-800">
                          FAQ
                        </span>
                      )}
                    </td>
                    <td className="px-4 py-3 text-slate-600 whitespace-nowrap">
                      <div className="font-medium text-slate-800">{q.technology_name || '—'}</div>
                      <div className="text-xs text-slate-500">{q.topic_name || '—'}</div>
                    </td>
                    <td className="px-4 py-3 whitespace-nowrap">
                      <span
                        className={`px-2 py-1 rounded-full text-xs font-medium capitalize ${
                          difficultyClasses[q.difficulty] || 'bg-slate-100 text-slate-700'
                        }`}
                      >
                        {q.difficulty}
                      </span>
                    </td>
                    <td className="px-4 py-3 whitespace-nowrap text-slate-600 capitalize">
                      {q.question_type.replace('-', ' ')}
                    </td>
                    <td className="px-4 py-3 whitespace-nowrap">
                      <span
                        className={`px-2 py-1 rounded-full text-xs font-medium capitalize ${
                          statusClasses[q.status] || 'bg-slate-100 text-slate-700'
                        }`}
                      >
                        {q.status}
                      </span>
                    </td>
                    <td className="px-4 py-3 whitespace-nowrap text-right">
                      <div className="inline-flex items-center gap-1">
                        <Link
                          to={`/questions/${q.id}`}
                          className="p-1.5 rounded-lg text-slate-500 hover:text-blue-600 hover:bg-blue-50"
                          title="View"
                        >
                          <Eye className="h-4 w-4" />
                        </Link>
                        {user?.role === 'admin' && (
                          <>
                            <Link
                              to={`/questions/${q.id}/edit`}
                              className="p-1.5 rounded-lg text-slate-500 hover:text-amber-600 hover:bg-amber-50"
                              title="Edit"
                            >
                              <Edit className="h-4 w-4" />
                            </Link>
                            <button
                              type="button"
                              onClick={() => handleArchive(q.id)}
                              disabled={archiveMutation.isPending}
                              className="p-1.5 rounded-lg text-slate-500 hover:text-red-600 hover:bg-red-50 disabled:opacity-50"
                              title="Archive"
                            >
                              <Trash2 className="h-4 w-4" />
                            </button>
                          </>
                        )}
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
