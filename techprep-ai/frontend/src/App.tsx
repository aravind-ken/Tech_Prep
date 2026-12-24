import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { QueryClientProvider } from '@tanstack/react-query';
import { queryClient } from './hooks/useApi';

// Pages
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

// Layouts
import DashboardLayout from './layouts/DashboardLayout';

// Auth guard
const RequireAuth = ({ children }: { children: React.ReactNode }) => {
  const token = localStorage.getItem('access_token');
  if (!token) {
    return <Navigate to="/login" replace />;
  }
  return <>{children}</>;
};

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <div className="min-h-screen bg-background text-foreground">
          <Routes
            future={{
              v7_startTransition: true,
              v7_relativeSplatPath: true,
            }}
          >
            {/* Public routes */}
            <Route path="/login" element={<LoginPage />} />
            <Route path="/register" element={<RegisterPage />} />

            {/* Protected routes with dashboard layout */}
            <Route path="/" element={
              <RequireAuth>
                <DashboardLayout />
              </RequireAuth>
            }>
              <Route index element={<DashboardPage />} />
              <Route path="dashboard" element={<DashboardPage />} />
              
              {/* Technologies */}
              <Route path="technologies" element={<TechnologiesPage />} />
              <Route path="technologies/create" element={<CreateTechnologyPage />} />
              <Route path="technologies/:slug" element={<TechnologyDetailPage />} />
              <Route path="technologies/:id/edit" element={<EditTechnologyPage />} />
              
              {/* Questions */}
              <Route path="questions" element={<QuestionsPage />} />
              <Route path="questions/create" element={<CreateQuestionPage />} />
              <Route path="questions/:id" element={<QuestionDetailPage />} />
              <Route path="questions/:id/edit" element={<EditQuestionPage />} />
              
              {/* Practice areas */}
              <Route path="coding" element={<CodingPage />} />
              <Route path="scenarios" element={<ScenariosPage />} />
              <Route path="system-design" element={<SystemDesignPage />} />
              <Route path="practice" element={<PracticePage />} />
              
              {/* Profile */}
              <Route path="profile" element={<ProfilePage />} />
            </Route>

            {/* Catch-all - redirect to dashboard */}
            <Route path="*" element={<Navigate to="/dashboard" replace />} />
          </Routes>
        </div>
      </BrowserRouter>
    </QueryClientProvider>
  );
}

export default App;