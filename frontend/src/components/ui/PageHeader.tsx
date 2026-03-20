import { ReactNode } from 'react'
import { Link } from 'react-router-dom'
import { ChevronLeftIcon } from '@heroicons/react/24/outline'

interface Breadcrumb {
  label: string
  href?: string
}

export interface PageHeaderProps {
  title: string
  subtitle?: string
  backUrl?: string
  backTo?: string // Alias for backUrl
  backLabel?: string
  breadcrumbs?: Breadcrumb[]
  actions?: ReactNode
  children?: ReactNode
}

export default function PageHeader({
  title,
  subtitle,
  backUrl,
  backTo,
  backLabel,
  breadcrumbs,
  actions,
  children,
}: PageHeaderProps) {
  const backHref = backUrl || backTo
  return (
    <div className="page-header">
      {/* Breadcrumbs */}
      {breadcrumbs && breadcrumbs.length > 0 && (
        <nav className="flex mb-3" aria-label="Breadcrumb">
          <ol className="flex items-center gap-2 text-sm">
            {breadcrumbs.map((crumb, index) => (
              <li key={index} className="flex items-center gap-2">
                {index > 0 && (
                  <ChevronLeftIcon className="h-4 w-4 text-gray-400 rtl:rotate-180" />
                )}
                {crumb.href ? (
                  <Link
                    to={crumb.href}
                    className="text-gray-500 hover:text-primary-600 transition-colors"
                  >
                    {crumb.label}
                  </Link>
                ) : (
                  <span className="text-gray-900 dark:text-white font-medium">
                    {crumb.label}
                  </span>
                )}
              </li>
            ))}
          </ol>
        </nav>
      )}

      {/* Back button */}
      {backHref && (
        <Link
          to={backHref}
          className="inline-flex items-center gap-1 text-sm text-gray-500 hover:text-primary-600 transition-colors mb-3"
        >
          <ChevronLeftIcon className="h-4 w-4 rtl:rotate-180" />
          {backLabel || 'Back'}
        </Link>
      )}

      {/* Header content */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div className="min-w-0 flex-1">
          <h1 className="page-title truncate">{title}</h1>
          {subtitle && <p className="page-subtitle">{subtitle}</p>}
        </div>

        {/* Actions */}
        {actions && (
          <div className="flex flex-shrink-0 items-center gap-3">
            {actions}
          </div>
        )}
      </div>

      {/* Extra content (tabs, filters, etc) */}
      {children && <div className="mt-6">{children}</div>}
    </div>
  )
}
