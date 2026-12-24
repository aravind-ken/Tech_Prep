import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import { Bell, Menu, Search, Settings, User as UserIcon } from 'lucide-react';
import { cn } from '../utils/cn';

interface NavbarProps {
  user?: any;
}

export default function Navbar({ user }: NavbarProps) {
  const location = useLocation();

  // Only show on dashboard pages (not on full-width pages)
  const showNavbar = !location.pathname.startsWith('/technologies/') || 
                     location.pathname === '/technologies' ||
                     location.pathname === '/questions' ||
                     location.pathname === '/coding' ||
                     location.pathname === '/scenarios' ||
                     location.pathname === '/system-design' ||
                     location.pathname === '/practice' ||
                     location.pathname === '/profile';

  if (!showNavbar) return null;

  return (
    <header className="sticky top-0 z-40 bg-white border-b border-slate-200 px-4 py-3 md:px-6">
      <div className="flex items-center justify-between">
        {/* Left side */}
        <div className="flex items-center gap-4">
          {/* Mobile menu button */}
          <button
            className="md:hidden p-2 rounded-lg hover:bg-slate-100"
            aria-label="Toggle menu"
          >
            <Menu className="h-5 w-5" />
          </button>

          {/* Page title */}
          <h2 className="text-lg font-semibold text-slate-900">
            {getPageTitle(location.pathname)}
          </h2>
        </div>

        {/* Right side */}
        <div className="flex items-center gap-4">
          {/* Search */}
          <button
            className="p-2 rounded-lg hover:bg-slate-100"
            aria-label="Search"
          >
            <Search className="h-5 w-5 text-slate-500" />
          </button>

          {/* Notifications */}
          <button
            className="p-2 rounded-lg hover:bg-slate-100"
            aria-label="Notifications"
          >
            <Bell className="h-5 w-5 text-slate-500" />
          </button>

          {/* User menu */}
          <div className="hidden md:flex items-center gap-3">
            <Link
              to="/profile"
              className="p-2 rounded-lg hover:bg-slate-100"
              aria-label="Profile"
            >
              <UserIcon className="h-5 w-5 text-slate-500" />
            </Link>

            <Link
              to="/settings"
              className="p-2 rounded-lg hover:bg-slate-100"
              aria-label="Settings"
            >
              <Settings className="h-5 w-5 text-slate-500" />
            </Link>
          </div>
        </div>
      </div>
    </header>
  );
}

function getPageTitle(path: string): string {
  if (path === '/dashboard' || path === '') return 'Dashboard';
  if (path === '/technologies') return 'Technologies';
  if (path === '/questions') return 'Questions';
  if (path.startsWith('/technologies/')) return 'Technology';
  if (path.startsWith('/questions/')) return 'Question';
  if (path === '/coding') return 'Coding Practice';
  if (path === '/scenarios') return 'Scenario Questions';
  if (path === '/system-design') return 'System Design';
  if (path === '/practice') return 'Practice';
  if (path === '/profile') return 'Profile';
  if (path.startsWith('/technologies/') && path.includes('/edit')) return 'Edit Technology';
  if (path.startsWith('/questions/') && path.includes('/edit')) return 'Edit Question';
  if (path.includes('/create')) return 'Create';
  return 'TechPrep AI';
}