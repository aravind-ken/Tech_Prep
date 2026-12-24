import React from 'react';
import { useAuth } from '../hooks/useApi';
import { Loader2, Database, Code, BarChart3, MessageCircle, Clock } from 'lucide-react';
import { Link } from 'react-router-dom';

export default function CodingPage() {
  const { user } = useAuth();

  return (
    <div className="min-h-screen bg-gradient-to-b from-slate-50 to-slate-100 p-4">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div>
          <h1 className="text-2xl font-bold text-slate-900">
            Coding Practice
          </h1>
          <p className="text-slate-600 mt-1">
            Practice coding interview questions
          </p>
        </div>

        {/* Quick stats */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
          <div className="bg-white rounded-lg border border-slate-200 p-6">
            <div className="flex items-center gap-3">
              <Database className="h-6 w-6 text-blue-500" />
              <div>
                <p className="text-sm text-slate-500">Technologies</p>
                <p className="text-lg font-semibold text-slate-900">6</p>
              </div>
            </div>
          </div>
          <div className="bg-white rounded-lg border border-slate-200 p-6">
            <div className="flex items-center gap-3">
              <Code className="h-6 w-6 text-blue-500" />
              <div>
                <p className="text-sm text-slate-500">Questions</p>
                <p className="text-lg font-semibold text-slate-900">200+</p>
              </div>
            </div>
          </div>
          <div className="bg-white rounded-lg border border-slate-200 p-6">
            <div className="flex items-center gap-3">
              <Clock className="h-6 w-6 text-blue-500" />
              <div>
                <p className="text-sm text-slate-500">Sessions</p>
                <p className="text-lg font-semibold text-slate-900">0 today</p>
              </div>
            </div>
          </div>
        </div>

        {/* Recently practiced */}
        <div>
          <h2 className="text-xl font-semibold text-slate-900 mb-4">Recent Practice Sessions</h2>
          <div className="bg-white rounded-lg border border-slate-200 p-6">
            <p className="text-slate-600">
              No practice sessions yet. Start by selecting a technology and question below.
            </p>
            <Link
              to="/technologies/python-engineer"
              className="mt-4 inline-block text-blue-600 hover:text-blue-700 font-medium"
            >
              Select a technology →
            </Link>
          </div>
        </div>

        {/* Quick action buttons */}
        <div className="mt-8 grid grid-cols-1 md:grid-cols-3 gap-3">
          <Link
            to="/scenarios"
            className="col-span-1 flex-col items-center gap-2 px-4 py-3 rounded-lg bg-slate-50 hover:bg-slate-100 transition-colors"
          >
            <Code className="h-6 w-6 text-blue-500 mb-2" />
            <span className="text-sm text-slate-600">Coding Questions</span>
          </Link>
          <Link
            to="/scenarios"
            className="col-span-1 flex-col items-center gap-2 px-4 py-3 rounded-lg bg-slate-50 hover:bg-slate-100 transition-colors"
          >
            <MessageCircle className="h-6 w-6 text-purple-500 mb-2" />
            <span className="text-sm text-slate-600">Scenario Questions</span>
          </Link>
          <Link
            to="/system-design"
            className="col-span-1 flex-col items-center gap-2 px-4 py-3 rounded-lg bg-slate-50 hover:bg-slate-100 transition-colors"
          >
            <Database className="h-6 w-6 teal-500 mb-2" />
            <span className="text-sm text-slate-600">System Design</span>
          </Link>
        </div>
      </div>
    </div>
  );
}