import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider, useAuth } from './context/AuthContext';
import Login from './pages/Login';
import Dashboard from './pages/Dashboard';
import ProjectView from './pages/ProjectView';
import ProjectList from './pages/ProjectList';
import Settings from './pages/Settings';
import Landing from './pages/Landing';
import RoleSelection from './pages/RoleSelection';
import AdminSelection from './pages/AdminSelection';
import AdminLogin from './pages/AdminLogin';
import UserLogin from './pages/UserLogin';
import AdminDashboard from './pages/AdminDashboard';
import UserDashboard from './pages/UserDashboard';
import Layout from './components/Layout';
import { CssBaseline } from '@mui/material';
import { ThemeProvider } from './context/ThemeContext';

const PrivateRoute: React.FC<{ children: React.ReactElement }> = ({ children }) => {
  const { isAuthenticated } = useAuth();
  return isAuthenticated ? children : <Navigate to="/login" />;
};

function App() {
  return (
    <AuthProvider>
      <ThemeProvider>
        <CssBaseline />
        <Router>
          <Routes>
            {/* Landing Page */}
            <Route path="/" element={<Landing />} />

            {/* RBAC Flow - New Routes */}
            <Route path="/role-selection" element={<RoleSelection />} />
            <Route path="/admin-selection" element={<AdminSelection />} />
            <Route path="/admin-login" element={<AdminLogin />} />
            <Route path="/user-login" element={<UserLogin />} />
            <Route path="/admin-dashboard" element={<AdminDashboard />} />
            <Route path="/user-dashboard" element={<UserDashboard />} />

            {/* Existing Routes - Preserved */}
            <Route path="/login" element={<Login />} />

            <Route path="/dashboard" element={
              <PrivateRoute>
                <Layout>
                  <Dashboard />
                </Layout>
              </PrivateRoute>
            } />

            <Route path="/projects/:id" element={
              <PrivateRoute>
                <Layout>
                  <ProjectView />
                </Layout>
              </PrivateRoute>
            } />

            <Route path="/projects" element={
              <PrivateRoute>
                <Layout>
                  <ProjectList />
                </Layout>
              </PrivateRoute>
            } />

            <Route path="/settings" element={
              <PrivateRoute>
                <Layout>
                  <Settings />
                </Layout>
              </PrivateRoute>
            } />
          </Routes>
        </Router>
      </ThemeProvider>
    </AuthProvider>
  );
}

export default App;
