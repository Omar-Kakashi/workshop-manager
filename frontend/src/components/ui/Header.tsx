import { BellIcon, GlobeAltIcon, MoonIcon, SunIcon } from '@heroicons/react/24/outline'
import { Menu, Transition } from '@headlessui/react'
import { Fragment, useState, useEffect } from 'react'
import { useTranslation } from 'react-i18next'
import { useAuthStore } from '@/store/authStore'
import { useNavigate } from 'react-router-dom'
import clsx from 'clsx'

export default function Header() {
  const { t, i18n } = useTranslation()
  const { user, logout } = useAuthStore()
  const navigate = useNavigate()
  const [darkMode, setDarkMode] = useState(false)

  useEffect(() => {
    // Check for saved dark mode preference
    const isDark = localStorage.getItem('darkMode') === 'true' ||
      (!localStorage.getItem('darkMode') && window.matchMedia('(prefers-color-scheme: dark)').matches)
    setDarkMode(isDark)
    document.documentElement.classList.toggle('dark', isDark)
  }, [])

  const toggleDarkMode = () => {
    const newValue = !darkMode
    setDarkMode(newValue)
    localStorage.setItem('darkMode', String(newValue))
    document.documentElement.classList.toggle('dark', newValue)
  }

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  const toggleLanguage = () => {
    const newLang = i18n.language === 'en' ? 'ar' : 'en'
    i18n.changeLanguage(newLang)
  }

  return (
    <header className="sticky top-0 z-40 flex h-16 shrink-0 items-center gap-x-4 border-b border-gray-200 dark:border-gray-700 bg-white/95 dark:bg-gray-800/95 backdrop-blur supports-[backdrop-filter]:bg-white/80 dark:supports-[backdrop-filter]:bg-gray-800/80 px-4 shadow-sm sm:gap-x-6 sm:px-6 lg:px-8">
      
      <div className="flex flex-1 gap-x-4 self-stretch lg:gap-x-6">
        {/* Search area - can be expanded later */}
        <div className="flex flex-1 items-center">
          {/* Placeholder for search */}
        </div>
        
        <div className="flex items-center gap-x-2 lg:gap-x-4">
          {/* Dark mode toggle */}
          <button
            type="button"
            className="p-2 text-gray-500 hover:text-gray-700 dark:text-gray-400 dark:hover:text-gray-200 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-700 transition-colors"
            onClick={toggleDarkMode}
            title={darkMode ? 'Light mode' : 'Dark mode'}
          >
            {darkMode ? (
              <SunIcon className="h-5 w-5" />
            ) : (
              <MoonIcon className="h-5 w-5" />
            )}
          </button>

          {/* Language toggle */}
          <button
            type="button"
            className="flex items-center gap-x-1.5 px-2.5 py-2 text-gray-500 hover:text-gray-700 dark:text-gray-400 dark:hover:text-gray-200 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-700 transition-colors"
            onClick={toggleLanguage}
          >
            <GlobeAltIcon className="h-5 w-5" />
            <span className="text-sm font-medium">{i18n.language.toUpperCase()}</span>
          </button>

          {/* Notifications */}
          <button
            type="button"
            className="relative p-2 text-gray-500 hover:text-gray-700 dark:text-gray-400 dark:hover:text-gray-200 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-700 transition-colors"
          >
            <span className="sr-only">View notifications</span>
            <BellIcon className="h-5 w-5" aria-hidden="true" />
            {/* Notification badge */}
            <span className="absolute top-1.5 right-1.5 h-2 w-2 rounded-full bg-red-500 ring-2 ring-white dark:ring-gray-800" />
          </button>

          {/* Separator */}
          <div className="hidden lg:block lg:h-6 lg:w-px lg:bg-gray-200 dark:lg:bg-gray-700" aria-hidden="true" />

          {/* Profile dropdown */}
          <Menu as="div" className="relative">
            <Menu.Button className="flex items-center gap-x-3 rounded-lg px-2 py-1.5 hover:bg-gray-100 dark:hover:bg-gray-700 transition-colors">
              <span className="sr-only">Open user menu</span>
              <div className="h-9 w-9 rounded-full bg-gradient-to-br from-primary-500 to-primary-600 flex items-center justify-center ring-2 ring-white dark:ring-gray-800 shadow-sm">
                <span className="text-sm font-medium text-white">
                  {user?.first_name?.[0]?.toUpperCase() || 'U'}
                </span>
              </div>
              <span className="hidden lg:flex lg:flex-col lg:items-start">
                <span className="text-sm font-semibold text-gray-900 dark:text-white">
                  {user?.first_name} {user?.last_name}
                </span>
                <span className="text-xs text-gray-500 dark:text-gray-400">
                  {user?.role || 'User'}
                </span>
              </span>
            </Menu.Button>
            <Transition
              as={Fragment}
              enter="transition ease-out duration-100"
              enterFrom="transform opacity-0 scale-95"
              enterTo="transform opacity-100 scale-100"
              leave="transition ease-in duration-75"
              leaveFrom="transform opacity-100 scale-100"
              leaveTo="transform opacity-0 scale-95"
            >
              <Menu.Items className="absolute right-0 rtl:right-auto rtl:left-0 z-10 mt-2 w-48 origin-top-right rtl:origin-top-left rounded-xl bg-white dark:bg-gray-800 py-2 shadow-lg ring-1 ring-gray-900/5 dark:ring-gray-700 focus:outline-none">
                <div className="px-4 py-2 border-b border-gray-100 dark:border-gray-700 lg:hidden">
                  <p className="text-sm font-semibold text-gray-900 dark:text-white">
                    {user?.first_name} {user?.last_name}
                  </p>
                  <p className="text-xs text-gray-500 dark:text-gray-400 truncate">
                    {user?.email}
                  </p>
                </div>
                <Menu.Item>
                  {({ active }: { active: boolean }) => (
                    <a
                      href="/profile"
                      className={clsx(
                        'block px-4 py-2 text-sm transition-colors',
                        active 
                          ? 'bg-gray-50 dark:bg-gray-700 text-gray-900 dark:text-white' 
                          : 'text-gray-700 dark:text-gray-300'
                      )}
                    >
                      {t('nav.profile', 'Profile')}
                    </a>
                  )}
                </Menu.Item>
                <Menu.Item>
                  {({ active }: { active: boolean }) => (
                    <a
                      href="/settings"
                      className={clsx(
                        'block px-4 py-2 text-sm transition-colors',
                        active 
                          ? 'bg-gray-50 dark:bg-gray-700 text-gray-900 dark:text-white' 
                          : 'text-gray-700 dark:text-gray-300'
                      )}
                    >
                      {t('nav.settings', 'Settings')}
                    </a>
                  )}
                </Menu.Item>
                <div className="border-t border-gray-100 dark:border-gray-700 my-1" />
                <Menu.Item>
                  {({ active }: { active: boolean }) => (
                    <button
                      onClick={handleLogout}
                      className={clsx(
                        'block w-full text-left rtl:text-right px-4 py-2 text-sm transition-colors',
                        active 
                          ? 'bg-red-50 dark:bg-red-900/20 text-red-600 dark:text-red-400' 
                          : 'text-gray-700 dark:text-gray-300'
                      )}
                    >
                      {t('auth.logout', 'Sign out')}
                    </button>
                  )}
                </Menu.Item>
              </Menu.Items>
            </Transition>
          </Menu>
        </div>
      </div>
    </header>
  )
}
