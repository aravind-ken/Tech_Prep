import React from 'react';
import { useAuth, useMyBookmarks } from '../hooks/useApi';
import { Link } from 'react-router-dom';
import { Bookmark, Calendar, Shield } from 'lucide-react';

export default function ProfilePage() {
  const { user } = useAuth();
  const { data: bookmarksData } = useMyBookmarks();
  const bookmarkCount = bookmarksData?.total ?? 0;

  return (
    <div className="max-w-4xl space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Profile</h1>
        <p className="text-slate-600 text-sm mt-1">Manage your account and review activity.</p>
      </div>

      <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
        <div className="flex flex-wrap items-center gap-6">
          <div className="w-20 h-20 rounded-full bg-blue-100 flex items-center justify-center shrink-0">
            <span className="text-2xl font-bold text-blue-600">
              {user?.username?.[0]?.toUpperCase() || 'U'}
            </span>
          </div>

          <div className="flex-1 min-w-0">
            <h2 className="text-xl font-semibold text-slate-900">
              {user?.full_name || user?.username || 'User'}
            </h2>
            <p className="text-slate-600 text-sm">{user?.email}</p>

            <div className="mt-3 flex flex-wrap items-center gap-4 text-xs text-slate-500">
              <span className="flex items-center gap-1.5 capitalize">
                <Shield className="h-4 w-4" />
                Role: {user?.role || 'learner'}
              </span>
              <span className="flex items-center gap-1.5">
                <Bookmark className="h-4 w-4" />
                {bookmarkCount} bookmarked question{bookmarkCount === 1 ? '' : 's'}
              </span>
              <span className="flex items-center gap-1.5">
                <Calendar className="h-4 w-4" />
                Status: {user?.is_active !== false ? 'Active' : 'Inactive'}
              </span>
            </div>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Link
          to="/practice"
          className="bg-white rounded-xl border border-slate-200 p-5 hover:shadow-sm transition-shadow"
        >
          <h3 className="font-semibold text-slate-900">Practice Mode</h3>
          <p className="text-sm text-slate-500 mt-1">Start practicing interview questions.</p>
        </Link>

        <Link
          to="/technologies"
          className="bg-white rounded-xl border border-slate-200 p-5 hover:shadow-sm transition-shadow"
        >
          <h3 className="font-semibold text-slate-900">Browse Technologies</h3>
          <p className="text-sm text-slate-500 mt-1">Explore technical domains and topics.</p>
        </Link>

        <Link
          to="/questions"
          className="bg-white rounded-xl border border-slate-200 p-5 hover:shadow-sm transition-shadow"
        >
          <h3 className="font-semibold text-slate-900">Question Bank</h3>
          <p className="text-sm text-slate-500 mt-1">Browse, filter, and edit questions.</p>
        </Link>
      </div>
    </div>
  );
}
