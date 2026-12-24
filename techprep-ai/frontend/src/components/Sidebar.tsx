import React from 'react';
import { NavLink, useLocation } from 'react-router-dom';
import {
  Home,
  Database,
  BookOpen,
  Code,
  List,
  BarChart3,
  Shield,
  LogOut,
  X,
  ChevronDown,
} from 'lucide-react';
import { useAuth } from '../hooks/useApi';
import { cn } from '../utils/cn';

const navigation = [
  {
    name: 'Dashboard',
    href: '/dashboard',
    icon: Home,
  },
  {
    name: 'Technologies',
    href: '/technologies',
    icon: Database,
  },
  {
    name: 'All Questions',
    href: '/questions',
    icon: List,
  },
  {
    name: 'Coding Practice',
    href: '/coding',
    icon: Code,
  },
  {
    name: 'Scenarios',
    href: '/scenarios',
    icon: Shield,
  },
  {
    name: 'System Design',
    href: '/system-design',
    icon: BarChart3,
  },
  {
    name: 'Practice',
    href: '/practice',
    icon: BookOpen,
  },
];

interface SidebarProps {
  isOpen?: boolean;
  onClose?: () => void;
}

export default function Sidebar({ isOpen = false, onClose }: SidebarProps) {
  const { user, logout } = useAuth();
  const location = useLocation();

  // Close sidebar on mobile when route changes
  React.useEffect(() => {
    if (onClose) onClose();
  }, [location.pathname]);

  return (
    <>
      {/* Mobile overlay */}
      {isOpen && (
        <div 
          className="fixed inset-0 bg-black/50 z-40 md:hidden"
          onClick={onClose}
        />
      )}

      {/* Sidebar */}
      <aside className={cn(
        "fixed inset-y-0 left-0 z-50 bg-white border-r border-slate-200",
        "transform transition-transform duration-200 ease-in-out",
        "md:relative md:translate-x-0",
        isOpen ? "translate-x-0" : "-translate-x-full md:translate-x-0"
      )}>
        {/* Mobile header with close button */}
        <div className="flex items-center justify-between p-4 border-b md:hidden">
          <h1 className="text-xl font-bold text-slate-900">TechPrep AI</h1>
          <button
            onClick={onClose}
            className="p-2 rounded-lg hover:bg-slate-100"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        {/* Logo/Brand (desktop only) */}
        <div className="hidden md:flex items-center p-4 border-b">
          <h1 className="text-xl font-bold text-slate-900">TechPrep AI</h1>
        </div>

        {/* User info (desktop) */}
        <div className="hidden md:flex items-center p-4 border-b bg-slate-50">
          <div className="flex items-center gap-3 w-full">
            <div className="w-10 h-10 rounded-full bg-blue-100 flex items-center justify-center">
              <span className="text-blue-600 font-medium">
                {user?.username?.[0]?.toUpperCase() || 'U'}
              </span>
            </div>
            <div className="flex-1 min-w-0">
              <p className="text-sm font-medium text-slate-900 truncate">
                {user?.username}
              </p>
              <p className="text-xs text-slate-500 truncate">
                {user?.role}
              </p>
            </div>
          </div>
        </div>

        {/* Navigation */}
        <nav className="p-4 flex-1 space-y-1 overflow-y-auto">
          {navigation.map((item) => (
            <NavLink
              key={item.name}
              to={item.href}
              className={({ isActive }) => cn(
                "flex items-center gap-3 px-3 py-2 rounded-lg text-sm font-medium",
                isActive
                  ? "bg-blue-50 text-blue-700"
                  : "text-slate-600 hover:bg-slate-100 hover:text-slate-900"
              )}
              onClick={() => onClose && onClose()}
            >
              <item.icon className="h-5 w-5" />
              {item.name}
            </NavLink>
          ))}
        </nav>

        {/* User profile section (mobile) */}
        <div className="md:hidden border-t p-4">
          <div className="flex items-center gap-3 mb-4">
            <div className="w-10 h-10 rounded-full bg-blue-100 flex items-center justify-center">
              <span className="text-blue-600 font-medium">
                {user?.username?.[0]?.toUpperCase() || 'U'}
              </span>
            </div>
            <div className="flex-1">
              <p className="text-sm font-medium text-slate-900">
                {user?.username}
              </p>
              <p className="text-xs text-slate-500">
                {user?.role}
              </p>
            </div>
          </div>
        </div>

        {/* Logout button */}
        <div className="p-4 border-t">
          <button
            onClick={logout}
            className="flex items-center gap-3 w-full px-3 py-2 rounded-lg text-sm font-medium text-slate-600 hover:bg-slate-100 hover:text-slate-900"
          >
            <LogOut className="h-5 w-5" />
            Logout
          </button>
        </div>
      </aside>
    </>
  );
}