import { useTranslation } from 'react-i18next'
import { Link } from 'react-router-dom'
import { Card, CardHeader, StatsCard, Button, Badge } from '@/components/ui'
import { useAuthStore } from '@/store/authStore'
import {
  UsersIcon,
  TruckIcon,
  WrenchScrewdriverIcon,
  CurrencyDollarIcon,
  PlusIcon,
  ArrowRightIcon,
  ClockIcon,
} from '@heroicons/react/24/outline'

export default function DashboardPage() {
  const { t } = useTranslation()
  const { user } = useAuthStore()

  const stats = [
    {
      name: t('dashboard.activeJobs', 'Active Jobs'),
      value: '12',
      icon: WrenchScrewdriverIcon,
      change: '+4.75%',
      changeType: 'positive' as const,
      color: 'primary' as const,
    },
    {
      name: t('dashboard.totalCustomers', 'Total Customers'),
      value: '245',
      icon: UsersIcon,
      change: '+10.18%',
      changeType: 'positive' as const,
      color: 'success' as const,
    },
    {
      name: t('dashboard.vehiclesInShop', 'Vehicles in Shop'),
      value: '8',
      icon: TruckIcon,
      change: '-2 from yesterday',
      changeType: 'negative' as const,
      color: 'warning' as const,
    },
    {
      name: t('dashboard.revenueThisMonth', 'Revenue This Month'),
      value: '$24,500',
      icon: CurrencyDollarIcon,
      change: '+12.5%',
      changeType: 'positive' as const,
      color: 'info' as const,
    },
  ]

  const recentJobs = [
    { id: 1001, vehicle: 'Toyota Camry 2022', service: 'Oil Change & Filter', status: 'in_progress', customer: 'Ahmed Hassan' },
    { id: 1002, vehicle: 'BMW X5 2021', service: 'Full Inspection', status: 'waiting_approval', customer: 'Sara Ali' },
    { id: 1003, vehicle: 'Mercedes C300 2023', service: 'Brake Service', status: 'quality_check', customer: 'Mohammed Khalid' },
  ]

  const getStatusBadge = (status: string) => {
    const config: Record<string, { variant: 'info' | 'warning' | 'success' | 'danger'; label: string }> = {
      in_progress: { variant: 'info', label: 'In Progress' },
      waiting_approval: { variant: 'warning', label: 'Waiting Approval' },
      quality_check: { variant: 'success', label: 'QC' },
    }
    const { variant, label } = config[status] || { variant: 'info' as const, label: status }
    return <Badge variant={variant} size="sm">{label}</Badge>
  }

  return (
    <div className="space-y-8">
      {/* Welcome Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl sm:text-3xl font-bold text-gray-900 dark:text-white">
            {t('dashboard.welcome', 'Welcome back')}, {user?.first_name}! 👋
          </h1>
          <p className="mt-1 text-gray-500 dark:text-gray-400">
            {t('dashboard.overview', "Here's what's happening at your workshop today.")}
          </p>
        </div>
        <div className="flex gap-3">
          <Link to="/jobs/new">
            <Button>
              <PlusIcon className="h-5 w-5 mr-1.5 rtl:ml-1.5 rtl:mr-0" />
              {t('dashboard.newJob', 'New Job')}
            </Button>
          </Link>
        </div>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-4">
        {stats.map((stat) => (
          <StatsCard
            key={stat.name}
            title={stat.name}
            value={stat.value}
            icon={stat.icon}
            change={stat.change}
            changeType={stat.changeType}
            color={stat.color}
          />
        ))}
      </div>

      {/* Two Column Layout */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        {/* Recent Jobs */}
        <Card>
          <CardHeader 
            title={t('dashboard.recentJobs', 'Recent Jobs')}
            action={
              <Link to="/jobs" className="text-sm font-medium text-primary-600 hover:text-primary-500 flex items-center gap-1">
                {t('common.viewAll', 'View all')}
                <ArrowRightIcon className="h-4 w-4 rtl:rotate-180" />
              </Link>
            }
          />
          <div className="space-y-1 -mx-6 -mb-6">
            {recentJobs.map((job, index) => (
              <Link
                key={job.id}
                to={`/jobs/${job.id}`}
                className={`flex items-center justify-between px-6 py-4 hover:bg-gray-50 dark:hover:bg-gray-700/50 transition-colors ${
                  index !== recentJobs.length - 1 ? 'border-b border-gray-100 dark:border-gray-700' : 'rounded-b-xl'
                }`}
              >
                <div className="min-w-0 flex-1">
                  <div className="flex items-center gap-2">
                    <span className="font-mono text-sm font-semibold text-primary-600 dark:text-primary-400">
                      #{job.id}
                    </span>
                    {getStatusBadge(job.status)}
                  </div>
                  <p className="mt-1 text-sm font-medium text-gray-900 dark:text-white truncate">
                    {job.vehicle}
                  </p>
                  <p className="text-sm text-gray-500 dark:text-gray-400 truncate">
                    {job.service} • {job.customer}
                  </p>
                </div>
                <ArrowRightIcon className="h-5 w-5 text-gray-400 flex-shrink-0 rtl:rotate-180" />
              </Link>
            ))}
          </div>
        </Card>

        {/* Quick Actions */}
        <Card>
          <CardHeader title={t('dashboard.quickActions', 'Quick Actions')} />
          <div className="grid grid-cols-2 gap-4">
            {[
              { icon: WrenchScrewdriverIcon, label: t('dashboard.newJob', 'New Job'), href: '/jobs/new', color: 'bg-primary-50 text-primary-600 dark:bg-primary-900/20 dark:text-primary-400' },
              { icon: UsersIcon, label: t('dashboard.addCustomer', 'Add Customer'), href: '/customers/new', color: 'bg-emerald-50 text-emerald-600 dark:bg-emerald-900/20 dark:text-emerald-400' },
              { icon: TruckIcon, label: t('dashboard.addVehicle', 'Add Vehicle'), href: '/vehicles/new', color: 'bg-blue-50 text-blue-600 dark:bg-blue-900/20 dark:text-blue-400' },
              { icon: CurrencyDollarIcon, label: t('dashboard.createQuote', 'Create Quote'), href: '/quotes/new', color: 'bg-amber-50 text-amber-600 dark:bg-amber-900/20 dark:text-amber-400' },
            ].map((action) => (
              <Link
                key={action.label}
                to={action.href}
                className="group flex flex-col items-center justify-center p-5 rounded-xl border-2 border-dashed border-gray-200 dark:border-gray-700 hover:border-primary-300 hover:bg-primary-50/50 dark:hover:border-primary-700 dark:hover:bg-primary-900/10 transition-all duration-200"
              >
                <div className={`p-3 rounded-xl ${action.color} group-hover:scale-110 transition-transform`}>
                  <action.icon className="h-6 w-6" />
                </div>
                <span className="mt-3 text-sm font-medium text-gray-700 dark:text-gray-300 text-center">
                  {action.label}
                </span>
              </Link>
            ))}
          </div>
        </Card>
      </div>

      {/* Today's Schedule Preview */}
      <Card>
        <CardHeader 
          title={t('dashboard.todaySchedule', "Today's Schedule")}
          icon={<ClockIcon className="h-5 w-5" />}
          action={
            <Link to="/gantt">
              <Button variant="outline" size="sm">
                {t('dashboard.viewGantt', 'View Gantt')}
                <ArrowRightIcon className="h-4 w-4 ml-1.5 rtl:mr-1.5 rtl:ml-0 rtl:rotate-180" />
              </Button>
            </Link>
          }
        />
        <div className="bg-gray-50 dark:bg-gray-900/50 rounded-lg p-8 text-center">
          <div className="text-5xl mb-3">📅</div>
          <p className="text-gray-500 dark:text-gray-400">
            {t('dashboard.schedulePreview', 'View and manage your workshop schedule in the Gantt dashboard')}
          </p>
          <Link to="/gantt" className="inline-block mt-4">
            <Button variant="secondary">
              {t('dashboard.openSchedule', 'Open Schedule')}
            </Button>
          </Link>
        </div>
      </Card>
    </div>
  )
}
