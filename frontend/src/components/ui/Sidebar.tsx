import { Fragment } from 'react'
import { Dialog, Transition } from '@headlessui/react'
import { XMarkIcon } from '@heroicons/react/24/outline'
import { 
  HomeIcon, 
  UsersIcon, 
  TruckIcon,
  WrenchScrewdriverIcon,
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

interface SidebarProps {
  isOpen: boolean
  onClose: () => void
}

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

export default function Sidebar({ isOpen, onClose }: SidebarProps) {
  const { t } = useTranslation()

  const SidebarContent = () => (
    <div className="flex grow flex-col gap-y-5 overflow-y-auto bg-white dark:bg-gray-800 px-6 pb-4 border-r border-gray-200 dark:border-gray-700">
      {/* Logo */}
      <div className="flex h-16 shrink-0 items-center">
        <div className="h-10 w-10 rounded-lg bg-primary-600 flex items-center justify-center">
          <span className="text-white text-lg font-bold">WM</span>
        </div>
        <span className="ml-3 text-xl font-semibold text-gray-900 dark:text-white">
          {t('app.name', 'Workshop Manager')}
        </span>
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
                    'group flex gap-x-3 rounded-md p-2 text-sm font-medium leading-6 transition-colors',
                    isActive
                      ? 'bg-primary-50 text-primary-600 dark:bg-primary-900/20 dark:text-primary-400'
                      : 'text-gray-700 hover:text-primary-600 hover:bg-gray-50 dark:text-gray-300 dark:hover:bg-gray-700'
                  )
                }
                onClick={onClose}
              >
                <item.icon className="h-6 w-6 shrink-0" aria-hidden="true" />
                {t(item.name)}
              </NavLink>
            </li>
          ))}
        </ul>
      </nav>
    </div>
  )

  return (
    <>
      {/* Mobile sidebar */}
      <Transition.Root show={isOpen} as={Fragment}>
        <Dialog as="div" className="relative z-50 lg:hidden" onClose={onClose}>
          <Transition.Child
            as={Fragment}
            enter="transition-opacity ease-linear duration-300"
            enterFrom="opacity-0"
            enterTo="opacity-100"
            leave="transition-opacity ease-linear duration-300"
            leaveFrom="opacity-100"
            leaveTo="opacity-0"
          >
            <div className="fixed inset-0 bg-gray-900/80" />
          </Transition.Child>

          <div className="fixed inset-0 flex">
            <Transition.Child
              as={Fragment}
              enter="transition ease-in-out duration-300 transform"
              enterFrom="-translate-x-full rtl:translate-x-full"
              enterTo="translate-x-0"
              leave="transition ease-in-out duration-300 transform"
              leaveFrom="translate-x-0"
              leaveTo="-translate-x-full rtl:translate-x-full"
            >
              <Dialog.Panel className="relative mr-16 rtl:ml-16 rtl:mr-0 flex w-full max-w-xs flex-1">
                <Transition.Child
                  as={Fragment}
                  enter="ease-in-out duration-300"
                  enterFrom="opacity-0"
                  enterTo="opacity-100"
                  leave="ease-in-out duration-300"
                  leaveFrom="opacity-100"
                  leaveTo="opacity-0"
                >
                  <div className="absolute left-full rtl:left-auto rtl:right-full top-0 flex w-16 justify-center pt-5">
                    <button type="button" className="-m-2.5 p-2.5" onClick={onClose}>
                      <span className="sr-only">Close sidebar</span>
                      <XMarkIcon className="h-6 w-6 text-white" aria-hidden="true" />
                    </button>
                  </div>
                </Transition.Child>
                <SidebarContent />
              </Dialog.Panel>
            </Transition.Child>
          </div>
        </Dialog>
      </Transition.Root>

      {/* Desktop sidebar */}
      <div className="hidden lg:flex lg:flex-col lg:w-72 lg:h-full">
        <SidebarContent />
      </div>
    </>
  )
}
