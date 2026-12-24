import React from 'react';
import { useAuth } from '../hooks/useApi';
import { Loader2, Database, BookOpen, Code, Shield, BarChart3 } from 'lucide-react';
import { Link } from 'react-router-dom';

// Tech cards for quick navigation
const techCards = [
  { name: 'Python Engineer', slug: 'python-engineer', icon: Database, color: 'blue' },
  { name: 'AI Engineer', slug: 'ai-engineer', icon: Code, color: 'purple' },
  { name: 'Generative AI Engineer', slug: 'generative-ai-engineer', icon: Code, color: 'cyan' },
  { name: 'RAG Engineer', slug: 'rag-engineer', icon: Database, color: 'green' },
  { name: 'LangChain', slug: 'langchain', icon: Code, color: 'blue' },
  { name: 'LangGraph', slug: 'langgraph', icon: Code, color: 'indigo' },
];

export default function DashboardPage() {
  const { user } = useAuth();

  return (
    <div className="space-y-6">
      {/* Welcome section */}
      <div>
        <h1 className="text-2xl font-bold text-slate-900">
          Welcome back, {user?.full_name || user?.username}!
        </h1>
        <p className="text-slate-600 mt-1">
          Prepare for your technical interview with our comprehensive question bank
        </p>
      </div>

      {/* Quick stats */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <StatCard
          title="Technologies"
          value="6"
          icon={Database}
          href="/technologies"
        />
        <StatCard
          title="Categories"
          value="18"
          icon={BookOpen}
          href="/questions"
        />
        <StatCard
          title="Questions"
          value="500+"
          icon={Code}
          href="/questions"
        />
        <StatCard
          title="Practice Sessions"
          value="12"
          icon={BarChart3}
          href="/practice"
        />
      </div>

      {/* Technologies section */}
      <div>
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-xl font-semibold text-slate-900">Start Learning</h2>
          <Link
            to="/technologies"
            className="text-sm font-medium text-blue-600 hover:text-blue-700"
          >
            View all technologies
          </Link>
        </div>
        
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {techCards.map((tech) => (
            <Link
              key={tech.name}
              to={`/technologies/${tech.slug}`}
              className="block p-4 border border-slate-200 rounded-lg hover:shadow-md transition-shadow"
            >
              <div className="flex items-center gap-3">
                <div className={`p-2 rounded-lg bg-${tech.color}-100`}>
                  <tech.icon className={`h-6 w-6 text-${tech.color}-600`} />
                </div>
                <div>
                  <h3 className="font-medium text-slate-900">{tech.name}</h3>
                  <p className="text-sm text-slate-500">Technical Interview Prep</p>
                </div>
              </div>
            </Link>
          ))}
        </div>
      </div>

      {/* Favorite topics */}
      <div>
        <h2 className="text-xl font-semibold text-slate-900 mb-4">Your Progress</h2>
        <div className="bg-white rounded-lg border border-slate-200 p-6">
          <p className="text-slate-600">
            Your progress will appear here once you start practicing questions.
          </p>
          <Link
            to="/practice"
            className="mt-4 inline-block text-blue-600 hover:text-blue-700 font-medium"
          >
            Start practicing →
          </Link>
        </div>
      </div>
    </div>
  );
}

function StatCard({ 
  title, 
  value, 
  icon: Icon, 
  href 
}: { 
  title: string; 
  value: string | number; 
  icon: React.ElementType; 
  href: string; 
}) {
  return (
    <Link to={href} className="block">
      <div className="bg-white rounded-lg border border-slate-200 p-4 hover:shadow-sm transition-shadow">
        <div className="flex items-center gap-3">
          <div className="p-2 rounded-lg bg-slate-100">
            <Icon className="h-5 w-5 text-slate-600" />
          </div>
          <div>
            <p className="text-sm text-slate-500">{title}</p>
            <p className="text-lg font-semibold text-slate-900">{value}</p>
          </div>
        </div>
      </div>
    </Link>
  );
}