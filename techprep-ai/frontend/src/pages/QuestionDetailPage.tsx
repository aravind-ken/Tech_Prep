import React from 'react';
import { useParams, Link } from 'react-router-dom';
import { useAuth, useMyBookmarks, useQuestion, useToggleBookmark } from '../hooks/useApi';
import {
  AlertTriangle,
  ArrowLeft,
  Bookmark,
  CheckCircle2,
  Code,
  Edit,
  ExternalLink,
  Loader2,
} from 'lucide-react';

export default function QuestionDetailPage() {
  const { id } = useParams<{ id: string }>();
  const { user } = useAuth();
  const { data: question, isLoading, error } = useQuestion(id || '');
  const { data: bookmarksData } = useMyBookmarks();
  const toggleBookmark = useToggleBookmark();

  const isBookmarked = React.useMemo(
    () => (bookmarksData?.bookmarks || []).some((b) => b.question_id === id),
    [bookmarksData, id]
  );

  if (isLoading) {
    return (
      <div className="flex justify-center items-center min-h-[300px]">
        <Loader2 className="h-8 w-8 animate-spin text-blue-600" />
      </div>
    );
  }

  if (error || !question) {
    return (
      <div className="flex flex-col justify-center items-center min-h-[300px] text-red-600 gap-2">
        <AlertTriangle className="h-8 w-8" />
        <p>Failed to load question.</p>
        <Link to="/questions" className="text-sm text-blue-600 underline">
          Back to questions
        </Link>
      </div>
    );
  }

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <div className="flex items-start gap-4">
        <Link
          to="/questions"
          className="mt-1 p-2 rounded-lg text-slate-500 hover:text-slate-900 hover:bg-slate-200"
        >
          <ArrowLeft className="h-5 w-5" />
        </Link>
        <div className="flex-1 min-w-0">
          <p className="text-xs font-medium text-blue-600 mb-1">
            {[question.technology_name, question.category_name, question.topic_name]
              .filter(Boolean)
              .join(' / ')}
          </p>
          <h1 className="text-2xl font-bold text-slate-900">{question.question}</h1>
        </div>
        <div className="flex items-center gap-2 shrink-0">
          <button
            type="button"
            onClick={() => id && toggleBookmark.mutate(id)}
            disabled={toggleBookmark.isPending}
            className={`p-2 rounded-lg border transition-colors ${
              isBookmarked
                ? 'bg-blue-50 border-blue-200 text-blue-600'
                : 'border-slate-200 text-slate-500 hover:text-blue-600 hover:bg-slate-50'
            }`}
            title={isBookmarked ? 'Remove bookmark' : 'Bookmark question'}
          >
            <Bookmark className={`h-5 w-5 ${isBookmarked ? 'fill-current' : ''}`} />
          </button>
          {user?.role === 'admin' && (
            <Link
              to={`/questions/${id}/edit`}
              className="inline-flex items-center gap-1.5 px-3 py-2 rounded-lg border border-slate-200 bg-white text-sm font-medium text-slate-700 hover:bg-slate-50"
            >
              <Edit className="h-4 w-4" />
              Edit
            </Link>
          )}
        </div>
      </div>

      <div className="flex flex-wrap items-center gap-2 text-xs font-medium">
        <span className="px-2.5 py-1 bg-blue-100 text-blue-700 rounded-full capitalize">
          {question.difficulty}
        </span>
        <span className="px-2.5 py-1 bg-purple-100 text-purple-700 rounded-full capitalize">
          {question.question_type.replace('-', ' ')}
        </span>
        <span className="px-2.5 py-1 bg-slate-100 text-slate-700 rounded-full capitalize">
          {question.status}
        </span>
        {question.experience_level && (
          <span className="px-2.5 py-1 bg-emerald-100 text-emerald-700 rounded-full">
            {question.experience_level}
          </span>
        )}
        <span className="px-2.5 py-1 bg-slate-100 text-slate-600 rounded-full">
          {question.estimated_reading_minutes} min read
        </span>
      </div>

      <div className="bg-white border border-slate-200 rounded-xl p-6 space-y-6 shadow-sm">
        {question.short_answer && (
          <div>
            <h3 className="text-base font-semibold text-slate-900 mb-2">Short Answer</h3>
            <p className="text-slate-700 leading-relaxed">{question.short_answer}</p>
          </div>
        )}

        {question.detailed_answer && (
          <div>
            <h3 className="text-base font-semibold text-slate-900 mb-2">Detailed Answer</h3>
            <p className="text-slate-700 leading-relaxed whitespace-pre-line">
              {question.detailed_answer}
            </p>
          </div>
        )}

        {question.options && question.options.length > 0 && (
          <div>
            <h3 className="text-base font-semibold text-slate-900 mb-2">Options</h3>
            <ul className="space-y-2">
              {question.options.map((opt) => (
                <li
                  key={opt.id}
                  className={`p-3 rounded-lg border text-sm ${
                    opt.is_correct
                      ? 'bg-green-50 border-green-200 text-green-900'
                      : 'bg-slate-50 border-slate-200 text-slate-700'
                  }`}
                >
                  <div className="flex items-center gap-2 font-medium">
                    {opt.is_correct && <CheckCircle2 className="h-4 w-4 text-green-600" />}
                    <span>{opt.option_text}</span>
                  </div>
                  {opt.explanation && (
                    <p className="text-xs mt-1 text-slate-600">{opt.explanation}</p>
                  )}
                </li>
              ))}
            </ul>
          </div>
        )}

        {question.practical_example && (
          <div>
            <h3 className="text-base font-semibold text-slate-900 mb-2 flex items-center gap-2">
              <Code className="h-4 w-4" />
              Practical Example
            </h3>
            <pre className="text-sm font-mono p-4 bg-slate-900 text-slate-100 rounded-lg overflow-x-auto">
              <code>{question.practical_example}</code>
            </pre>
          </div>
        )}

        {question.code_examples && question.code_examples.length > 0 && (
          <div className="space-y-3">
            <h3 className="text-base font-semibold text-slate-900">Code Examples</h3>
            {question.code_examples.map((ce) => (
              <div key={ce.id} className="border border-slate-200 rounded-lg overflow-hidden">
                <div className="bg-slate-50 px-4 py-2 text-sm font-medium text-slate-700 flex justify-between">
                  <span>{ce.title}</span>
                  <span className="uppercase text-xs text-slate-500">{ce.language}</span>
                </div>
                <pre className="text-sm font-mono p-4 bg-slate-900 text-slate-100 overflow-x-auto">
                  <code>{ce.source_code}</code>
                </pre>
                {(ce.expected_output || ce.explanation) && (
                  <div className="p-3 text-sm text-slate-600 space-y-1 bg-white">
                    {ce.expected_output && (
                      <p>
                        <strong>Output:</strong> <code>{ce.expected_output}</code>
                      </p>
                    )}
                    {ce.explanation && <p>{ce.explanation}</p>}
                  </div>
                )}
              </div>
            ))}
          </div>
        )}

        {question.real_world_use_case && (
          <div>
            <h3 className="text-base font-semibold text-slate-900 mb-2">Real World Use Case</h3>
            <p className="text-slate-700 leading-relaxed">{question.real_world_use_case}</p>
          </div>
        )}

        {question.common_mistakes && (
          <div className="bg-amber-50 border border-amber-200 rounded-lg p-4">
            <h3 className="text-base font-semibold text-amber-900 mb-1">Common Mistakes</h3>
            <p className="text-amber-800 text-sm leading-relaxed">{question.common_mistakes}</p>
          </div>
        )}

        {question.followups && question.followups.length > 0 && (
          <div>
            <h3 className="text-base font-semibold text-slate-900 mb-2">Follow-up Questions</h3>
            <div className="space-y-3">
              {question.followups.map((fu) => (
                <div key={fu.id} className="p-3 rounded-lg bg-slate-50 border border-slate-200">
                  <p className="font-medium text-slate-900 text-sm">{fu.followup_question}</p>
                  {fu.followup_answer && (
                    <p className="text-slate-600 text-sm mt-1">{fu.followup_answer}</p>
                  )}
                </div>
              ))}
            </div>
          </div>
        )}

        {question.references && question.references.length > 0 && (
          <div>
            <h3 className="text-base font-semibold text-slate-900 mb-2">References</h3>
            <ul className="space-y-1">
              {question.references.map((ref) => (
                <li key={ref.id}>
                  <a
                    href={ref.source_url}
                    target="_blank"
                    rel="noreferrer"
                    className="inline-flex items-center gap-1.5 text-sm text-blue-600 hover:underline"
                  >
                    {ref.title}
                    <ExternalLink className="h-3.5 w-3.5" />
                  </a>
                </li>
              ))}
            </ul>
          </div>
        )}

        {question.tags && question.tags.length > 0 && (
          <div className="flex flex-wrap gap-2 pt-2 border-t border-slate-200">
            {question.tags.map((tag) => (
              <span
                key={tag.id}
                className="px-2 py-0.5 rounded bg-slate-100 text-slate-600 text-xs font-medium"
              >
                #{tag.name}
              </span>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
