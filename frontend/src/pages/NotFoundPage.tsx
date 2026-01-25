import { Link } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { Button } from '@/components/ui'

export default function NotFoundPage() {
  const { t } = useTranslation()

  return (
    <div className="min-h-screen flex flex-col items-center justify-center bg-gray-50 dark:bg-gray-900 px-4">
      <div className="text-center">
        <p className="text-6xl font-bold text-primary-600">404</p>
        <h1 className="mt-4 text-3xl font-bold tracking-tight text-gray-900 dark:text-white sm:text-5xl">
          {t('errors.pageNotFound', 'Page not found')}
        </h1>
        <p className="mt-6 text-base leading-7 text-gray-600 dark:text-gray-400">
          {t('errors.pageNotFoundDescription', "Sorry, we couldn't find the page you're looking for.")}
        </p>
        <div className="mt-10">
          <Link to="/dashboard">
            <Button>{t('errors.backToDashboard', 'Go back to dashboard')}</Button>
          </Link>
        </div>
      </div>
    </div>
  )
}
