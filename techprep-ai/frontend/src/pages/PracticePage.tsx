import React, { useMemo, useState } from 'react';
import { useAllQuestions, useQuestionOptions } from '../hooks/useApi';
import { CheckCircle2, Eye, Loader2, RotateCcw } from 'lucide-react';
import { Link } from 'react-router-dom';

export default function PracticePage() {
  const [selectedTechnology, setSelectedTechnology] = useState<string>('');
  const [selectedDifficulty, setSelectedDifficulty] = useState<string>('');
  const [selectedType, setSelectedType] = useState<string>('');
  const [limit, setLimit] = useState<number>(10);

  const [currentIndex, setCurrentIndex] = useState(0);
  const [showAnswer, setShowAnswer] = useState(false);
  const [score, setScore] = useState(0);
  const [answeredCount, setAnsweredCount] = useState(0);
  const [sessionCompleted, setSessionCompleted] = useState(false);

  const { data: options } = useQuestionOptions();
  const { data, isLoading } = useAllQuestions({
    technology_id: selectedTechnology || undefined,
    difficulty: selectedDifficulty || undefined,
    question_type: selectedType || undefined,
  });

  const sessionQuestions = useMemo(
    () => (data?.questions || []).slice(0, limit),
    [data, limit]
  );

  const currentQuestion = sessionQuestions[currentIndex];

  const resetSession = () => {
    setCurrentIndex(0);
    setShowAnswer(false);
    setScore(0);
    setAnsweredCount(0);
    setSessionCompleted(false);
  };

  const handleGrade = (knewIt: boolean) => {
    if (knewIt) setScore((prev) => prev + 1);
    setAnsweredCount((prev) => prev + 1);
    setShowAnswer(false);
    if (currentIndex < sessionQuestions.length - 1) {
      setCurrentIndex((prev) => prev + 1);
    } else {
      setSessionCompleted(true);
    }
  };

  const progressPct =
    sessionQuestions.length > 0
      ? Math.round(((currentIndex + (sessionCompleted ? 1 : 0)) / sessionQuestions.length) * 100)
      : 0;

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Practice Session</h1>
        <p className="text-slate-600 text-sm mt-1">
          Practice real interview questions loaded from PostgreSQL.
        </p>
      </div>

      {/* Filters loaded from DB */}
      <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div>
            <label className="block text-xs font-medium text-slate-600 mb-1">Technology</label>
            <select
              value={selectedTechnology}
              onChange={(e) => {
                setSelectedTechnology(e.target.value);
                resetSession();
              }}
              className="w-full px-3 py-2 border border-slate-300 rounded-lg bg-white text-sm"
            >
              <option value="">All Technologies</option>
              {(options?.technologies || []).map((tech) => (
                <option key={tech.id} value={tech.id}>
                  {tech.name}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-xs font-medium text-slate-600 mb-1">Difficulty</label>
            <select
              value={selectedDifficulty}
              onChange={(e) => {
                setSelectedDifficulty(e.target.value);
                resetSession();
              }}
              className="w-full px-3 py-2 border border-slate-300 rounded-lg bg-white text-sm"
            >
              <option value="">All Difficulties</option>
              {(options?.difficulties || []).map((opt) => (
                <option key={opt.value} value={opt.value}>
                  {opt.label}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-xs font-medium text-slate-600 mb-1">Question Type</label>
            <select
              value={selectedType}
              onChange={(e) => {
                setSelectedType(e.target.value);
                resetSession();
              }}
              className="w-full px-3 py-2 border border-slate-300 rounded-lg bg-white text-sm"
            >
              <option value="">All Types</option>
              {(options?.question_types || []).map((opt) => (
                <option key={opt.value} value={opt.value}>
                  {opt.label}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-xs font-medium text-slate-600 mb-1">Session Length</label>
            <select
              value={limit}
              onChange={(e) => {
                setLimit(Number(e.target.value));
                resetSession();
              }}
              className="w-full px-3 py-2 border border-slate-300 rounded-lg bg-white text-sm"
            >
              <option value={5}>5 questions</option>
              <option value={10}>10 questions</option>
              <option value={20}>20 questions</option>
              <option value={50}>50 questions</option>
            </select>
          </div>
        </div>
      </div>

      {isLoading ? (
        <div className="flex justify-center py-12">
          <Loader2 className="h-8 w-8 animate-spin text-blue-600" />
        </div>
      ) : sessionQuestions.length === 0 ? (
        <div className="bg-white rounded-xl border border-slate-200 p-10 text-center">
          <p className="text-slate-600 text-sm mb-3">
            No questions match your selected filters.
          </p>
          <button
            type="button"
            onClick={() => {
              setSelectedTechnology('');
              setSelectedDifficulty('');
              setSelectedType('');
              resetSession();
            }}
            className="px-4 py-2 rounded-lg border border-slate-300 text-sm font-medium text-slate-700 hover:bg-slate-50"
          >
            Reset Filters
          </button>
        </div>
      ) : sessionCompleted ? (
        <div className="bg-white rounded-xl border border-slate-200 p-8 shadow-sm text-center space-y-4">
          <CheckCircle2 className="h-12 w-12 text-green-500 mx-auto" />
          <h2 className="text-2xl font-bold text-slate-900">Session Complete!</h2>
          <p className="text-slate-600">
            You knew <span className="font-semibold">{score}</span> out of{' '}
            <span className="font-semibold">{answeredCount}</span> questions (
            {answeredCount > 0 ? Math.round((score / answeredCount) * 100) : 0}%).
          </p>
          <button
            type="button"
            onClick={resetSession}
            className="inline-flex items-center gap-2 px-5 py-2 rounded-lg bg-blue-600 text-white font-medium hover:bg-blue-700"
          >
            <RotateCcw className="h-4 w-4" />
            Practice Again
          </button>
        </div>
      ) : (
        <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm space-y-5">
          <div className="flex items-center justify-between text-xs text-slate-500">
            <span>
              Question {currentIndex + 1} of {sessionQuestions.length}
            </span>
            <span className="capitalize">
              {currentQuestion.technology_name} · {currentQuestion.difficulty}
            </span>
          </div>

          <div className="bg-slate-100 rounded-full h-2 overflow-hidden">
            <div
              className="bg-blue-600 h-2 transition-all duration-300"
              style={{ width: `${progressPct}%` }}
            />
          </div>

          <h2 className="text-xl font-semibold text-slate-900">{currentQuestion.question}</h2>

          {!showAnswer ? (
            <button
              type="button"
              onClick={() => setShowAnswer(true)}
              className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-slate-900 text-white text-sm font-medium hover:bg-slate-800"
            >
              <Eye className="h-4 w-4" />
              Reveal Answer
            </button>
          ) : (
            <div className="space-y-4">
              <div className="p-4 rounded-lg bg-blue-50 border border-blue-200 text-slate-800 space-y-2">
                {currentQuestion.short_answer && (
                  <p className="font-medium">{currentQuestion.short_answer}</p>
                )}
                {currentQuestion.detailed_answer && (
                  <p className="text-sm text-slate-700 whitespace-pre-line">
                    {currentQuestion.detailed_answer}
                  </p>
                )}
                <Link
                  to={`/questions/${currentQuestion.id}`}
                  className="inline-block text-xs font-medium text-blue-700 hover:underline pt-1"
                >
                  Open full question details →
                </Link>
              </div>

              <div className="flex flex-wrap gap-3">
                <button
                  type="button"
                  onClick={() => handleGrade(false)}
                  className="flex-1 py-2.5 px-4 rounded-lg border border-amber-300 bg-amber-50 text-amber-800 font-medium hover:bg-amber-100 text-sm"
                >
                  Needs Revision
                </button>
                <button
                  type="button"
                  onClick={() => handleGrade(true)}
                  className="flex-1 py-2.5 px-4 rounded-lg border border-green-300 bg-green-50 text-green-800 font-medium hover:bg-green-100 text-sm"
                >
                  Got It!
                </button>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
