import React, { useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { useAuth, useAllTopics, useCategories, useCreateCategory, useCreateTopic, useTechnologies } from '../hooks/useApi';
import { getErrorMessage } from '../lib/api';
import {
  AlertCircle,
  AlertTriangle,
  ArrowLeft,
  BarChart3,
  Edit,
  FileText,
  Folder,
  Loader2,
  Plus,
} from 'lucide-react';

export default function TechnologyDetailPage() {
  const { slug } = useParams<{ slug: string }>();
  const { user } = useAuth();

  const { data: techData, isLoading: isLoadingTech, error: techError } = useTechnologies();
  const technology = React.useMemo(
    () => (techData?.technologies || []).find((t) => t.slug === slug || t.id === slug) || null,
    [techData, slug]
  );

  const { data: catData, isLoading: isLoadingCat, error: catError } = useCategories(
    technology?.id || ''
  );
  const { data: topicsData } = useAllTopics(undefined, technology?.id || undefined);

  const createCategory = useCreateCategory();
  const createTopic = useCreateTopic();

  const [showAddCat, setShowAddCat] = useState(false);
  const [catName, setCatName] = useState('');
  const [catDesc, setCatDesc] = useState('');
  const [formError, setFormError] = useState<string | null>(null);

  const [activeTopicCatId, setActiveTopicCatId] = useState<string | null>(null);
  const [topicName, setTopicName] = useState('');
  const [topicDesc, setTopicDesc] = useState('');

  const categories = catData?.categories || [];
  const topics = topicsData?.topics || [];

  const handleAddCategory = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!technology || !catName.trim()) return;
    setFormError(null);
    try {
      await createCategory.mutateAsync({
        technology_id: technology.id,
        name: catName.trim(),
        description: catDesc.trim() || undefined,
      });
      setCatName('');
      setCatDesc('');
      setShowAddCat(false);
    } catch (err: any) {
      setFormError(getErrorMessage(err, 'Failed to create category'));
    }
  };

  const handleAddTopic = async (e: React.FormEvent, categoryId: string) => {
    e.preventDefault();
    if (!topicName.trim()) return;
    setFormError(null);
    try {
      await createTopic.mutateAsync({
        category_id: categoryId,
        name: topicName.trim(),
        description: topicDesc.trim() || undefined,
      });
      setTopicName('');
      setTopicDesc('');
      setActiveTopicCatId(null);
    } catch (err: any) {
      setFormError(getErrorMessage(err, 'Failed to create topic'));
    }
  };

  if (isLoadingTech || isLoadingCat) {
    return (
      <div className="flex justify-center items-center min-h-[300px]">
        <Loader2 className="h-8 w-8 animate-spin text-blue-600" />
      </div>
    );
  }

  if (techError || catError || !technology) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[300px] text-red-600 gap-2">
        <AlertTriangle className="h-8 w-8" />
        <p>Failed to load technology.</p>
        <Link to="/technologies" className="text-sm text-blue-600 underline">
          Back to technologies
        </Link>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center gap-4">
        <Link
          to="/technologies"
          className="p-2 rounded-lg text-slate-600 hover:text-slate-900 hover:bg-slate-200"
        >
          <ArrowLeft className="h-5 w-5" />
        </Link>
        <div className="flex-1 min-w-0">
          <h1 className="text-2xl font-bold text-slate-900">{technology.name}</h1>
          {technology.description && (
            <p className="text-slate-600 text-sm mt-1">{technology.description}</p>
          )}
        </div>
        <div className="flex items-center gap-2">
          <Link
            to={`/questions?technology_id=${technology.id}`}
            className="px-3 py-2 rounded-lg border border-slate-300 bg-white text-sm font-medium text-slate-700 hover:bg-slate-50"
          >
            View Questions
          </Link>
          {user?.role === 'admin' && (
            <Link
              to={`/technologies/${technology.id}/edit`}
              className="inline-flex items-center gap-1.5 px-3 py-2 rounded-lg bg-slate-100 text-sm font-medium text-slate-700 hover:bg-slate-200"
            >
              <Edit className="h-4 w-4" />
              Edit
            </Link>
          )}
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="bg-white rounded-xl border border-slate-200 p-4 flex items-center gap-3">
          <div className="p-2 rounded-lg bg-blue-100">
            <Folder className="h-5 w-5 text-blue-600" />
          </div>
          <div>
            <p className="text-xs text-slate-500">Categories</p>
            <p className="text-xl font-semibold text-slate-900">{categories.length}</p>
          </div>
        </div>
        <div className="bg-white rounded-xl border border-slate-200 p-4 flex items-center gap-3">
          <div className="p-2 rounded-lg bg-green-100">
            <FileText className="h-5 w-5 text-green-600" />
          </div>
          <div>
            <p className="text-xs text-slate-500">Topics</p>
            <p className="text-xl font-semibold text-slate-900">{topics.length}</p>
          </div>
        </div>
        <div className="bg-white rounded-xl border border-slate-200 p-4 flex items-center gap-3">
          <div className="p-2 rounded-lg bg-purple-100">
            <BarChart3 className="h-5 w-5 text-purple-600" />
          </div>
          <div>
            <p className="text-xs text-slate-500">Questions</p>
            <p className="text-xl font-semibold text-slate-900">
              {technology.question_count ?? 0}
            </p>
          </div>
        </div>
      </div>

      {formError && (
        <div className="p-3 bg-red-50 border border-red-200 rounded-lg flex items-center gap-2 text-red-700 text-sm">
          <AlertCircle className="h-4 w-4 shrink-0" />
          <span>{formError}</span>
        </div>
      )}

      <div>
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-semibold text-slate-900">Categories & Topics</h2>
          {user?.role === 'admin' && (
            <button
              type="button"
              onClick={() => setShowAddCat((v) => !v)}
              className="inline-flex items-center gap-1.5 px-3 py-2 rounded-lg bg-blue-600 text-white text-sm font-medium hover:bg-blue-700"
            >
              <Plus className="h-4 w-4" />
              Add Category
            </button>
          )}
        </div>

        {showAddCat && (
          <form
            onSubmit={handleAddCategory}
            className="mb-4 bg-white border border-blue-200 rounded-xl p-4 space-y-3"
          >
            <h3 className="text-sm font-semibold text-slate-900">New Category</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
              <input
                type="text"
                required
                value={catName}
                onChange={(e) => setCatName(e.target.value)}
                placeholder="Category name"
                className="px-3 py-2 border border-slate-300 rounded-lg text-sm focus:ring-2 focus:ring-blue-500"
              />
              <input
                type="text"
                value={catDesc}
                onChange={(e) => setCatDesc(e.target.value)}
                placeholder="Short description (optional)"
                className="px-3 py-2 border border-slate-300 rounded-lg text-sm focus:ring-2 focus:ring-blue-500"
              />
            </div>
            <div className="flex justify-end gap-2">
              <button
                type="button"
                onClick={() => setShowAddCat(false)}
                className="px-3 py-1.5 text-sm rounded-lg border border-slate-300 text-slate-700 hover:bg-slate-50"
              >
                Cancel
              </button>
              <button
                type="submit"
                disabled={createCategory.isPending}
                className="px-3 py-1.5 text-sm rounded-lg bg-blue-600 text-white hover:bg-blue-700 disabled:opacity-50"
              >
                {createCategory.isPending ? 'Saving...' : 'Save Category'}
              </button>
            </div>
          </form>
        )}

        {categories.length === 0 ? (
          <div className="bg-white rounded-xl border border-slate-200 p-8 text-center">
            <Folder className="h-10 w-10 text-slate-300 mx-auto mb-3" />
            <p className="text-slate-600 text-sm">No categories yet. Click "Add Category" above.</p>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {categories.map((category) => {
              const catTopics = topics.filter((t) => t.category_id === category.id);
              return (
                <div
                  key={category.id}
                  className="bg-white rounded-xl border border-slate-200 p-5 space-y-3"
                >
                  <div className="flex items-start justify-between gap-2">
                    <div>
                      <h3 className="font-semibold text-slate-900">{category.name}</h3>
                      {category.description && (
                        <p className="text-xs text-slate-500 mt-0.5">{category.description}</p>
                      )}
                    </div>
                    {user?.role === 'admin' && (
                      <button
                        type="button"
                        onClick={() =>
                          setActiveTopicCatId(activeTopicCatId === category.id ? null : category.id)
                        }
                        className="inline-flex items-center gap-1 text-xs font-medium text-blue-600 hover:text-blue-700 shrink-0"
                      >
                        <Plus className="h-3.5 w-3.5" />
                        Add Topic
                      </button>
                    )}
                  </div>

                  {activeTopicCatId === category.id && (
                    <form
                      onSubmit={(e) => handleAddTopic(e, category.id)}
                      className="p-3 bg-slate-50 rounded-lg space-y-2 border border-slate-200"
                    >
                      <input
                        type="text"
                        required
                        value={topicName}
                        onChange={(e) => setTopicName(e.target.value)}
                        placeholder="Topic name"
                        className="w-full px-3 py-1.5 border border-slate-300 rounded-lg text-sm bg-white"
                      />
                      <input
                        type="text"
                        value={topicDesc}
                        onChange={(e) => setTopicDesc(e.target.value)}
                        placeholder="Description (optional)"
                        className="w-full px-3 py-1.5 border border-slate-300 rounded-lg text-sm bg-white"
                      />
                      <div className="flex justify-end gap-2">
                        <button
                          type="button"
                          onClick={() => setActiveTopicCatId(null)}
                          className="px-2.5 py-1 text-xs rounded border border-slate-300 text-slate-600"
                        >
                          Cancel
                        </button>
                        <button
                          type="submit"
                          disabled={createTopic.isPending}
                          className="px-2.5 py-1 text-xs rounded bg-blue-600 text-white hover:bg-blue-700"
                        >
                          {createTopic.isPending ? 'Saving...' : 'Save Topic'}
                        </button>
                      </div>
                    </form>
                  )}

                  {catTopics.length === 0 ? (
                    <p className="text-xs text-slate-400">No topics yet.</p>
                  ) : (
                    <ul className="divide-y divide-slate-100">
                      {catTopics.map((tp) => (
                        <li key={tp.id} className="py-2 flex items-center justify-between text-sm">
                          <Link
                            to={`/questions?topic_id=${tp.id}`}
                            className="text-slate-700 hover:text-blue-600 font-medium"
                          >
                            {tp.name}
                          </Link>
                          <span className="text-xs text-slate-400">
                            {tp.question_count ?? 0} Qs
                          </span>
                        </li>
                      ))}
                    </ul>
                  )}
                </div>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
}
