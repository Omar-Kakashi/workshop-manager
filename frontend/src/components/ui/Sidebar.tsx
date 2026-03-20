import { 
  HomeIcon,
  UsersIcon, 
  TruckIcon,
  CubeIcon,
  BanknotesIcon,
  UserGroupIcon,
  DocumentTextIcon,
  Cog6ToothIcon,
  CalendarDaysIcon,
  ClipboardDocumentListIcon,
  DocumentCheckIcon,
} from '@heroicons/react/24/outline'
import { NavLink } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import clsx from 'clsx'

const navigation = [
  { name: 'nav.dashboard', href: '/dashboard', icon: HomeIcon },
  { name: 'nav.gantt', href: '/gantt', icon: CalendarDaysIcon },
  { name: 'nav.jobs', href: '/jobs', icon: ClipboardDocumentListIcon },
  { name: 'nav.customers', href: '/customers', icon: UsersIcon },
  { name: 'nav.vehicles', href: '/vehicles', icon: TruckIcon },
  { name: 'nav.quotes', href: '/quotes', icon: DocumentCheckIcon },
  { name: 'nav.inventory', href: '/inventory', icon: CubeIcon },
  { name: 'nav.finance', href: '/finance', icon: BanknotesIcon },
  { name: 'nav.hr', href: '/hr', icon: UserGroupIcon },
  { name: 'nav.reports', href: '/reports', icon: DocumentTextIcon },
  { name: 'nav.settings', href: '/settings', icon: Cog6ToothIcon },
]

export default function Sidebar() {
  const { t } = useTranslation()

  return (
    <div className="flex grow flex-col gap-y-5 overflow-y-auto bg-white dark:bg-gray-800 px-5 pb-4 border-r border-gray-200 dark:border-gray-700 h-full">
      {/* Logo */}
      <div className="flex h-16 shrink-0 items-center">
        <div className="h-10 w-10 rounded-xl bg-gradient-to-br from-primary-600 to-primary-500 flex items-center justify-center shadow-lg shadow-primary-500/30">
          <span className="text-white text-lg font-bold">WM</span>
        </div>
        <div className="ml-3 rtl:mr-3 rtl:ml-0">
          <span className="text-lg font-bold text-gray-900 dark:text-white">
            Workshop
          </span>
          <span className="text-lg font-normal text-gray-500 dark:text-gray-400 ml-1">
            Manager
          </span>
        </div>
      </div>

      {/* Navigation */}
      <nav className="flex flex-1 flex-col">
        <ul role="list" className="flex flex-1 flex-col gap-y-1">
          {navigation.map((item) => (
            <li key={item.name}>
              <NavLink
                to={item.href}
                className={({ isActive }) =>
                  clsx(
                    'group flex gap-x-3 rounded-lg px-3 py-2.5 text-sm font-medium leading-6 transition-all duration-200',
                    isActive
                      ? 'bg-primary-50 text-primary-700 dark:bg-primary-900/20 dark:text-primary-400 shadow-sm'
                      : 'text-gray-600 hover:text-primary-600 hover:bg-gray-50 dark:text-gray-400 dark:hover:bg-gray-700/50 dark:hover:text-gray-200'
                  )
                }
              >
                <item.icon 
                  className={clsx(
                    'h-5 w-5 shrink-0 transition-colors'
                  )} 
                  aria-hidden="true" 
                />
                {t(item.name)}
              </NavLink>
            </li>
          ))}
        </ul>

        {/* Bottom section */}
        <div className="mt-auto pt-4 border-t border-gray-200 dark:border-gray-700">
          <div className="rounded-lg bg-gradient-to-br from-primary-50 to-blue-50 dark:from-primary-900/20 dark:to-blue-900/20 p-4">
            <p className="text-xs font-medium text-primary-700 dark:text-primary-400">
              Workshop Manager Pro
            </p>
            <p className="mt-1 text-xs text-gray-500 dark:text-gray-400">
              v2.0.0 — Phase 2
            </p>
          </div>
        </div>
      </nav>
    </div>
  )
}
