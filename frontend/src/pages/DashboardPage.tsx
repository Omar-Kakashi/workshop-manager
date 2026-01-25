import { useTranslation } from 'react-i18next'
import { Card, CardHeader } from '@/components/ui'
import { useAuthStore } from '@/store/authStore'
import {
  UsersIcon,
  TruckIcon,
  WrenchScrewdriverIcon,
  CurrencyDollarIcon,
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
      changeType: 'positive',
    },
    {
      name: t('dashboard.totalCustomers', 'Total Customers'),
      value: '245',
      icon: UsersIcon,
      change: '+10.18%',
      changeType: 'positive',
    },
    {
      name: t('dashboard.vehiclesInShop', 'Vehicles in Shop'),
      value: '8',
      icon: TruckIcon,
      change: '-2',
      changeType: 'negative',
    },
    {
      name: t('dashboard.revenueThisMonth', 'Revenue This Month'),
      value: '$24,500',
      icon: CurrencyDollarIcon,
      change: '+12.5%',
      changeType: 'positive',
    },
  ]

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900 dark:text-white">
          {t('dashboard.welcome', 'Welcome back')}, {user?.first_name}!
        </h1>
        <p className="mt-1 text-sm text-gray-500 dark:text-gray-400">
          {t('dashboard.overview', "Here's what's happening at your workshop today.")}
        </p>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-4">
        {stats.map((stat) => (
          <Card key={stat.name}>
            <div className="flex items-center">
              <div className="flex-shrink-0">
                <stat.icon className="h-8 w-8 text-primary-600" />
              </div>
              <div className="ml-4 rtl:mr-4 rtl:ml-0">
                <p className="text-sm font-medium text-gray-500 dark:text-gray-400">
                  {stat.name}
                </p>
                <div className="flex items-baseline">
                  <p className="text-2xl font-semibold text-gray-900 dark:text-white">
                    {stat.value}
                  </p>
                  <span
                    className={`ml-2 rtl:mr-2 rtl:ml-0 text-sm font-medium ${
                      stat.changeType === 'positive'
                        ? 'text-green-600'
                        : 'text-red-600'
                    }`}
                  >
                    {stat.change}
                  </span>
                </div>
              </div>
            </div>
          </Card>
        ))}
      </div>

      {/* Recent Activity and Quick Actions */}
      <div className="mt-8 grid grid-cols-1 gap-6 lg:grid-cols-2">
        <Card>
          <CardHeader title={t('dashboard.recentJobs', 'Recent Jobs')} />
          <div className="space-y-4">
            {[1, 2, 3].map((i) => (
              <div
                key={i}
                className="flex items-center justify-between py-3 border-b border-gray-200 dark:border-gray-700 last:border-0"
              >
                <div>
                  <p className="text-sm font-medium text-gray-900 dark:text-white">
                    Job #{1000 + i}
                  </p>
                  <p className="text-sm text-gray-500 dark:text-gray-400">
                    Toyota Camry - Oil Change
                  </p>
                </div>
                <span className="inline-flex items-center rounded-full bg-yellow-100 px-2.5 py-0.5 text-xs font-medium text-yellow-800 dark:bg-yellow-900 dark:text-yellow-200">
                  In Progress
                </span>
              </div>
            ))}
          </div>
        </Card>

        <Card>
          <CardHeader title={t('dashboard.quickActions', 'Quick Actions')} />
          <div className="grid grid-cols-2 gap-4">
            <button className="flex flex-col items-center justify-center p-4 rounded-lg border-2 border-dashed border-gray-300 dark:border-gray-600 hover:border-primary-500 hover:bg-primary-50 dark:hover:bg-primary-900/20 transition-colors">
              <WrenchScrewdriverIcon className="h-8 w-8 text-gray-400" />
              <span className="mt-2 text-sm font-medium text-gray-900 dark:text-white">
                {t('dashboard.newJob', 'New Job')}
              </span>
            </button>
            <button className="flex flex-col items-center justify-center p-4 rounded-lg border-2 border-dashed border-gray-300 dark:border-gray-600 hover:border-primary-500 hover:bg-primary-50 dark:hover:bg-primary-900/20 transition-colors">
              <UsersIcon className="h-8 w-8 text-gray-400" />
              <span className="mt-2 text-sm font-medium text-gray-900 dark:text-white">
                {t('dashboard.addCustomer', 'Add Customer')}
              </span>
            </button>
            <button className="flex flex-col items-center justify-center p-4 rounded-lg border-2 border-dashed border-gray-300 dark:border-gray-600 hover:border-primary-500 hover:bg-primary-50 dark:hover:bg-primary-900/20 transition-colors">
              <TruckIcon className="h-8 w-8 text-gray-400" />
              <span className="mt-2 text-sm font-medium text-gray-900 dark:text-white">
                {t('dashboard.addVehicle', 'Add Vehicle')}
              </span>
            </button>
            <button className="flex flex-col items-center justify-center p-4 rounded-lg border-2 border-dashed border-gray-300 dark:border-gray-600 hover:border-primary-500 hover:bg-primary-50 dark:hover:bg-primary-900/20 transition-colors">
              <CurrencyDollarIcon className="h-8 w-8 text-gray-400" />
              <span className="mt-2 text-sm font-medium text-gray-900 dark:text-white">
                {t('dashboard.createQuote', 'Create Quote')}
              </span>
            </button>
          </div>
        </Card>
      </div>
    </div>
  )
}
