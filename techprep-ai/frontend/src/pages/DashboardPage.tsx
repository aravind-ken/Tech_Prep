import React from 'react';
import { useAuth, useSummaryStats, useTechnologies } from '../hooks/useApi';
import { BarChart3, BookOpen, Code, Database, Loader2 } from 'lucide-react';
import { Link } from 'react-router-dom';

const colorStyles: Record<string, { bg: string; text: string }> = {
  blue: { bg: 'bg-blue-100', text: 'text-blue-600' },
  purple: { bg: 'bg-purple-100', text: 'text-purple-600' },
  cyan: { bg: 'bg-cyan-100', text: 'text-cyan-600' },
  green: { bg: 'bg-green-100', text: 'text-green-600' },
  indigo: { bg: 'bg-indigo-100', text: 'text-indigo-600' },
  orange: { bg: 'bg-orange-100', text: 'text-orange-600' },
  teal: { bg: 'bg-teal-100', text: 'text-teal-600' },
  emerald: { bg: 'bg-emerald-100', text: 'text-emerald-600' },
  amber: { bg: 'bg-amber-100', text: 'text-amber-600' },
  rose: { bg: 'bg-rose-100', text: 'text-rose-600' },
  violet: { bg: 'bg-violet-100', text: 'text-violet-600' },
};

export default function DashboardPage() {
  const { user } = useAuth();
  const { data: stats } = useSummaryStats();
  const { data: techData, isLoading: techLoading } = useTechnologies();

  const technologies = techData?.technologies || [];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">
          Welcome back, {user?.full_name || user?.username || 'Learner'}!
        </h1>
        <p className="text-slate-600 text-sm mt-1">
          Prepare for your technical interview with live data from PostgreSQL.
        </p>
      </div>

      {/* Real DB stats */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard title="Technologies" value={stats?.technologies ?? 0} icon={Database} href="/technologies" />
        <StatCard title="Categories" value={stats?.categories ?? 0} icon={BookOpen} href="/technologies" />
        <StatCard title="Questions" value={stats?.questions ?? 0} icon={Code} href="/questions" />
        <StatCard title="Practice Sessions" value={stats?.practice_sessions ?? 0} icon={BarChart3} href="/practice" />
      </div>

      {/* Technologies from DB */}
      <div>
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-semibold text-slate-900">Start Learning</h2>
          <Link to="/technologies" className="text-sm font-medium text-blue-600 hover:text-blue-700">
            View all technologies
          </Link>
        </div>

        {techLoading ? (
          <div className="flex justify-center py-8">
            <Loader2 className="h-6 w-6 animate-spin text-blue-600" />
          </div>
        ) : technologies.length === 0 ? (
          <div className="bg-white rounded-xl border border-slate-200 p-6 text-center text-sm text-slate-500">
            No technologies found.
            {user?.role === 'admin' && (
              <>
                {' '}
                <Link to="/technologies/create" className="text-blue-600 underline">
                  Create your first technology
                </Link>
                .
              </>
            )}
          </div>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
            {technologies.map((tech) => {
              const style = colorStyles[tech.colour || 'blue'] || colorStyles.blue;
              return (
                <Link
                  key={tech.id}
                  to={`/technologies/${tech.slug}`}
                  className="block bg-white p-4 border border-slate-200 rounded-xl hover:shadow-md transition-shadow"
                >
                  <div className="flex items-center gap-3">
                    <div className={`p-2.5 rounded-lg ${style.bg}`}>
                      <Database className={`h-5 w-5 ${style.text}`} />
                    </div>
                    <div className="min-w-0">
                      <h3 className="font-semibold text-slate-900 truncate">{tech.name}</h3>
                      <p className="text-xs text-slate-500">
                        {tech.category_count ?? 0} categories · {tech.question_count ?? 0} questions
                      </p>
                    </div>
                  </div>
                </Link>
              );
            })}
          </div>
        )}
      </div>

      {/* Quick Start */}
      <div className="bg-white rounded-xl border border-slate-200 p-6">
        <h2 className="text-lg font-semibold text-slate-900 mb-2">Quick Actions</h2>
        <p className="text-slate-600 text-sm mb-4">
          Jump straight into creating content or practicing questions.
        </p>
        <div className="flex flex-wrap gap-3">
          {user?.role === 'admin' && (
            <Link
              to="/questions/create"
              className="px-4 py-2 rounded-lg bg-blue-600 text-white text-sm font-medium hover:bg-blue-700"
            >
              Create Question
            </Link>
          )}
          <Link
            to="/practice"
            className="px-4 py-2 rounded-lg border border-slate-300 text-slate-700 text-sm font-medium hover:bg-slate-50"
          >
            Start Practice →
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
  href,
}: {
  title: string;
  value: string | number;
  icon: React.ElementType;
  href: string;
}) {
  return (
    <Link to={href} className="block">
      <div className="bg-white rounded-xl border border-slate-200 p-4 hover:shadow-sm transition-shadow">
        <div className="flex items-center gap-3">
          <div className="p-2 rounded-lg bg-slate-100">
            <Icon className="h-5 w-5 text-slate-600" />
          </div>
          <div>
            <p className="text-xs text-slate-500">{title}</p>
            <p className="text-xl font-semibold text-slate-900">{value}</p>
          </div>
        </div>
      </div>
    </Link>
  );
}
