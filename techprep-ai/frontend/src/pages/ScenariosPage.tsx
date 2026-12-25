import React, { useState } from 'react';
import { useAllQuestions, useAuth, useQuestionOptions } from '../hooks/useApi';
import { Loader2, MessageCircle, Plus } from 'lucide-react';
import { Link } from 'react-router-dom';

export default function ScenariosPage() {
  const { user } = useAuth();
  const isAdmin = user?.role === 'admin';
  const [difficulty, setDifficulty] = useState('');
  const [technologyId, setTechnologyId] = useState('');
  const { data: options } = useQuestionOptions();
  const { data, isLoading } = useAllQuestions({
    question_type: 'scenario-based',
    difficulty: difficulty || undefined,
    technology_id: technologyId || undefined,
  });

  const questions = data?.questions || [];

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Scenario-Based Questions</h1>
          <p className="text-slate-600 text-sm mt-1">
            {questions.length} scenario question{questions.length === 1 ? '' : 's'} from PostgreSQL
          </p>
        </div>
        {isAdmin && (
          <Link
            to="/questions/create"
            className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-blue-600 text-white text-sm font-medium hover:bg-blue-700"
          >
            <Plus className="h-4 w-4" />
            Create Question
          </Link>
        )}
      </div>

      <div className="flex flex-wrap gap-3">
        <select
          value={technologyId}
          onChange={(e) => setTechnologyId(e.target.value)}
          className="px-3 py-2 border border-slate-300 rounded-lg bg-white text-sm"
        >
          <option value="">All Technologies</option>
          {(options?.technologies || []).map((t) => (
            <option key={t.id} value={t.id}>{t.name}</option>
          ))}
        </select>
        <select
          value={difficulty}
          onChange={(e) => setDifficulty(e.target.value)}
          className="px-3 py-2 border border-slate-300 rounded-lg bg-white text-sm"
        >
          <option value="">All Difficulties</option>
          {(options?.difficulties || []).map((d) => (
            <option key={d.value} value={d.value}>{d.label}</option>
          ))}
        </select>
      </div>

      {isLoading ? (
        <div className="flex justify-center py-12">
          <Loader2 className="h-7 w-7 animate-spin text-blue-600" />
        </div>
      ) : questions.length === 0 ? (
        <div className="bg-white rounded-xl border border-slate-200 p-10 text-center">
          <MessageCircle className="h-10 w-10 text-slate-300 mx-auto mb-3" />
          <p className="text-slate-600 text-sm">No scenario questions match your filters.</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 gap-4">
          {questions.map((q) => (
            <Link
              key={q.id}
              to={`/questions/${q.id}`}
              className="block bg-white rounded-xl border border-slate-200 p-5 hover:shadow-sm transition-shadow"
            >
              <div className="flex items-start justify-between gap-4">
                <div>
                  <p className="text-xs font-medium text-teal-600 mb-1">
                    {q.technology_name} · {q.topic_name}
                  </p>
                  <h3 className="font-semibold text-slate-900">{q.question}</h3>
                  {q.short_answer && (
                    <p className="text-sm text-slate-600 mt-1 line-clamp-2">{q.short_answer}</p>
                  )}
                </div>
                <span className="px-2.5 py-1 rounded-full text-xs font-medium bg-teal-100 text-teal-700 capitalize shrink-0">
                  {q.difficulty}
                </span>
              </div>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}
