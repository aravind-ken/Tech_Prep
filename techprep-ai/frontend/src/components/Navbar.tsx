import React from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { Menu, Plus, Search, User as UserIcon } from 'lucide-react';

interface NavbarProps {
  user?: any;
  onMenuClick?: () => void;
}

export default function Navbar({ user, onMenuClick }: NavbarProps) {
  const location = useLocation();
  const navigate = useNavigate();

  return (
    <header className="sticky top-0 z-30 bg-white border-b border-slate-200 px-4 py-3 md:px-6">
      <div className="flex items-center justify-between gap-4">
        <div className="flex items-center gap-3 min-w-0">
          <button
            type="button"
            onClick={onMenuClick}
            className="md:hidden p-2 rounded-lg hover:bg-slate-100"
            aria-label="Toggle menu"
          >
            <Menu className="h-5 w-5" />
          </button>

          <h2 className="text-lg font-semibold text-slate-900 truncate">
            {getPageTitle(location.pathname)}
          </h2>
        </div>

        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={() => navigate('/questions')}
            className="p-2 rounded-lg hover:bg-slate-100 text-slate-600"
            aria-label="Search questions"
            title="Search questions"
          >
            <Search className="h-5 w-5" />
          </button>

          {user?.role === 'admin' && (
            <Link
              to="/questions/create"
              className="hidden sm:inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-blue-600 text-white text-sm font-medium hover:bg-blue-700 transition-colors"
            >
              <Plus className="h-4 w-4" />
              New Question
            </Link>
          )}

          <Link
            to="/profile"
            className="flex items-center gap-2 p-1.5 pr-2.5 rounded-lg hover:bg-slate-100 text-slate-700"
            aria-label="Profile"
          >
            <div className="w-7 h-7 rounded-full bg-blue-100 flex items-center justify-center">
              {user?.username ? (
                <span className="text-xs font-semibold text-blue-700">
                  {user.username[0].toUpperCase()}
                </span>
              ) : (
                <UserIcon className="h-4 w-4 text-blue-600" />
              )}
            </div>
            <span className="hidden md:inline text-sm font-medium">
              {user?.username || 'Profile'}
            </span>
          </Link>
        </div>
      </div>
    </header>
  );
}

function getPageTitle(path: string): string {
  if (path === '/dashboard' || path === '/') return 'Dashboard';
  if (path === '/technologies/create') return 'Create Technology';
  if (path.startsWith('/technologies/') && path.endsWith('/edit')) return 'Edit Technology';
  if (path.startsWith('/technologies/')) return 'Technology Details';
  if (path === '/technologies') return 'Technologies';
  if (path === '/questions/create') return 'Create Question';
  if (path.startsWith('/questions/') && path.endsWith('/edit')) return 'Edit Question';
  if (path.startsWith('/questions/')) return 'Question Details';
  if (path === '/questions') return 'All Questions';
  if (path === '/coding') return 'Coding Practice';
  if (path === '/scenarios') return 'Scenario Questions';
  if (path === '/system-design') return 'System Design';
  if (path === '/practice') return 'Practice Session';
  if (path === '/profile') return 'Profile';
  return 'TechPrep AI';
}
