import React, { useState } from 'react';
import { useAuth } from '../hooks/useApi';
import { Loader2, Database, Code, BarChart3, CheckCircle, Clock, MessageCircle } from 'lucide-react';
import { Link } from 'react-router-dom';

export default function PracticePage() {
  const { user } = useAuth();
  const [selectedTechnology, setSelectedTechnology] = useState<string | null>(null);
  const [selectedDifficulty, setSelectedDifficulty] = useState<'beginner' | 'intermediate' | 'advanced' | 'expert'>('beginner');
  const [sessionType, setSessionType] = useState<'revise' | 'test' | 'random'>('revise');
  const [questions, setQuestions] = useState<any[]>([]);
  const [currentQuestionIndex, setCurrentQuestionIndex] = useState(0);
  const [score, setScore] = useState(0);
  const [total, setTotal] = useState(0);
  const [answeredCount, setAnsweredCount] = useState(0);
  const [sessionCompleted, setSessionCompleted] = useState(false);

  // Mock questions for demonstration - in production, these would come from API
  const mockQuestions = [
    { id: 1, question: 'Explain the difference between == and === in JavaScript', type: 'theoretical', difficulty: 'beginner' },
    { id: 2, question: 'Write a function to reverse a string', type: 'coding', difficulty: 'beginner' },
    { id: 3, question: 'Explain the event loop in Node.js', type: 'theoretical', difficulty: 'intermediate' },
    { id: 4, question: 'Write a binary search algorithm', type: 'coding', difficulty: 'intermediate' },
    { id: 5, question: 'Design a URL shortener service', type: 'system-design', difficulty: 'advanced' },
  ];

  // Filter questions based on selection
  const filteredQuestions = mockQuestions.filter(q => {
    const techMatch = !selectedTechnology || q.technology === selectedTechnology;
    const difficultyMatch = q.difficulty === selectedDifficulty;
    return techMatch && difficultyMatch;
  });

  const handleAnswer = (isCorrect: boolean) => {
    setScore(prev => isCorrect ? prev + 1 : prev);
    setAnsweredCount(prev => prev + 1);
    
    if (currentQuestionIndex < filteredQuestions.length - 1) {
      setCurrentQuestionIndex(prev => prev + 1);
    } else {
      setSessionCompleted(true);
    }
  };

  const resetSession = () => {
    setCurrentQuestionIndex(0);
    setScore(0);
    setAnsweredCount(0);
    setSessionCompleted(false);
  };

  if (sessionCompleted) {
    return (
      <div className="min-h-screen bg-gray-100 p-4 flex items-center justify-center">
        <div className="bg-white rounded-lg border border-slate-200 p-8 shadow-xl text-center max-w-md">
          <CheckCircle className="h-12 w-12 text-green-500 mb-4" />
          <h2 className="text-2xl font-bold text-slate-900 mb-2">
            Practice Session Complete!
          </h2>
          <p className="text-slate-600 mb-6">
            You scored {score} out of {answeredCount}
          </p>
          <button
            onClick={resetSession}
            className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-blue-600 text-white font-medium hover:bg-blue-700 transition-colors"
          >
            <Loader2 className="h-4 w-4 animate-spin" />
            Start New Session
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-b from-slate-50 to-slate-100 p-4">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="mb-6">
          <h1 className="text-2xl font-bold text-slate-900">
            Practice Session
          </h1>
          <p className="text-slate-600 mt-1">
            Prepare with targeted interview questions
          </p>
        </div>

        {/* Setup Panel */}
        <div className="bg-white rounded-lg border border-slate-200 p-6 shadow-sm mb-6">
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            {/* Technology Selector */}
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-2">
                Technology
              </label>
              <div className="w-full rounded-lg border border-slate-300 focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                <select
                  onChange={(e) => setSelectedTechnology(e.target.value)}
                  className="block w-full px-4 py-2 rounded-lg"
                >
                  <option value="">All Technologies</option>
                  <option value="python-engineer">Python Engineer</option>
                  <option value="ai-engineer">AI Engineer</option>
                  <option value="generative-ai-engineer">Generative AI Engineer</option>
                  <option value="rag-engineer">RAG Engineer</option>
                  <option value="langchain">LangChain</option>
                  <option value="langgraph">LangGraph</option>
                </select>
              </div>
            </div>

            {/* Difficulty Selector */}
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-2">
                Difficulty
              </label>
              <div className="w-full rounded-lg border border-slate-300 focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                <select
                  onChange={(e) => setSelectedDifficulty(e.target.value)}
                  className="block w-full px-4 py-2 rounded-lg"
                >
                  <option value="beginner">Beginner</option>
                  <option value="intermediate">Intermediate</option>
                  <option value="advanced">Advanced</option>
                  <option value="expert">Expert</option>
                </select>
              </div>
            </div>

            {/* Session Type */}
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-2">
                Mode
              </label>
              <div className="w-full rounded-lg border border-slate-300 focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                <select
                  onChange={(e) => setSessionType(e.target.value)}
                  className="block w-full px-4 py-2 rounded-lg"
                >
                  <option value="revise">Revise Mode</option>
                  <option value="test">Test Mode</option>
                  <option value="random">Random Mode</option>
                </select>
              </div>
            </div>

            {/* Question Count */}
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-2">
                Questions
              </label>
              <div className="w-full rounded-lg border border-slate-300 focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                <select
                  onChange={(e) => setTotal(parseInt(e.target.value))}
                  className="block w-full px-4 py-2 rounded-lg"
                >
                  <option value={5}>5 questions</option>
                  <option value={10}>10 questions</option>
                  <option value={20}>20 questions</option>
                  <option value={50}>50 questions</option>
                </select>
              </div>
            </div>
          </div>
        </div>

        {/* Question Display */}
        {!sessionCompleted && filteredQuestions.length > 0 ? (
          <div className="bg-white rounded-lg border border-slate-200 p-6 shadow-sm mb-6">
            <div className="mb-4">
              <h2 className="text-xl font-bold text-slate-900">
                Question {currentQuestionIndex + 1} of {filteredQuestions.length}
              </h2>
              <p className="text-slate-500 mt-1">
                {filteredQuestions[currentQuestionIndex]?.question || 'Loading question...'}
              </p>
            </div>

            {/* Progress Bar */}
            <div className="mb-4">
              <div className="bg-slate-100 rounded-full h-2">
                <div
                  className={`bg-blue-600 rounded-full h-2 transition-width w-${(currentQuestionIndex + 1) / filteredQuestions.length * 100}%`}
                />
              </div>
              <p className="text-xs text-slate-500 mt-1">
                Progress: {Math.round(((currentQuestionIndex + 1) / filteredQuestions.length) * 100)}%
              </p>
            </div>

            {/* Answer Options (mock) */}
            <div className="space-y-3">
              {[1, 2, 3, 4].map((option, idx) => (
                <button
                  key={option}
                  className={`w-full py-3 rounded-lg border-2 ${
                    option === 1 ? 'border-blue-500' : 'border-slate-300'
                  } hover:bg-blue-50 hover:border-blue-500 transition-colors ${
                    option === 1 && answeredCount > 0 ? 'bg-blue-50 text-blue-600 font-medium' : ''
                  }`}
                  onClick={() => handleAnswer(option === 1)
                  }
                >
                  <span className="font-medium">
                    Option {option}
                  </span>
                  <p className="text-sm text-slate-500">
                    {option === 1 ? 'This looks correct' : 'Think about it more'}
                  </p>
                </button>
              ))}
            </div>
          </div>
        ) : (
          <div className="bg-white rounded-lg border border-slate-200 p-6 text-center">
            {sessionCompleted ? (
              <div>
                <CheckCircle className="h-12 w-12 text-green-500 mb-4" />
                <h2 className="text-2xl font-bold text-slate-900 mb-2">
                  Session Complete!
                </h2>
                <p className="text-slate-600 mb-4">
                  You answered {answeredCount} out of {total} questions correctly
                </p>
                <p className="text-slate-500">
                  Score: {Math.round((score / answeredCount) * 100)}%
                </p>
                <button
                  onClick={resetSession}
                  className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-blue-600 text-white font-medium hover:bg-blue-700 transition-colors mt-4"
                >
                  <Loader2 className="h-4 w-4 animate-spin" />
                  Start New Session
                </button>
              </div>
            ) : (
              <p className="text-slate-500">
                No questions match your filters. Adjust the technology or difficulty selection.
              </p>
            )}
          </div>
        )}

        {/* Quick links */}
        <div className="mt-8 grid grid-cols-1 md:grid-cols-3 gap-3">
          <Link
            to="/coding"
            className="col-span-1 flex-col items-center gap-2 px-4 py-3 rounded-lg bg-slate-50 hover:bg-slate-100 transition-colors"
          >
            <Loader2 className="h-6 w-6 mb-2" />
            <span className="text-sm text-slate-600">Start New</span>
          </Link>
          <Link
            to="/scenarios"
            className="col-span-1 flex-col items-center gap-2 px-4 py-3 rounded-lg bg-slate-50 hover:bg-slate-100 transition-colors"
          >
            <MessageCircle className="h-6 w-6 mb-2" />
            <span className="text-sm text-slate-600">Scenario Qs</span>
          </Link>
          <Link
            to="/system-design"
            className="col-span-1 flex-col items-center gap-2 px-4 py-3 rounded-lg bg-slate-50 hover:bg-slate-100 transition-colors"
          >
            <Database className="h-6 w-6 mb-2" />
            <span className="text-sm text-slate-600">System Design</span>
          </Link>
        </div>
      </div>
    </div>
  );
}