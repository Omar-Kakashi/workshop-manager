import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Link, useSearchParams } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { jobService } from '@/services/api'
import { Button, Input, Card } from '@/components/ui'
import type { JobCard } from '@/types'

const STATUS_COLORS: Record<string, { bg: string; text: string }> = {
  pending: { bg: 'bg-gray-100', text: 'text-gray-700' },
  checked_in: { bg: 'bg-blue-100', text: 'text-blue-700' },
  pre_inspection: { bg: 'bg-purple-100', text: 'text-purple-700' },
  quote_sent: { bg: 'bg-yellow-100', text: 'text-yellow-700' },
  waiting_approval: { bg: 'bg-orange-100', text: 'text-orange-700' },
  approved: { bg: 'bg-green-100', text: 'text-green-700' },
  parts_ordering: { bg: 'bg-indigo-100', text: 'text-indigo-700' },
  waiting_parts: { bg: 'bg-amber-100', text: 'text-amber-700' },
  in_progress: { bg: 'bg-blue-200', text: 'text-blue-800' },
  work_completed: { bg: 'bg-teal-100', text: 'text-teal-700' },
  quality_check: { bg: 'bg-cyan-100', text: 'text-cyan-700' },
  ready: { bg: 'bg-emerald-100', text: 'text-emerald-700' },
  delivered: { bg: 'bg-green-200', text: 'text-green-800' },
  on_hold: { bg: 'bg-red-100', text: 'text-red-700' },
  cancelled: { bg: 'bg-gray-300', text: 'text-gray-700' },
}

const PRIORITY_COLORS: Record<string, string> = {
  low: 'border-l-gray-400',
  medium: 'border-l-yellow-400',
  high: 'border-l-orange-500',
  urgent: 'border-l-red-500',
}

const JobListPage = () => {
  const { t } = useTranslation()
  const [searchParams, setSearchParams] = useSearchParams()
  const [searchTerm, setSearchTerm] = useState(searchParams.get('search') || '')
  const [statusFilter, setStatusFilter] = useState(searchParams.get('status') || '')

  const { data, isLoading, error } = useQuery({
    queryKey: ['jobs', searchParams.toString()],
    queryFn: () => jobService.getAll({
      search: searchParams.get('search') || undefined,
      status: searchParams.get('status') || undefined,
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
    setStatusFilter(status)
    const params: Record<string, string> = { page: '1' }
    if (searchTerm) params.search = searchTerm
    if (status) params.status = status
    setSearchParams(params)
  }

  if (error) {
    return (
      <div className="p-6">
        <div className="bg-red-50 text-red-600 p-4 rounded-lg">
          {t('common.error')}: {(error as Error).message}
        </div>
      </div>
    )
  }

  const statuses = [
    'pending', 'checked_in', 'pre_inspection', 'quote_sent', 'waiting_approval',
    'approved', 'parts_ordering', 'waiting_parts', 'in_progress', 'work_completed',
    'quality_check', 'ready', 'delivered', 'on_hold', 'cancelled'
  ]

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">{t('jobs.title')}</h1>
          <p className="text-gray-500">{t('jobs.subtitle')}</p>
        </div>
        <div className="flex gap-2">
          <Link to="/dashboard/gantt">
            <Button variant="outline">📊 {t('jobs.ganttView')}</Button>
          </Link>
          <Link to="/jobs/new">
            <Button>{t('jobs.createJob')}</Button>
          </Link>
        </div>
      </div>

      {/* Filters */}
      <Card>
        <form onSubmit={handleSearch} className="flex flex-wrap gap-4">
          <Input
            placeholder={t('jobs.searchPlaceholder')}
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="flex-1 min-w-[200px]"
          />
          <select
            value={statusFilter}
            onChange={(e) => handleStatusChange(e.target.value)}
            className="border border-gray-300 rounded-lg px-3 py-2 min-w-[150px]"
          >
            <option value="">{t('jobs.allStatuses')}</option>
            {statuses.map((status) => (
              <option key={status} value={status}>
                {t(`jobs.statuses.${status}`)}
              </option>
            ))}
          </select>
          <Button type="submit">{t('common.search')}</Button>
        </form>
      </Card>

      {/* Status quick filters */}
      <div className="flex flex-wrap gap-2">
        <button
          onClick={() => handleStatusChange('')}
          className={`px-3 py-1 text-sm rounded-full transition-colors ${
            !statusFilter ? 'bg-primary-600 text-white' : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
          }`}
        >
          {t('common.all')} ({data?.count || 0})
        </button>
        {['in_progress', 'waiting_approval', 'quality_check', 'ready'].map((status) => (
          <button
            key={status}
            onClick={() => handleStatusChange(status)}
            className={`px-3 py-1 text-sm rounded-full transition-colors ${
              statusFilter === status
                ? `${STATUS_COLORS[status].bg} ${STATUS_COLORS[status].text} ring-2 ring-offset-1 ring-primary-500`
                : `${STATUS_COLORS[status].bg} ${STATUS_COLORS[status].text} hover:ring-2 hover:ring-offset-1 hover:ring-gray-300`
            }`}
          >
            {t(`jobs.statuses.${status}`)}
          </button>
        ))}
      </div>

      {/* Job List */}
      {isLoading ? (
        <div className="flex justify-center py-12">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600" />
        </div>
      ) : (
        <div className="space-y-4">
          {data?.results?.map((job: JobCard) => (
            <Link key={job.id} to={`/jobs/${job.id}`}>
              <Card className={`hover:shadow-lg transition-shadow cursor-pointer border-l-4 ${PRIORITY_COLORS[job.priority]}`}>
                <div className="flex items-start justify-between">
                  <div className="flex-1">
                    <div className="flex items-center gap-3">
                      <span className="font-mono font-bold text-primary-600">
                        {job.job_number}
                      </span>
                      <span className={`px-2 py-0.5 text-xs font-medium rounded-full ${STATUS_COLORS[job.status]?.bg} ${STATUS_COLORS[job.status]?.text}`}>
                        {t(`jobs.statuses.${job.status}`)}
                      </span>
                      {job.priority === 'urgent' && (
                        <span className="px-2 py-0.5 text-xs font-medium rounded-full bg-red-500 text-white">
                          🔥 {t('jobs.urgent')}
                        </span>
                      )}
                    </div>
                    
                    <div className="mt-2">
                      <h3 className="font-semibold text-gray-900">
                        {job.vehicle_display}
                      </h3>
                      <p className="text-sm text-gray-500">{job.customer_name}</p>
                    </div>

                    {job.customer_request && (
                      <p className="mt-2 text-sm text-gray-600 line-clamp-2">
                        {job.customer_request}
                      </p>
                    )}

                    <div className="mt-3 flex flex-wrap items-center gap-4 text-sm text-gray-500">
                      {job.assigned_bay_name && (
                        <span className="flex items-center gap-1">
                          🔧 {job.assigned_bay_name}
                        </span>
                      )}
                      {job.estimated_hours && (
                        <span className="flex items-center gap-1">
                          ⏱️ {job.estimated_hours}h
                        </span>
                      )}
                      {job.promised_date && (
                        <span className="flex items-center gap-1">
                          📅 {new Date(job.promised_date).toLocaleDateString()}
                        </span>
                      )}
                    </div>
                  </div>

                  <div className="text-right text-sm">
                    <div className="text-gray-500">
                      {new Date(job.created_at).toLocaleDateString()}
                    </div>
                    {job.total_amount && (
                      <div className="font-semibold text-gray-900 mt-1">
                        {job.total_amount.toLocaleString()} AED
                      </div>
                    )}
                  </div>
                </div>
              </Card>
            </Link>
          ))}
        </div>
      )}

      {/* Empty state */}
      {!isLoading && data?.results?.length === 0 && (
        <Card className="text-center py-12">
          <div className="text-6xl mb-4">🔧</div>
          <h3 className="text-lg font-medium text-gray-900">{t('jobs.noJobs')}</h3>
          <p className="text-gray-500 mt-1">{t('jobs.noJobsDesc')}</p>
          <Link to="/jobs/new">
            <Button className="mt-4">{t('jobs.createFirst')}</Button>
          </Link>
        </Card>
      )}

      {/* Pagination */}
      {data && data.count > 20 && (
        <div className="flex justify-center gap-2">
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
          <span className="px-4 py-2 text-gray-600">
            {t('common.page')} {Number(searchParams.get('page')) || 1}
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
