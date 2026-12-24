import React from 'react';
import { useParams, Link } from 'react-router-dom';
import { useQuestion } from '../hooks/useApi';
import { Loader2, ArrowLeft, Bookmark, Brain, Code, AlertTriangle } from 'lucide-react';

export default function QuestionDetailPage() {
  const { id } = useParams<{ id: string }>();
  const { data: question, isLoading, error } = useQuestion(id!);

  if (isLoading) {
    return (
      <div className="flex justify-center items-center min-h-[400px]">
        <Loader2 className="h-8 w-8 animate-spin" />
      </div>
    );
  }

  if (error || !question) {
    return (
      <div className="flex justify-center items-center min-h-[400px] text-red-600">
        <AlertTriangle className="mr-2" />
        Failed to load question.
      </div>
    );
  }

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      {/* Header */}
      <div className="flex items-center gap-4">
        <Link to="/questions" className="text-slate-500 hover:text-slate-900">
          <ArrowLeft className="h-6 w-6" />
        </Link>
        <h1 className="text-2xl font-bold text-slate-900 flex-1">
          {question.question}
        </h1>
        <button className="text-slate-500 hover:text-blue-600 transition-colors">
          <Bookmark className="h-6 w-6" />
        </button>
      </div>

      {/* Metadata */}
      <div className="flex items-center gap-4 text-sm text-slate-600">
        <span className="px-2 py-1 bg-slate-100 rounded-lg capitalize">
          {question.difficulty}
        </span>
        <span className="px-2 py-1 bg-slate-100 rounded-lg capitalize">
          {question.question_type}
        </span>
        <span>Topic: {question.topic_name}</span>
      </div>

      {/* Content */}
      <div className="bg-white border border-slate-200 rounded-lg p-6 space-y-6">
        {question.short_answer && (
          <div>
            <h3 className="text-lg font-semibold text-slate-900 mb-2">Short Answer</h3>
            <p className="text-slate-700">{question.short_answer}</p>
          </div>
        )}

        {question.detailed_answer && (
          <div>
            <h3 className="text-lg font-semibold text-slate-900 mb-2">Detailed Answer</h3>
            <div className="prose prose-slate max-w-none text-slate-700">
              {question.detailed_answer}
            </div>
          </div>
        )}

        {question.practical_example && (
          <div className="bg-slate-50 p-4 rounded-lg border">
            <h3 className="text-lg font-semibold text-slate-900 mb-2 flex items-center gap-2">
              <Code className="h-5 w-5" />
              Practical Example
            </h3>
            <pre className="text-sm font-mono p-4 bg-slate-900 text-slate-100 rounded-lg overflow-x-auto">
              <code>{question.practical_example}</code>
            </pre>
          </div>
        )}
      </div>
      
      {/* Edit Link */}
      <div className="flex justify-end">
        <Link 
          to={`/questions/${id}/edit`}
          className="text-blue-600 hover:text-blue-700 font-medium"
        >
          Edit Question
        </Link>
      </div>
    </div>
  );
}