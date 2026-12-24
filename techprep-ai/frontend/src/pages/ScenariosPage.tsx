import React from 'react';
import { useAuth } from '../hooks/useApi';
import { Loader2, MessageCircle, Clock, Shield, Search } from 'lucide-react';
import { Link } from 'react-router-dom';

export default function ScenariosPage() {
  const { user } = useAuth();

  return (
    <div className="min-h-screen bg-gradient-to-b from-slate-50 to-slate-100 p-4">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div>
          <h1 className="text-2xl font-bold text-slate-900">
            Scenario-Based Questions
          </h1>
          <p className="text-slate-600 mt-1">
            Practice situational and scenario-based interview questions
          </p>
        </div>

        {/* Stats */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
          <div className="bg-white rounded-lg border border-slate-200 p-4">
            <div className="flex items-center gap-2">
              <MessageCircle className="h-5 w-5 teal-500" />
              <div>
                <p className="text-xs text-slate-500">Scenario Questions</p>
                <p className="text-sm font-medium text-slate-900">45+</p>
              </div>
            </div>
          </div>
          <div className="bg-white rounded-lg border border-slate-200 p-4">
            <div className="flex items-center gap-2">
              <Shield className="h-5 w-5 blue-500" />
              <div>
                <p className="text-xs text-slate-500">Safety Principles</p>
                <p className="text-sm font-medium text-slate-900">12</p>
              </div>
            </div>
          </div>
          <div className="bg-white rounded-lg border border-slate-200 p-4">
            <div className="flex items-center gap-2">
              <Clock className="h-5 w-5 orange-500" />
              <div>
                <p className="text-xs text-slate-500">Average Time</p>
                <p className="text-sm font-medium text-slate-900">15 min</p>
              </div>
            </div>
          </div>
          <div className="bg-white rounded-lg border border-slate-200 p-4">
            <div className="flex items-center gap-2">
              <Search className="h-5 w-5 violet-500" />
              <div>
                <p className="text-xs text-slate-500">Filter</p>
                <p className="text-sm font-medium text-slate-900">By difficulty</p>
              </div>
            </div>
          </div>
        </div>

        {/* No scenarios message */}
        <div className="bg-white rounded-lg border border-slate-200 p-8 text-center">
          <Loader2 className="h-12 w-12 text-slate-300 mx-auto mb-4 animate-spin" />
          <h3 className="text-lg font-medium text-slate-900 mb-2">
            No scenario questions yet
          </h3>
          <p className="text-slate-500 mb-4">
            Create scenario questions through the question management system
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