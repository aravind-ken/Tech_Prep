import React from 'react';
import { Link, useParams, useLocation } from 'react-router-dom';
import { Database, BookOpen, Code, Shield, BarChart3 } from 'lucide-react';
import { useTechnologies } from '../hooks/useApi';

const techIcons: Record<string, React.ElementType> = {
  database: Database,
  'coding': Code,
  ai: Code,
  langchain: Code,
  'system-design': Shield,
};

export default function TechnologyTabs() {
  const { slug } = useParams<{ slug: string }>();
  const location = useLocation();
  const { data, isLoading } = useTechnologies();

  // Get active technology from URL slug or first technology
  const technologies = data?.technologies || [];
  const activeTech = technologies.find((t: any) => t.slug === slug) || technologies[0];

  if (isLoading) {
    return (
      <div className="border-b border-slate-200 bg-slate-50 px-4 py-3">
        <div className="flex space-x-4">
          {[...Array(6)].map((_, i) => (
            <div key={i} className="h-8 w-20 bg-slate-300 rounded animate-pulse"></div>
          ))}
        </div>
      </div>
    );
  }

  const tabs = [
    { name: 'Overview', href: `/technologies/${activeTech?.slug || ''}`, icon: Database },
    { name: 'Categories', href: `/technologies/${activeTech?.slug || ''}/categories`, icon: BookOpen },
    { name: 'Questions', href: `/technologies/${activeTech?.slug || ''}/questions`, icon: Code },
    { name: 'Practice', href: `/technologies/${activeTech?.slug || ''}/practice`, icon: BarChart3 },
    { name: 'Results', href: `/technologies/${activeTech?.slug || ''}/results`, icon: BarChart3 },
  ];

  return (
    <div className="border-b border-slate-200 bg-white">
      <nav className="flex space-x-4 px-4 py-3">
        {tabs.map((tab) => (
          <Link
            key={tab.name}
            to={tab.href}
            className={
              location.pathname.startsWith(tab.href.replace(':slug', slug || ''))
                ? 'border-b-2 border-blue-500 px-3 py-2 text-sm font-medium text-blue-600'
                : 'px-3 py-2 text-sm font-medium text-slate-500 hover:text-blue-600 hover:border-b-2 hover:border-blue-200'
            }
          >
            <div className="flex items-center gap-2">
              <tab.icon className="h-4 w-4" />
              {tab.name}
            </div>
          </Link>
        ))}
      </nav>
    </div>
  );
}