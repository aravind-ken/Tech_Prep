import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { QueryClientProvider } from '@tanstack/react-query';
import { Loader2 } from 'lucide-react';
import { queryClient, useAuth } from './hooks/useApi';

import LoginPage from './pages/LoginPage';
import RegisterPage from './pages/RegisterPage';
import DashboardPage from './pages/DashboardPage';
import TechnologiesPage from './pages/TechnologiesPage';
import TechnologyDetailPage from './pages/TechnologyDetailPage';
import CreateTechnologyPage from './pages/CreateTechnologyPage';
import EditTechnologyPage from './pages/EditTechnologyPage';
import QuestionsPage from './pages/QuestionsPage';
import CreateQuestionPage from './pages/CreateQuestionPage';
import QuestionDetailPage from './pages/QuestionDetailPage';
import EditQuestionPage from './pages/EditQuestionPage';
import CodingPage from './pages/CodingPage';
import ScenariosPage from './pages/ScenariosPage';
import SystemDesignPage from './pages/SystemDesignPage';
import PracticePage from './pages/PracticePage';
import ProfilePage from './pages/ProfilePage';

import DashboardLayout from './layouts/DashboardLayout';

const RequireAuth = ({ children }: { children: React.ReactNode }) => {
  const token = localStorage.getItem('access_token');
  if (!token) {
    return <Navigate to="/login" replace />;
  }
  return <>{children}</>;
};

const RequireAdmin = ({ children }: { children: React.ReactNode }) => {
  const { user, loading } = useAuth();
  if (loading) {
    return (
      <div className="flex justify-center items-center min-h-[200px]">
        <Loader2 className="h-6 w-6 animate-spin text-blue-600" />
      </div>
    );
  }
  if (!user || user.role !== 'admin') {
    return <Navigate to="/dashboard" replace />;
  }
  return <>{children}</>;
};

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter
        future={{
          v7_startTransition: true,
          v7_relativeSplatPath: true,
        }}
      >
        <div className="min-h-screen bg-slate-50 text-slate-900">
          <Routes>
            {/* Public routes */}
            <Route path="/login" element={<LoginPage />} />
            <Route path="/register" element={<RegisterPage />} />

            {/* Protected routes with dashboard layout */}
            <Route
              path="/"
              element={
                <RequireAuth>
                  <DashboardLayout />
                </RequireAuth>
              }
            >
              <Route index element={<DashboardPage />} />
              <Route path="dashboard" element={<DashboardPage />} />

              {/* Technologies */}
              <Route path="technologies" element={<TechnologiesPage />} />
              <Route path="technologies/create" element={<RequireAdmin><CreateTechnologyPage /></RequireAdmin>} />
              <Route path="technologies/:slug" element={<TechnologyDetailPage />} />
              <Route path="technologies/:id/edit" element={<RequireAdmin><EditTechnologyPage /></RequireAdmin>} />

              {/* Questions */}
              <Route path="questions" element={<QuestionsPage />} />
              <Route path="questions/create" element={<RequireAdmin><CreateQuestionPage /></RequireAdmin>} />
              <Route path="questions/:id" element={<QuestionDetailPage />} />
              <Route path="questions/:id/edit" element={<RequireAdmin><EditQuestionPage /></RequireAdmin>} />

              {/* Practice areas */}
              <Route path="coding" element={<CodingPage />} />
              <Route path="scenarios" element={<ScenariosPage />} />
              <Route path="system-design" element={<SystemDesignPage />} />
              <Route path="practice" element={<PracticePage />} />

              {/* Account */}
              <Route path="profile" element={<ProfilePage />} />
              <Route path="settings" element={<Navigate to="/profile" replace />} />
              <Route path="bookmarks" element={<Navigate to="/questions" replace />} />
            </Route>

            {/* Catch-all */}
            <Route path="*" element={<Navigate to="/dashboard" replace />} />
          </Routes>
        </div>
      </BrowserRouter>
    </QueryClientProvider>
  );
}

export default App;
