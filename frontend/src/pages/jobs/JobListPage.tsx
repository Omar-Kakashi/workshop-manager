import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Link, useSearchParams } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { jobService } from '@/services/api'
import { 
  Button, 
  Input, 
  Card, 
  PageHeader,
  Badge,
  Select,
  EmptyState,
  PageLoading,
} from '@/components/ui'
import { 
  PlusIcon, 
  MagnifyingGlassIcon, 
  CalendarDaysIcon,
  ClockIcon,
  MapPinIcon,
  FireIcon,
} from '@heroicons/react/24/outline'
import type { JobCard, JobStatus } from '@/types'

const STATUS_CONFIG: Record<string, { bg: string; text: string; variant: 'gray' | 'info' | 'purple' | 'warning' | 'amber' | 'success' | 'indigo' | 'teal' | 'cyan' | 'emerald' | 'danger' }> = {
  pending: { bg: 'bg-gray-100', text: 'text-gray-700', variant: 'gray' },
  checked_in: { bg: 'bg-blue-100', text: 'text-blue-700', variant: 'info' },
  pre_inspection: { bg: 'bg-purple-100', text: 'text-purple-700', variant: 'purple' },
  quote_sent: { bg: 'bg-yellow-100', text: 'text-yellow-700', variant: 'warning' },
  waiting_approval: { bg: 'bg-orange-100', text: 'text-orange-700', variant: 'amber' },
  approved: { bg: 'bg-green-100', text: 'text-green-700', variant: 'success' },
  parts_ordering: { bg: 'bg-indigo-100', text: 'text-indigo-700', variant: 'indigo' },
  waiting_parts: { bg: 'bg-amber-100', text: 'text-amber-700', variant: 'amber' },
  in_progress: { bg: 'bg-blue-200', text: 'text-blue-800', variant: 'info' },
  work_completed: { bg: 'bg-teal-100', text: 'text-teal-700', variant: 'teal' },
  quality_check: { bg: 'bg-cyan-100', text: 'text-cyan-700', variant: 'cyan' },
  ready: { bg: 'bg-emerald-100', text: 'text-emerald-700', variant: 'emerald' },
  delivered: { bg: 'bg-green-200', text: 'text-green-800', variant: 'success' },
  on_hold: { bg: 'bg-red-100', text: 'text-red-700', variant: 'danger' },
  cancelled: { bg: 'bg-gray-300', text: 'text-gray-700', variant: 'gray' },
}

const PRIORITY_STYLES: Record<string, string> = {
  low: 'border-l-gray-300 dark:border-l-gray-600',
  medium: 'border-l-yellow-400 dark:border-l-yellow-500',
  high: 'border-l-orange-500 dark:border-l-orange-400',
  urgent: 'border-l-red-500 dark:border-l-red-400',
}

const JobListPage = () => {
  const { t } = useTranslation()
  const [searchParams, setSearchParams] = useSearchParams()
  const [searchTerm, setSearchTerm] = useState(searchParams.get('search') || '')
  const initialStatus = searchParams.get('status') as JobStatus | null
  const [statusFilter, setStatusFilter] = useState<JobStatus | ''>(initialStatus || '')

  const { data, isLoading, error } = useQuery({
    queryKey: ['jobs', searchParams.toString()],
    queryFn: () => jobService.list({
      search: searchParams.get('search') || undefined,
      status: statusFilter || undefined,
      page: Number(searchParams.get('page')) || 1,
    }),
  })

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault()
    const params: Record<string, string> = { page: '1' }
    if (searchTerm) params.search = searchTerm
    if (statusFilter) params.status = statusFilter
    setSearchParams(params)
  }

  const handleStatusChange = (status: string) => {
    setStatusFilter(status as JobStatus | '')
    const params: Record<string, string> = { page: '1' }
    if (searchTerm) params.search = searchTerm
    if (status) params.status = status
    setSearchParams(params)
  }

  const statuses = [
    'pending', 'checked_in', 'pre_inspection', 'quote_sent', 'waiting_approval',
    'approved', 'parts_ordering', 'waiting_parts', 'in_progress', 'work_completed',
    'quality_check', 'ready', 'delivered', 'on_hold', 'cancelled'
  ]

  const quickFilters = ['in_progress', 'waiting_approval', 'quality_check', 'ready']

  if (error) {
    return (
      <div className="p-6">
        <Card className="text-center py-8">
          <p className="text-red-600 dark:text-red-400">
            {t('common.error')}: {(error as Error).message}
          </p>
        </Card>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <PageHeader
        title={t('jobs.title')}
        subtitle={t('jobs.subtitle')}
        actions={
          <div className="flex gap-3">
            <Link to="/gantt">
              <Button variant="outline">
                <CalendarDaysIcon className="h-5 w-5 mr-1.5 rtl:ml-1.5 rtl:mr-0" />
                {t('jobs.ganttView')}
              </Button>
            </Link>
            <Link to="/jobs/new">
              <Button>
                <PlusIcon className="h-5 w-5 mr-1.5 rtl:ml-1.5 rtl:mr-0" />
                {t('jobs.createJob')}
              </Button>
            </Link>
          </div>
        }
      />

      {/* Filters */}
      <Card padding="sm">
        <form onSubmit={handleSearch} className="flex flex-col sm:flex-row gap-4">
          <div className="flex-1 relative">
            <MagnifyingGlassIcon className="absolute left-3 rtl:left-auto rtl:right-3 top-1/2 -translate-y-1/2 h-5 w-5 text-gray-400" />
            <Input
              placeholder={t('jobs.searchPlaceholder')}
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="pl-10 rtl:pl-3 rtl:pr-10"
            />
          </div>
          <Select
            options={[
              { value: '', label: t('jobs.allStatuses') },
              ...statuses.map(s => ({ value: s, label: t(`jobs.statuses.${s}`) }))
            ]}
            value={statusFilter}
            onChange={(e) => handleStatusChange(e.target.value)}
            className="w-full sm:w-48"
          />
          <Button type="submit">
            <MagnifyingGlassIcon className="h-5 w-5 sm:mr-1.5 rtl:sm:ml-1.5 rtl:sm:mr-0" />
            <span className="hidden sm:inline">{t('common.search')}</span>
          </Button>
        </form>
      </Card>

      {/* Quick Filters */}
      <div className="flex flex-wrap items-center gap-2">
        <button
          onClick={() => handleStatusChange('')}
          className={`px-3.5 py-2 text-sm font-medium rounded-lg transition-all ${
            !statusFilter 
              ? 'bg-primary-600 text-white shadow-sm' 
              : 'bg-white dark:bg-gray-800 text-gray-600 dark:text-gray-300 border border-gray-200 dark:border-gray-700 hover:bg-gray-50 dark:hover:bg-gray-700'
          }`}
        >
          {t('common.all')} ({data?.count || 0})
        </button>
        {quickFilters.map((status) => {
          const config = STATUS_CONFIG[status]
          return (
            <button
              key={status}
              onClick={() => handleStatusChange(status)}
              className={`px-3.5 py-2 text-sm font-medium rounded-lg transition-all ${
                statusFilter === status
                  ? `${config.bg} ${config.text} ring-2 ring-primary-500 ring-offset-2 dark:ring-offset-gray-900`
                  : `${config.bg} ${config.text} hover:ring-1 hover:ring-gray-300`
              }`}
            >
              {t(`jobs.statuses.${status}`)}
            </button>
          )
        })}
      </div>

      {/* Job Cards */}
      {isLoading ? (
        <PageLoading text={t('common.loading')} />
      ) : !data?.results?.length ? (
        <Card>
          <EmptyState
            type="jobs"
            title={t('jobs.noJobs')}
            description={t('jobs.noJobsDesc')}
            action={
              <Link to="/jobs/new">
                <Button>
                  <PlusIcon className="h-5 w-5 mr-1.5" />
                  {t('jobs.createFirst')}
                </Button>
              </Link>
            }
          />
        </Card>
      ) : (
        <div className="space-y-4">
          {data.results.map((job: JobCard) => {
            const statusConfig = STATUS_CONFIG[job.status] || STATUS_CONFIG.pending
            return (
              <Link key={job.id} to={`/jobs/${job.id}`}>
                <Card 
                  hover 
                  padding="md" 
                  className={`border-l-4 ${PRIORITY_STYLES[job.priority] || PRIORITY_STYLES.low}`}
                >
                  <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-4">
                    <div className="flex-1 min-w-0">
                      {/* Job header */}
                      <div className="flex flex-wrap items-center gap-2 mb-2">
                        <span className="font-mono text-sm font-bold text-primary-600 dark:text-primary-400">
                          {job.job_number}
                        </span>
                        <Badge variant={statusConfig.variant} size="sm">
                          {t(`jobs.statuses.${job.status}`)}
                        </Badge>
                        {job.priority === 'urgent' && (
                          <Badge variant="danger" size="sm">
                            <FireIcon className="h-3 w-3 mr-1" />
                            {t('jobs.urgent')}
                          </Badge>
                        )}
                        {job.priority === 'high' && (
                          <Badge variant="warning" size="sm">
                            {t('jobs.highPriority')}
                          </Badge>
                        )}
                      </div>
                      
                      {/* Vehicle & Customer */}
                      <h3 className="text-base font-semibold text-gray-900 dark:text-white truncate">
                        {job.vehicle_display}
                      </h3>
                      <p className="text-sm text-gray-500 dark:text-gray-400">
                        {job.customer_name}
                      </p>

                      {/* Request */}
                      {job.customer_request && (
                        <p className="mt-2 text-sm text-gray-600 dark:text-gray-300 line-clamp-2">
                          {job.customer_request}
                        </p>
                      )}

                      {/* Meta info */}
                      <div className="mt-3 flex flex-wrap items-center gap-4 text-sm text-gray-500 dark:text-gray-400">
                        {job.assigned_bay_name && (
                          <span className="flex items-center gap-1.5">
                            <MapPinIcon className="h-4 w-4" />
                            {job.assigned_bay_name}
                          </span>
                        )}
                        {job.estimated_hours && (
                          <span className="flex items-center gap-1.5">
                            <ClockIcon className="h-4 w-4" />
                            {job.estimated_hours}h
                          </span>
                        )}
                        {job.promised_date && (
                          <span className="flex items-center gap-1.5">
                            <CalendarDaysIcon className="h-4 w-4" />
                            {new Date(job.promised_date).toLocaleDateString()}
                          </span>
                        )}
                      </div>
                    </div>

                    {/* Right side info */}
                    <div className="flex-shrink-0 text-right">
                      <div className="text-xs text-gray-400 dark:text-gray-500">
                        {new Date(job.created_at).toLocaleDateString()}
                      </div>
                      {job.total_amount && (
                        <div className="mt-1 text-lg font-bold text-gray-900 dark:text-white">
                          {job.total_amount.toLocaleString()} <span className="text-sm font-normal text-gray-500">AED</span>
                        </div>
                      )}
                    </div>
                  </div>
                </Card>
              </Link>
            )
          })}
        </div>
      )}

      {/* Pagination */}
      {data && data.count > 20 && (
        <div className="flex justify-center items-center gap-4">
          <Button
            variant="outline"
            disabled={!data.previous}
            onClick={() => {
              const current = Number(searchParams.get('page')) || 1
              setSearchParams({ ...Object.fromEntries(searchParams), page: String(current - 1) })
            }}
          >
            {t('common.previous')}
          </Button>
          <span className="text-sm text-gray-600 dark:text-gray-400">
            {t('common.page')} {Number(searchParams.get('page')) || 1} {t('common.of')} {Math.ceil(data.count / 20)}
          </span>
          <Button
            variant="outline"
            disabled={!data.next}
            onClick={() => {
              const current = Number(searchParams.get('page')) || 1
              setSearchParams({ ...Object.fromEntries(searchParams), page: String(current + 1) })
            }}
          >
            {t('common.next')}
          </Button>
        </div>
      )}
    </div>
  )
}

export default JobListPage
