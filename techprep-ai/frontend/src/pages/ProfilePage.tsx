import React from 'react';
import { useAuth } from '../hooks/useApi';
import { Link } from 'react-router-dom';
import { Shield, User, Award, Calendar, Copy, Check } from 'lucide-react';

export default function ProfilePage() {
  const { user } = useAuth();

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Profile</h1>
        <p className="text-slate-600 mt-1">
          Manage your account settings and preferences
        </p>
      </div>

      {/* Profile Card */}
      <div className="bg-white rounded-lg border border-slate-200 p-6 max-w-4xl">
        <div className="flex items-start gap-6">
          {/* Avatar */}
          <div className="flex-shrink-0">
            <div className="w-24 h-24 rounded-full bg-blue-100 flex items-center justify-center">
              <span className="text-2xl font-bold text-blue-600">
                {user?.username?.[0]?.toUpperCase() || 'U'}
              </span>
            </div>
          </div>

          {/* Info */}
          <div className="flex-1">
            <h2 className="text-xl font-semibold text-slate-900">
              {user?.full_name || user?.username}
            </h2>
            <p className="text-slate-600 mt-1">{user?.email}</p>
            
            <div className="mt-4 flex items-center gap-4 text-sm text-slate-500">
              <span className="flex items-center gap-2">
                <Shield className="h-4 w-4" />
                Role: {user?.role}
              </span>
              <span className="flex items-center gap-2">
                <Calendar className="h-4 w-4" />
                Member since {user?.created_at ? new Date(user.created_at).toLocaleDateString() : 'N/A'}
              </span>
            </div>
          </div>

          {/* Edit Button */}
          <Link
            to="/settings"
            className="flex items-center gap-2 px-3 py-2 rounded-lg bg-slate-100 text-slate-700 hover:bg-slate-200 transition-colors"
          >
            Edit Profile
          </Link>
        </div>
      </div>

      {/* Quick Actions */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <Link
          to="/practice"
          className="bg-white rounded-lg border border-slate-200 p-4 hover:shadow-sm transition-shadow"
        >
          <h3 className="font-medium text-slate-900">Practice Mode</h3>
          <p className="text-sm text-slate-500 mt-1">
            Start practicing interview questions
          </p>
        </Link>

        <Link
          to="/technologies"
          className="bg-white rounded-lg border border-slate-200 p-4 hover:shadow-sm transition-shadow"
        >
          <h3 className="font-medium text-slate-900">Browse Technologies</h3>
          <p className="text-sm text-slate-500 mt-1">
            Explore all technical domains
          </p>
        </Link>

        <Link
          to="/questions"
          className="bg-white rounded-lg border border-slate-200 p-4 hover:shadow-sm transition-shadow"
        >
          <h3 className="font-medium text-slate-900">My Questions</h3>
          <p className="text-sm text-slate-500 mt-1">
            View and manage your prepared questions
          </p>
        </Link>

        <Link
          to="/bookmarks"
          className="bg-white rounded-lg border border-slate-200 p-4 hover:shadow-sm transition-shadow"
        >
          <h3 className="font-medium text-slate-900">Bookmarks</h3>
          <p className="text-sm text-slate-500 mt-1">
            Access your saved questions
          </p>
        </Link>
      </div>

      {/* Account Settings */}
      <div className="bg-white rounded-lg border border-slate-200 p-6">
        <h2 className="text-lg font-semibold text-slate-900 mb-4">Account Settings</h2>
        
        <div className="space-y-4">
          <div className="flex items-center justify-between p-4 border border-slate-200 rounded-lg">
            <div>
              <h3 className="font-medium text-slate-900">Account Status</h3>
              <p className="text-sm text-slate-500">Active learner account</p>
            </div>
            <span className="px-2 py-1 text-xs font-medium rounded-full bg-green-100 text-green-800">
              Active
            </span>
          </div>

          <div className="flex items-center justify-between p-4 border border-slate-200 rounded-lg">
            <div>
              <h3 className="font-medium text-slate-900">Two-Factor Authentication</h3>
              <p className="text-sm text-slate-500">Add an extra layer of security</p>
            </div>
            <button className="px-3 py-1 text-sm rounded-lg border border-slate-300 text-slate-600 hover:bg-slate-100">
              Enable
            </button>
          </div>

          <div className="flex items-center justify-between p-4 border border-slate-200 rounded-lg">
            <div>
              <h3 className="font-medium text-slate-900">Export Data</h3>
              <p className="text-sm text-slate-500">Download your questions and progress</p>
            </div>
            <button className="px-3 py-1 text-sm rounded-lg border border-slate-300 text-slate-600 hover:bg-slate-100">
              Export
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}