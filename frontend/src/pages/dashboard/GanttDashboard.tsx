import { useState, useMemo } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { dashboardService, jobService } from '@/services/api'
import { Button, Card } from '@/components/ui'
import type { GanttJob, GanttBay, GanttTechnician } from '@/types'

// Constants
const HOUR_WIDTH = 60 // pixels per hour
const ROW_HEIGHT = 50
const START_HOUR = 7 // 7 AM
const END_HOUR = 19 // 7 PM
const TOTAL_HOURS = END_HOUR - START_HOUR

const STATUS_COLORS: Record<string, string> = {
  pending: '#9CA3AF',
  checked_in: '#3B82F6',
  pre_inspection: '#8B5CF6',
  quote_sent: '#F59E0B',
  waiting_approval: '#F97316',
  approved: '#10B981',
  parts_ordering: '#6366F1',
  waiting_parts: '#D97706',
  in_progress: '#2563EB',
  work_completed: '#14B8A6',
  quality_check: '#06B6D4',
  ready: '#059669',
  delivered: '#22C55E',
  on_hold: '#EF4444',
  cancelled: '#6B7280',
}

const GanttDashboard = () => {
  const { t } = useTranslation()
  const queryClient = useQueryClient()
  const [selectedDate, setSelectedDate] = useState(new Date().toISOString().split('T')[0])
  const [viewMode, setViewMode] = useState<'bays' | 'technicians'>('bays')
  const [draggedJob, setDraggedJob] = useState<GanttJob | null>(null)

  // Fetch Gantt data
  const { data: ganttData, isLoading } = useQuery({
    queryKey: ['gantt-data', selectedDate],
    queryFn: () => dashboardService.getGanttData({ date: selectedDate }),
  })

  // Fetch unassigned jobs
  const { data: unassignedJobs } = useQuery({
    queryKey: ['unassigned-jobs'],
    queryFn: () => jobService.getAll({ status: 'approved', assigned_bay: '' }),
  })

  // Assign job mutation
  const assignMutation = useMutation({
    mutationFn: ({ jobId, bayId, technicianId, startTime }: { 
      jobId: string
      bayId?: string
      technicianId?: string
      startTime: string 
    }) => {
      if (bayId) {
        return jobService.assignBay(jobId, bayId, startTime)
      }
      if (technicianId) {
        return jobService.assignTechnician(jobId, technicianId)
      }
      return Promise.reject('No assignment target')
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['gantt-data'] })
      queryClient.invalidateQueries({ queryKey: ['unassigned-jobs'] })
    },
  })

  // Generate time slots
  const timeSlots = useMemo(() => {
    const slots = []
    for (let hour = START_HOUR; hour <= END_HOUR; hour++) {
      slots.push({
        hour,
        label: `${hour.toString().padStart(2, '0')}:00`,
      })
    }
    return slots
  }, [])

  // Calculate job position on timeline
  const getJobPosition = (job: GanttJob) => {
    const start = new Date(job.start_time)
    const end = new Date(job.end_time)
    
    const startHour = start.getHours() + start.getMinutes() / 60
    const endHour = end.getHours() + end.getMinutes() / 60
    
    const left = Math.max(0, (startHour - START_HOUR)) * HOUR_WIDTH
    const width = Math.min((endHour - startHour) * HOUR_WIDTH, (TOTAL_HOURS - (startHour - START_HOUR)) * HOUR_WIDTH)
    
    return { left, width: Math.max(width, 40) }
  }

  // Handle drag start
  const handleDragStart = (job: GanttJob) => {
    setDraggedJob(job)
  }

  // Handle drop on bay/technician
  const handleDrop = (targetId: string, type: 'bay' | 'technician', hourOffset: number) => {
    if (!draggedJob) return

    const startTime = new Date(selectedDate)
    startTime.setHours(START_HOUR + hourOffset, 0, 0, 0)

    assignMutation.mutate({
      jobId: draggedJob.id,
      bayId: type === 'bay' ? targetId : undefined,
      technicianId: type === 'technician' ? targetId : undefined,
      startTime: startTime.toISOString(),
    })

    setDraggedJob(null)
  }

  const bays: GanttBay[] = ganttData?.bays || []
  const technicians: GanttTechnician[] = ganttData?.technicians || []
  const resources = viewMode === 'bays' ? bays : technicians

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">{t('gantt.title')}</h1>
          <p className="text-gray-500">{t('gantt.subtitle')}</p>
        </div>
        <div className="flex items-center gap-4">
          <input
            type="date"
            value={selectedDate}
            onChange={(e) => setSelectedDate(e.target.value)}
            className="border border-gray-300 rounded-lg px-3 py-2"
          />
          <div className="flex border border-gray-300 rounded-lg overflow-hidden">
            <button
              onClick={() => setViewMode('bays')}
              className={`px-4 py-2 text-sm font-medium ${
                viewMode === 'bays'
                  ? 'bg-primary-600 text-white'
                  : 'bg-white text-gray-700 hover:bg-gray-50'
              }`}
            >
              🔧 {t('gantt.bays')}
            </button>
            <button
              onClick={() => setViewMode('technicians')}
              className={`px-4 py-2 text-sm font-medium ${
                viewMode === 'technicians'
                  ? 'bg-primary-600 text-white'
                  : 'bg-white text-gray-700 hover:bg-gray-50'
              }`}
            >
              👨‍🔧 {t('gantt.technicians')}
            </button>
          </div>
        </div>
      </div>

      {/* Legend */}
      <Card className="p-3">
        <div className="flex flex-wrap gap-3 text-xs">
          {Object.entries(STATUS_COLORS).slice(0, 8).map(([status, color]) => (
            <div key={status} className="flex items-center gap-1">
              <div
                className="w-3 h-3 rounded"
                style={{ backgroundColor: color }}
              />
              <span className="text-gray-600">{t(`jobs.statuses.${status}`)}</span>
            </div>
          ))}
        </div>
      </Card>

      <div className="flex gap-6">
        {/* Gantt Chart */}
        <Card className="flex-1 overflow-hidden">
          {isLoading ? (
            <div className="flex justify-center py-12">
              <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600" />
            </div>
          ) : (
            <div className="overflow-x-auto">
              {/* Time header */}
              <div className="flex border-b border-gray-200 bg-gray-50 sticky top-0 z-10">
                <div className="w-48 flex-shrink-0 px-4 py-3 font-medium text-gray-700 border-r border-gray-200">
                  {viewMode === 'bays' ? t('gantt.bay') : t('gantt.technician')}
                </div>
                <div className="flex">
                  {timeSlots.map((slot) => (
                    <div
                      key={slot.hour}
                      className="flex-shrink-0 px-2 py-3 text-center text-sm text-gray-500 border-r border-gray-100"
                      style={{ width: HOUR_WIDTH }}
                    >
                      {slot.label}
                    </div>
                  ))}
                </div>
              </div>

              {/* Resource rows */}
              <div>
                {resources.map((resource) => (
                  <div
                    key={resource.id}
                    className="flex border-b border-gray-100 hover:bg-gray-50"
                    onDragOver={(e) => e.preventDefault()}
                    onDrop={(e) => {
                      const rect = e.currentTarget.getBoundingClientRect()
                      const x = e.clientX - rect.left - 192 // 192 = resource name width
                      const hourOffset = Math.floor(x / HOUR_WIDTH)
                      handleDrop(resource.id, viewMode === 'bays' ? 'bay' : 'technician', hourOffset)
                    }}
                  >
                    {/* Resource name */}
                    <div className="w-48 flex-shrink-0 px-4 py-3 border-r border-gray-200 bg-white">
                      <div className="font-medium text-gray-900">{resource.name}</div>
                      {'bay_type_name' in resource && (
                        <div className="text-xs text-gray-500">{resource.bay_type_name}</div>
                      )}
                      {'skill_level' in resource && (
                        <div className="text-xs text-gray-500">{t(`common.${resource.skill_level}`)}</div>
                      )}
                    </div>

                    {/* Timeline */}
                    <div
                      className="relative"
                      style={{
                        width: TOTAL_HOURS * HOUR_WIDTH,
                        height: ROW_HEIGHT,
                      }}
                    >
                      {/* Grid lines */}
                      {timeSlots.map((slot) => (
                        <div
                          key={slot.hour}
                          className="absolute top-0 bottom-0 border-r border-gray-100"
                          style={{ left: (slot.hour - START_HOUR) * HOUR_WIDTH }}
                        />
                      ))}

                      {/* Jobs */}
                      {resource.jobs?.map((job: GanttJob) => {
                        const { left, width } = getJobPosition(job)
                        return (
                          <Link
                            key={job.id}
                            to={`/jobs/${job.id}`}
                            draggable
                            onDragStart={() => handleDragStart(job)}
                            className="absolute top-1 bottom-1 rounded-md px-2 py-1 text-xs text-white overflow-hidden cursor-move hover:ring-2 hover:ring-offset-1 hover:ring-primary-400 transition-shadow"
                            style={{
                              left,
                              width,
                              backgroundColor: STATUS_COLORS[job.status] || '#6B7280',
                            }}
                            title={`${job.job_number} - ${job.vehicle_display}\n${job.customer_name}`}
                          >
                            <div className="font-medium truncate">{job.job_number}</div>
                            <div className="truncate opacity-90">{job.vehicle_display}</div>
                          </Link>
                        )
                      })}

                      {/* Current time indicator */}
                      {selectedDate === new Date().toISOString().split('T')[0] && (
                        <div
                          className="absolute top-0 bottom-0 w-0.5 bg-red-500 z-20"
                          style={{
                            left: (new Date().getHours() + new Date().getMinutes() / 60 - START_HOUR) * HOUR_WIDTH,
                          }}
                        >
                          <div className="absolute -top-1 -left-1 w-2 h-2 bg-red-500 rounded-full" />
                        </div>
                      )}
                    </div>
                  </div>
                ))}

                {resources.length === 0 && (
                  <div className="text-center py-12 text-gray-500">
                    {viewMode === 'bays' ? t('gantt.noBays') : t('gantt.noTechnicians')}
                  </div>
                )}
              </div>
            </div>
          )}
        </Card>

        {/* Unassigned Jobs Panel */}
        <Card className="w-80 flex-shrink-0">
          <h2 className="text-lg font-semibold mb-4">
            📋 {t('gantt.pendingJobs')}
          </h2>
          
          <div className="space-y-3 max-h-[600px] overflow-y-auto">
            {unassignedJobs?.results?.map((job: GanttJob) => (
              <div
                key={job.id}
                draggable
                onDragStart={() => handleDragStart(job)}
                className="p-3 border border-gray-200 rounded-lg cursor-move hover:border-primary-400 hover:shadow-sm transition-all"
              >
                <div className="flex items-start justify-between">
                  <div>
                    <div className="font-mono font-medium text-primary-600">
                      {job.job_number}
                    </div>
                    <div className="text-sm text-gray-900 mt-1">
                      {job.vehicle_display}
                    </div>
                    <div className="text-xs text-gray-500">
                      {job.customer_name}
                    </div>
                  </div>
                  <div className="text-right">
                    <div className="text-xs text-gray-500">
                      {job.estimated_hours ? `${job.estimated_hours}h` : '-'}
                    </div>
                    {job.priority === 'urgent' && (
                      <span className="text-xs bg-red-100 text-red-600 px-1.5 py-0.5 rounded">
                        🔥
                      </span>
                    )}
                  </div>
                </div>
                {job.customer_request && (
                  <p className="text-xs text-gray-500 mt-2 line-clamp-2">
                    {job.customer_request}
                  </p>
                )}
              </div>
            ))}

            {(!unassignedJobs?.results || unassignedJobs.results.length === 0) && (
              <div className="text-center py-8 text-gray-500">
                <div className="text-3xl mb-2">✅</div>
                {t('gantt.allAssigned')}
              </div>
            )}
          </div>

          <Link to="/jobs/new" className="block mt-4">
            <Button variant="outline" className="w-full">
              + {t('jobs.createJob')}
            </Button>
          </Link>
        </Card>
      </div>

      {/* Summary Stats */}
      <div className="grid grid-cols-4 gap-4">
        <Card className="text-center p-4">
          <div className="text-3xl font-bold text-primary-600">
            {ganttData?.stats?.total_jobs || 0}
          </div>
          <div className="text-sm text-gray-500">{t('gantt.totalJobs')}</div>
        </Card>
        <Card className="text-center p-4">
          <div className="text-3xl font-bold text-green-600">
            {ganttData?.stats?.in_progress || 0}
          </div>
          <div className="text-sm text-gray-500">{t('gantt.inProgress')}</div>
        </Card>
        <Card className="text-center p-4">
          <div className="text-3xl font-bold text-blue-600">
            {ganttData?.stats?.bays_occupied || 0}/{bays.length}
          </div>
          <div className="text-sm text-gray-500">{t('gantt.baysOccupied')}</div>
        </Card>
        <Card className="text-center p-4">
          <div className="text-3xl font-bold text-purple-600">
            {ganttData?.stats?.techs_active || 0}/{technicians.length}
          </div>
          <div className="text-sm text-gray-500">{t('gantt.techsActive')}</div>
        </Card>
      </div>
    </div>
  )
}

export default GanttDashboard
