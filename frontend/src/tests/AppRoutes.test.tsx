import { describe, it, expect, beforeEach, vi } from 'vitest'
import { MemoryRouter, Outlet } from 'react-router-dom'
import { render, screen } from '@testing-library/react'
import App from '@/App'

let isAuthenticated = false

vi.mock('@/store/authStore', () => ({
  useAuthStore: () => ({ isAuthenticated }),
}))

vi.mock('react-i18next', () => ({
  useTranslation: () => ({
    t: (_key: string, fallback?: string) => fallback ?? _key,
    i18n: { language: 'en' },
  }),
}))

vi.mock('@/components/layouts/MainLayout', () => ({
  default: () => (
    <div>
      <Outlet />
    </div>
  ),
}))

vi.mock('@/components/layouts/AuthLayout', () => ({
  default: () => (
    <div>
      <Outlet />
    </div>
  ),
}))

vi.mock('@/pages/auth/LoginPage', () => ({
  default: () => <div>Login Page</div>,
}))

vi.mock('@/pages/DashboardPage', () => ({
  default: () => <div>Dashboard Page</div>,
}))

vi.mock('@/pages/NotFoundPage', () => ({
  default: () => <div>Not Found</div>,
}))

vi.mock('@/pages/customers', () => ({
  CustomerListPage: () => <div>Customers</div>,
  CustomerDetailPage: () => <div>Customer Detail</div>,
  CustomerFormPage: () => <div>Customer Form</div>,
}))

vi.mock('@/pages/vehicles', () => ({
  VehicleListPage: () => <div>Vehicles</div>,
  VehicleDetailPage: () => <div>Vehicle Detail</div>,
  VehicleFormPage: () => <div>Vehicle Form</div>,
}))

vi.mock('@/pages/jobs', () => ({
  JobListPage: () => <div>Jobs</div>,
  JobDetailPage: () => <div>Job Detail</div>,
  JobFormPage: () => <div>Job Form</div>,
}))

vi.mock('@/pages/quotes', () => ({
  QuoteListPage: () => <div>Quotes</div>,
  QuoteBuilderPage: () => <div>Quote Builder</div>,
}))

vi.mock('@/pages/inspections', () => ({
  InspectionFormPage: () => <div>Inspection Form</div>,
}))

vi.mock('@/pages/dashboard', () => ({
  GanttDashboard: () => <div>Gantt Dashboard</div>,
}))

vi.mock('@/pages/ai', () => ({
  AIDashboard: () => <div>AI Dashboard</div>,
  AIAssistant: () => <div>AI Assistant</div>,
}))

const renderRoute = (route: string) => {
  return render(
    <MemoryRouter initialEntries={[route]}>
      <App />
    </MemoryRouter>
  )
}

describe('App routing', () => {
  beforeEach(() => {
    isAuthenticated = false
  })

  it('redirects unauthenticated users to login', () => {
    renderRoute('/dashboard')
    expect(screen.getByText('Login Page')).toBeInTheDocument()
  })

  it('redirects authenticated users away from login', () => {
    isAuthenticated = true
    renderRoute('/login')
    expect(screen.getByText('Dashboard Page')).toBeInTheDocument()
  })

  it('renders not found for unknown routes', () => {
    renderRoute('/unknown')
    expect(screen.getByText('Not Found')).toBeInTheDocument()
  })
})
