import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useParams, Link } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { jobService, quoteService } from '@/services/api'
import { Button, Card } from '@/components/ui'
import type { Quote, TimeEntry, JobStatus } from '@/types'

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

// Status workflow - what can transition to what
const STATUS_TRANSITIONS: Record<string, string[]> = {
  pending: ['checked_in', 'cancelled'],
  checked_in: ['pre_inspection', 'quote_sent', 'cancelled'],
  pre_inspection: ['quote_sent', 'cancelled'],
  quote_sent: ['waiting_approval', 'cancelled'],
  waiting_approval: ['approved', 'on_hold', 'cancelled'],
  approved: ['parts_ordering', 'in_progress'],
  parts_ordering: ['waiting_parts', 'in_progress'],
  waiting_parts: ['in_progress', 'on_hold'],
  in_progress: ['work_completed', 'waiting_parts', 'on_hold'],
  work_completed: ['quality_check'],
  quality_check: ['ready', 'in_progress'], // back to in_progress if QC fails
  ready: ['delivered'],
  delivered: [],
  on_hold: ['in_progress', 'waiting_approval', 'cancelled'],
  cancelled: [],
}

const JobDetailPage = () => {
  const { t } = useTranslation()
  const { id } = useParams<{ id: string }>()
  const queryClient = useQueryClient()
  const [showStatusModal, setShowStatusModal] = useState(false)

  const { data: job, isLoading, error } = useQuery({
    queryKey: ['job', id],
    queryFn: () => jobService.get(id!),
    enabled: !!id,
  })

  const { data: history } = useQuery({
    queryKey: ['job-history', id],
    queryFn: () => jobService.getHistory(id!),
    enabled: !!id,
  })

  const { data: quotesData } = useQuery({
    queryKey: ['job-quotes', id],
    queryFn: () => quoteService.list({ job: id }),
    enabled: !!id,
  })

  const quotes = quotesData?.results || []
  const timeEntries = history?.time_entries || []

  const updateStatusMutation = useMutation({
    mutationFn: ({ status, notes }: { status: string; notes?: string }) =>
      jobService.updateStatus(id!, status as JobStatus, notes),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['job', id] })
      setShowStatusModal(false)
    },
  })

  const clockInMutation = useMutation({
    mutationFn: (technicianId: string) => jobService.clockIn(id!, technicianId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['job-history', id] })
    },
  })

  const clockOutMutation = useMutation({
    mutationFn: (entryId: string) => jobService.clockOut(id!, entryId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['job-history', id] })
    },
  })

  if (isLoading) {
    return (
      <div className="flex justify-center py-12">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600" />
      </div>
    )
  }

  if (error || !job) {
    return (
      <div className="p-6">
        <div className="bg-red-50 text-red-600 p-4 rounded-lg">
          {t('jobs.notFound')}
        </div>
      </div>
    )
  }

  const activeTimeEntry = timeEntries.find((te: TimeEntry) => !te.clock_out)
  const primaryTechnicianId = job.assigned_technicians?.[0]
  const nextStatuses = STATUS_TRANSITIONS[job.status] || []

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div className="flex justify-between items-start">
        <div>
          <div className="flex items-center gap-2 text-sm text-gray-500 mb-2">
            <Link to="/jobs" className="hover:text-primary-600">
              {t('jobs.title')}
            </Link>
            <span>/</span>
            <span>{job.job_number}</span>
          </div>
          <div className="flex items-center gap-4">
            <h1 className="text-2xl font-bold text-gray-900 font-mono">
              {job.job_number}
            </h1>
            <span className={`px-3 py-1 text-sm font-medium rounded-full ${STATUS_COLORS[job.status]?.bg} ${STATUS_COLORS[job.status]?.text}`}>
              {t(`jobs.statuses.${job.status}`)}
            </span>
            {job.priority === 'urgent' && (
              <span className="px-3 py-1 text-sm font-medium rounded-full bg-red-500 text-white">
                🔥 {t('jobs.urgent')}
              </span>
            )}
          </div>
        </div>

        <div className="flex gap-2">
          {/* Time tracking */}
          {activeTimeEntry ? (
            <Button
              variant="danger"
              onClick={() => clockOutMutation.mutate(activeTimeEntry.id)}
              disabled={clockOutMutation.isPending}
            >
              ⏹️ {t('jobs.clockOut')}
            </Button>
          ) : (
            <Button
              variant="outline"
              onClick={() => primaryTechnicianId && clockInMutation.mutate(primaryTechnicianId)}
              disabled={clockInMutation.isPending || job.status === 'delivered' || !primaryTechnicianId}
            >
              ⏱️ {t('jobs.clockIn')}
            </Button>
          )}

          {/* Status change */}
          {nextStatuses.length > 0 && (
            <Button onClick={() => setShowStatusModal(true)}>
              {t('jobs.updateStatus')}
            </Button>
          )}

          {/* Print */}
          <Button variant="outline" onClick={() => window.print()}>
            🖨️ {t('common.print')}
          </Button>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Main Info */}
        <div className="lg:col-span-2 space-y-6">
          {/* Vehicle & Customer */}
          <Card>
            <div className="grid grid-cols-2 gap-6">
              <div>
                <h3 className="text-sm font-medium text-gray-500 mb-2">{t('jobs.vehicle')}</h3>
                <Link to={`/vehicles/${job.vehicle}`} className="text-lg font-semibold text-primary-600 hover:underline">
                  {job.vehicle_display}
                </Link>
                <p className="text-sm text-gray-500 mt-1">
                  {t('vehicles.mileageIn')}: {job.current_mileage_in?.toLocaleString() || '-'} km
                </p>
              </div>
              <div>
                <h3 className="text-sm font-medium text-gray-500 mb-2">{t('jobs.customer')}</h3>
                <Link to={`/customers/${job.customer}`} className="text-lg font-semibold text-primary-600 hover:underline">
                  {job.customer_name}
                </Link>
              </div>
            </div>
          </Card>

          {/* Customer Request & Diagnosis */}
          <Card>
            <h2 className="text-lg font-semibold mb-4">{t('jobs.details')}</h2>
            
            <div className="space-y-4">
              <div>
                <h3 className="text-sm font-medium text-gray-500 mb-1">{t('jobs.customerRequest')}</h3>
                <p className="text-gray-900">{job.customer_request || t('common.notProvided')}</p>
              </div>

              {job.diagnosis && (
                <div>
                  <h3 className="text-sm font-medium text-gray-500 mb-1">{t('jobs.diagnosis')}</h3>
                  <p className="text-gray-900">{job.diagnosis}</p>
                </div>
              )}

              {job.notes && (
                <div>
                  <h3 className="text-sm font-medium text-gray-500 mb-1">{t('common.notes')}</h3>
                  <p className="text-gray-900">{job.notes}</p>
                </div>
              )}
            </div>
          </Card>

          {/* Quotes */}
          <Card>
            <div className="flex justify-between items-center mb-4">
              <h2 className="text-lg font-semibold">{t('quotes.title')}</h2>
              <Link to={`/quotes/new?job=${id}`}>
                <Button size="sm">{t('quotes.create')}</Button>
              </Link>
            </div>

            {quotes?.length > 0 ? (
              <div className="space-y-3">
                {quotes.map((quote: Quote) => (
                  <Link key={quote.id} to={`/quotes/${quote.id}`}>
                    <div className="flex items-center justify-between p-3 border border-gray-200 rounded-lg hover:bg-gray-50">
                      <div>
                        <span className="font-mono font-medium">{quote.quote_number}</span>
                        <span className={`ml-2 px-2 py-0.5 text-xs rounded-full ${
                          quote.status === 'approved' ? 'bg-green-100 text-green-700' :
                          quote.status === 'rejected' ? 'bg-red-100 text-red-700' :
                          quote.status === 'sent' ? 'bg-yellow-100 text-yellow-700' :
                          'bg-gray-100 text-gray-700'
                        }`}>
                          {t(`quotes.statuses.${quote.status}`)}
                        </span>
                      </div>
                      <span className="font-semibold">{quote.total?.toLocaleString()} AED</span>
                    </div>
                  </Link>
                ))}
              </div>
            ) : (
              <div className="text-center py-6 text-gray-500">
                {t('quotes.noQuotes')}
              </div>
            )}
          </Card>

          {/* Time Entries */}
          <Card>
            <h2 className="text-lg font-semibold mb-4">{t('jobs.timeEntries')}</h2>
            
            {timeEntries.length > 0 ? (
              <div className="space-y-2">
                {timeEntries.map((entry: TimeEntry) => (
                  <div key={entry.id} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                    <div>
                      <span className="font-medium">{entry.technician_name}</span>
                      <span className="text-sm text-gray-500 ml-2">
                        {new Date(entry.clock_in).toLocaleString()}
                        {entry.clock_out && ` - ${new Date(entry.clock_out).toLocaleTimeString()}`}
                      </span>
                    </div>
                    <div className="flex items-center gap-2">
                      {entry.duration_minutes ? (
                        <span className="font-mono text-sm">
                          {Math.floor(entry.duration_minutes / 60)}h {entry.duration_minutes % 60}m
                        </span>
                      ) : (
                        <span className="text-green-600 font-medium animate-pulse">
                          ⏱️ {t('jobs.inProgress')}
                        </span>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div className="text-center py-6 text-gray-500">
                {t('jobs.noTimeEntries')}
              </div>
            )}
          </Card>
        </div>

        {/* Sidebar */}
        <div className="space-y-6">
          {/* Quick Info */}
          <Card>
            <h2 className="text-lg font-semibold mb-4">{t('jobs.info')}</h2>
            <dl className="space-y-3">
              <div className="flex justify-between">
                <dt className="text-gray-500">{t('jobs.priority')}:</dt>
                <dd className={`font-medium ${
                  job.priority === 'urgent' ? 'text-red-600' :
                  job.priority === 'high' ? 'text-orange-600' :
                  'text-gray-900'
                }`}>
                  {t(`jobs.priorities.${job.priority}`)}
                </dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-gray-500">{t('jobs.serviceType')}:</dt>
                <dd className="font-medium">{job.service_type_name || '-'}</dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-gray-500">{t('jobs.bay')}:</dt>
                <dd className="font-medium">{job.bay_assignments?.[0]?.bay_name || t('common.notAssigned')}</dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-gray-500">{t('jobs.estimatedHours')}:</dt>
                <dd className="font-medium">{job.estimated_hours || '-'} h</dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-gray-500">{t('jobs.actualHours')}:</dt>
                <dd className="font-medium">{job.actual_hours || '-'} h</dd>
              </div>
            </dl>
          </Card>

          {/* Dates */}
          <Card>
            <h2 className="text-lg font-semibold mb-4">{t('jobs.dates')}</h2>
            <dl className="space-y-3">
              <div className="flex justify-between">
                <dt className="text-gray-500">{t('jobs.created')}:</dt>
                <dd className="font-medium">{new Date(job.created_at).toLocaleDateString()}</dd>
              </div>
              {job.checked_in_at && (
                <div className="flex justify-between">
                  <dt className="text-gray-500">{t('jobs.checkedIn')}:</dt>
                  <dd className="font-medium">{new Date(job.checked_in_at).toLocaleDateString()}</dd>
                </div>
              )}
              {job.promised_date && (
                <div className="flex justify-between">
                  <dt className="text-gray-500">{t('jobs.promisedDate')}:</dt>
                  <dd className={`font-medium ${new Date(job.promised_date) < new Date() && job.status !== 'delivered' ? 'text-red-600' : ''}`}>
                    {new Date(job.promised_date).toLocaleDateString()}
                  </dd>
                </div>
              )}
              {job.actual_completion && (
                <div className="flex justify-between">
                  <dt className="text-gray-500">{t('jobs.completed')}:</dt>
                  <dd className="font-medium">{new Date(job.actual_completion).toLocaleDateString()}</dd>
                </div>
              )}
            </dl>
          </Card>

          {/* Actions */}
          <Card>
            <h2 className="text-lg font-semibold mb-4">{t('common.actions')}</h2>
            <div className="space-y-2">
              <Link to={`/jobs/${id}/inspection`} className="block">
                <Button variant="outline" className="w-full justify-start">
                  🔍 {t('jobs.viewInspection')}
                </Button>
              </Link>
              <Link to={`/jobs/${id}/qc`} className="block">
                <Button variant="outline" className="w-full justify-start">
                  ✅ {t('jobs.qualityCheck')}
                </Button>
              </Link>
              <Link to={`/invoices/new?job=${id}`} className="block">
                <Button variant="outline" className="w-full justify-start">
                  📄 {t('jobs.createInvoice')}
                </Button>
              </Link>
            </div>
          </Card>
        </div>
      </div>

      {/* Status Change Modal */}
      {showStatusModal && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
          <Card className="w-full max-w-md">
            <h3 className="text-lg font-semibold mb-4">{t('jobs.updateStatus')}</h3>
            <div className="space-y-2">
              {nextStatuses.map((status) => (
                <button
                  key={status}
                  onClick={() => updateStatusMutation.mutate({ status })}
                  disabled={updateStatusMutation.isPending}
                  className={`w-full p-3 text-left rounded-lg border transition-colors hover:border-primary-500 ${STATUS_COLORS[status]?.bg}`}
                >
                  <span className={`font-medium ${STATUS_COLORS[status]?.text}`}>
                    {t(`jobs.statuses.${status}`)}
                  </span>
                </button>
              ))}
            </div>
            <div className="flex justify-end mt-4">
              <Button variant="outline" onClick={() => setShowStatusModal(false)}>
                {t('common.cancel')}
              </Button>
            </div>
          </Card>
        </div>
      )}
    </div>
  )
}

export default JobDetailPage
