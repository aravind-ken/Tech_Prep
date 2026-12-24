import React from 'react';
import { useAuth } from '../hooks/useApi';
import { Loader2, Database, Code, BarChart3, Settings, MessageCircle } from 'lucide-react';
import { Link } from 'react-router-dom';

export default function SystemDesignPage() {
  const { user } = useAuth();

  return (
    <div className="min-h-screen bg-gradient-to-b from-slate-50 to-slate-100 p-4">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div>
          <h1 className="text-2xl font-bold text-slate-900">
            System Design
          </h1>
          <p className="text-slate-600 mt-1">
            Prepare for system design interview questions
          </p>
        </div>

        {/* Categories/Topics */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
          <div className="bg-white rounded-lg border border-slate-200 p-6 hover:shadow-sm transition-shadow">
            <div className="h-12 w-12 rounded-lg bg-blue-100 flex items-center justify-center mb-4">
              <Database className="h-6 w-6 text-blue-500" />
            </div>
            <h3 className="text-lg font-medium text-slate-900">Design Scalable Systems</h3>
            <p className="text-slate-500 mt-2">Design systems that handle growth</p>
            <Link
              to="/system-design/scalability"
              className="mt-3 inline-flex items-center gap-2 px-3 py-1 rounded-lg bg-blue-50 text-blue-600 text-sm hover:bg-blue-100 transition-colors"
            >
              View →
            </Link>
          </div>
          <div className="bg-white rounded-lg border border-slate-200 p-6 hover:shadow-sm transition-shadow">
            <div className="h-12 w-12 rounded-lg bg-purple-100 flex items-center justify-center mb-4">
              <Code className="h-6 w-6 text-purple-500" />
            </div>
            <h3 className="text-lg font-medium text-slate-900">API Architecture</h3>
            <p className="text-slate-500 mt-2">Design robust APIs</p>
            <Link
              to="/system-design/api-architecture"
              className="mt-3 inline-flex items-center gap-2 px-3 py-1 rounded-lg bg-purple-50 text-purple-600 text-sm hover:bg-purple-100 transition-colors"
            >
              View →
            </Link>
          </div>
          <div className="bg-white rounded-lg border border-slate-200 p-6 hover:shadow-sm transition-shadow">
            <div className="h-12 w-12 rounded-lg bg-green-100 flex items-center justify-center mb-4">
              <MessageCircle className="h-6 w-6 text-green-500" />
            </div>
            <h3 className="text-lg font-medium text-slate-900">Data Modeling</h3>
            <p className="text-slate-500 mt-2">Design data structures</p>
            <Link
              to="/system-design/data-modeling"
              className="mt-3 inline-flex items-center gap-2 px-3 py-1 rounded-lg bg-green-50 text-green-600 text-sm hover:bg-green-100 transition-colors"
            >
              View →
            </Link>
          </div>
        </div>

        {/* No system design messages */}
        <div className="bg-white rounded-lg border border-slate-200 p-8 text-center">
          <Loader2 className="h-12 w-12 text-slate-300 mx-auto mb-4 animate-spin" />
          <h3 className="text-lg font-medium text-slate-900 mb-2">
            No system design content yet
          </h3>
          <p className="text-slate-500 mb-4">
            Start by creating system design questions through the question management system
          </p>
          <Link
            to="/questions/create"
            className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-blue-600 text-white font-medium hover:bg-blue-700 transition-colors"
          >
            <Plus className="h-4 w-4" />
            Create Question
          </Link>
        </div>
      </div>
    </div>
  );
}