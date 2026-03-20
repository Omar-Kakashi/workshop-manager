import { Routes, Route, Navigate } from 'react-router-dom'
import { useAuthStore } from '@/store/authStore'
import { useTranslation } from 'react-i18next'
import { useEffect } from 'react'

// Layouts
import MainLayout from '@/components/layouts/MainLayout'
import AuthLayout from '@/components/layouts/AuthLayout'

// Auth Pages
import LoginPage from '@/pages/auth/LoginPage'
import DashboardPage from '@/pages/DashboardPage'
import NotFoundPage from '@/pages/NotFoundPage'

// Customer Pages
import { CustomerListPage, CustomerDetailPage, CustomerFormPage } from '@/pages/customers'

// Vehicle Pages
import { VehicleListPage, VehicleDetailPage, VehicleFormPage } from '@/pages/vehicles'

// Job Pages
import { JobListPage, JobDetailPage, JobFormPage } from '@/pages/jobs'

// Dashboard Pages
import { GanttDashboard } from '@/pages/dashboard'

// AI Pages
import { AIDashboard, AIAssistant } from '@/pages/ai'

// Quote Pages
import { QuoteListPage, QuoteBuilderPage } from '@/pages/quotes'

// Inspection Pages
import { InspectionFormPage } from '@/pages/inspections'

// Protected Route Component
const ProtectedRoute = ({ children }: { children: React.ReactNode }) => {
  const { isAuthenticated } = useAuthStore()
  
  if (!isAuthenticated) {
    return <Navigate to="/login" replace />
  }
  
  return <>{children}</>
}

// Public Route Component (redirect if authenticated)
const PublicRoute = ({ children }: { children: React.ReactNode }) => {
  const { isAuthenticated } = useAuthStore()
  
  if (isAuthenticated) {
    return <Navigate to="/dashboard" replace />
  }
  
  return <>{children}</>
}

function App() {
  const { i18n } = useTranslation()
  
  // Set document direction based on language
  useEffect(() => {
    document.documentElement.dir = i18n.language === 'ar' ? 'rtl' : 'ltr'
    document.documentElement.lang = i18n.language
  }, [i18n.language])

  return (
    <Routes>
      {/* Public Routes */}
      <Route element={<AuthLayout />}>
        <Route path="/login" element={
          <PublicRoute>
            <LoginPage />
          </PublicRoute>
        } />
      </Route>

      {/* Protected Routes */}
      <Route element={
        <ProtectedRoute>
          <MainLayout />
        </ProtectedRoute>
      }>
        <Route path="/dashboard" element={<DashboardPage />} />
        
        {/* Gantt Dashboard */}
        <Route path="/gantt" element={<GanttDashboard />} />

        {/* AI Routes */}
        <Route path="/ai/dashboard" element={<AIDashboard />} />
        <Route path="/ai/assistant" element={<AIAssistant />} />

        {/* Customer Routes */}
        <Route path="/customers" element={<CustomerListPage />} />
        <Route path="/customers/new" element={<CustomerFormPage />} />
        <Route path="/customers/:id" element={<CustomerDetailPage />} />
        <Route path="/customers/:id/edit" element={<CustomerFormPage />} />
        
        {/* Vehicle Routes */}
        <Route path="/vehicles" element={<VehicleListPage />} />
        <Route path="/vehicles/new" element={<VehicleFormPage />} />
        <Route path="/vehicles/:id" element={<VehicleDetailPage />} />
        <Route path="/vehicles/:id/edit" element={<VehicleFormPage />} />
        
        {/* Job Card Routes */}
        <Route path="/jobs" element={<JobListPage />} />
        <Route path="/jobs/new" element={<JobFormPage />} />
        <Route path="/jobs/:id" element={<JobDetailPage />} />
        <Route path="/jobs/:id/edit" element={<JobFormPage />} />
        
        {/* Quote Routes */}
        <Route path="/quotes" element={<QuoteListPage />} />
        <Route path="/quotes/new" element={<QuoteBuilderPage />} />
        <Route path="/quotes/:id" element={<QuoteBuilderPage />} />
        <Route path="/quotes/:id/edit" element={<QuoteBuilderPage />} />
        
        {/* Inspection Routes */}
        <Route path="/inspections/new" element={<InspectionFormPage />} />
        <Route path="/inspections/:id" element={<InspectionFormPage />} />
        <Route path="/inspections/:id/edit" element={<InspectionFormPage />} />
      </Route>

      {/* Redirect root to dashboard or login */}
      <Route path="/" element={<Navigate to="/dashboard" replace />} />
      
      {/* 404 */}
      <Route path="*" element={<NotFoundPage />} />
    </Routes>
  )
}

export default App
