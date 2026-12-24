import React from 'react';
import { Link, useParams, useLocation } from 'react-router-dom';
import { Database, Code, BarChart3 } from 'lucide-react';
import { useTechnologies } from '../hooks/useApi';

export default function TechnologyTabs() {
  const { slug } = useParams<{ slug: string }>();
  const location = useLocation();
  const { data, isLoading } = useTechnologies();

  const technologies = data?.technologies || [];
  const activeTech = technologies.find((t) => t.slug === slug) || technologies[0];

  if (isLoading) {
    return (
      <div className="border-b border-slate-200 bg-slate-50 px-4 py-3">
        <div className="flex space-x-4">
          {[...Array(3)].map((_, i) => (
            <div key={i} className="h-8 w-24 bg-slate-200 rounded animate-pulse" />
          ))}
        </div>
      </div>
    );
  }

  const tabs = [
    { name: 'Overview', href: `/technologies/${activeTech?.slug || ''}`, icon: Database },
    {
      name: 'Questions',
      href: activeTech ? `/questions?technology_id=${activeTech.id}` : '/questions',
      icon: Code,
    },
    { name: 'Practice', href: '/practice', icon: BarChart3 },
  ];

  return (
    <div className="border-b border-slate-200 bg-white">
      <nav className="flex space-x-4 px-4 py-2 overflow-x-auto">
        {tabs.map((tab) => {
          const isActive = location.pathname === tab.href.split('?')[0];
          return (
            <Link
              key={tab.name}
              to={tab.href}
              className={
                isActive
                  ? 'border-b-2 border-blue-500 px-3 py-2 text-sm font-medium text-blue-600'
                  : 'px-3 py-2 text-sm font-medium text-slate-500 hover:text-blue-600'
              }
            >
              <span className="flex items-center gap-2 whitespace-nowrap">
                <tab.icon className="h-4 w-4" />
                {tab.name}
              </span>
            </Link>
          );
        })}
      </nav>
    </div>
  );
}
