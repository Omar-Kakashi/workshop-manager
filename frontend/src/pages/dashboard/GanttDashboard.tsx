import { useState, useMemo, DragEvent } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { dashboardService, jobService } from '@/services/api'
import { Button, Card } from '@/components/ui'
import type { GanttDashboardData, PendingJobForAssignment, GanttBayData, GanttTechnicianData } from '@/types'

// Constants
const HOUR_WIDTH = 80 // pixels per hour - increased for better visibility
const ROW_HEIGHT = 60 // increased height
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

const PRIORITY_COLORS: Record<string, string> = {
  low: '#10B981',
  medium: '#F59E0B',
  high: '#F97316',
  urgent: '#EF4444',
}

const GanttDashboard = () => {
  const { t } = useTranslation()
  const queryClient = useQueryClient()
  const [selectedDate, setSelectedDate] = useState(new Date().toISOString().split('T')[0])
  const [viewMode, setViewMode] = useState<'bays' | 'technicians'>('bays')
  const [draggedJob, setDraggedJob] = useState<PendingJobForAssignment | null>(null)
  const [dropTarget, setDropTarget] = useState<{ id: string; hour: number } | null>(null)

  // Fetch Gantt data
  const { data: ganttData, isLoading, refetch } = useQuery<GanttDashboardData>({
    queryKey: ['gantt-data', selectedDate],
    queryFn: () => dashboardService.getGanttData(selectedDate),
  })

  // Assign job to bay mutation
  const assignBayMutation = useMutation({
    mutationFn: ({ jobId, bayId, startTime }: { 
      jobId: string
      bayId: string
      startTime: string 
    }) => jobService.assignBay(jobId, bayId, startTime),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['gantt-data'] })
      refetch()
    },
  })

  // Assign job to technician mutation
  const assignTechMutation = useMutation({
    mutationFn: ({ jobId, technicianId }: { 
      jobId: string
      technicianId: string
    }) => jobService.assignTechnician(jobId, technicianId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['gantt-data'] })
      refetch()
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

  // Calculate assignment position on timeline
  const getAssignmentPosition = (assignment: { start: string; end: string | null; estimated_hours?: number }) => {
    const start = new Date(assignment.start)
    const estimatedHours = assignment.estimated_hours || 2
    
    // If no end time, calculate based on estimated hours
    const endTime = assignment.end 
      ? new Date(assignment.end)
      : new Date(start.getTime() + estimatedHours * 60 * 60 * 1000)
    
    const startHour = start.getHours() + start.getMinutes() / 60
    const endHour = endTime.getHours() + endTime.getMinutes() / 60
    
    const left = Math.max(0, (startHour - START_HOUR)) * HOUR_WIDTH
    const width = Math.max((endHour - startHour) * HOUR_WIDTH, 60) // min 60px width
    
    return { left, width }
  }

  // Handle drag start from pending jobs
  const handleDragStart = (e: DragEvent<HTMLDivElement>, job: PendingJobForAssignment) => {
    setDraggedJob(job)
    e.dataTransfer.effectAllowed = 'move'
    e.dataTransfer.setData('text/plain', job.id)
  }

  // Handle drag over resource row
  const handleDragOver = (e: DragEvent<HTMLDivElement>, resourceId: string) => {
    e.preventDefault()
    e.dataTransfer.dropEffect = 'move'
    
    const rect = e.currentTarget.getBoundingClientRect()
    const x = e.clientX - rect.left - 192 // 192 = resource name width
    const hourOffset = Math.max(0, Math.floor(x / HOUR_WIDTH))
    
    setDropTarget({ id: resourceId, hour: START_HOUR + hourOffset })
  }

  // Handle drag leave
  const handleDragLeave = () => {
    setDropTarget(null)
  }

  // Handle drop on bay/technician
  const handleDrop = (e: DragEvent<HTMLDivElement>, targetId: string, type: 'bay' | 'technician') => {
    e.preventDefault()
    if (!draggedJob) return

    const rect = e.currentTarget.getBoundingClientRect()
    const x = e.clientX - rect.left - 192
    const hourOffset = Math.max(0, Math.floor(x / HOUR_WIDTH))

    const startTime = new Date(selectedDate)
    startTime.setHours(START_HOUR + hourOffset, 0, 0, 0)

    if (type === 'bay') {
      assignBayMutation.mutate({
        jobId: draggedJob.id,
        bayId: targetId,
        startTime: startTime.toISOString(),
      })
    } else {
      assignTechMutation.mutate({
        jobId: draggedJob.id,
        technicianId: targetId,
      })
    }

    setDraggedJob(null)
    setDropTarget(null)
  }

  // Handle drag end
  const handleDragEnd = () => {
    setDraggedJob(null)
    setDropTarget(null)
  }

  const bays: GanttBayData[] = ganttData?.bays || []
  const technicians: GanttTechnicianData[] = ganttData?.technicians || []
  const pendingJobs: PendingJobForAssignment[] = ganttData?.pending_jobs || []
  const resources: (GanttBayData | GanttTechnicianData)[] = viewMode === 'bays' ? bays : technicians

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
                {resources.map((resource) => {
                  const isDropping = dropTarget?.id === resource.id
                  const timeline = resource.timeline || []
                  
                  return (
                    <div
                      key={resource.id}
                      className={`flex border-b border-gray-100 transition-colors ${
                        isDropping ? 'bg-primary-50' : 'hover:bg-gray-50'
                      }`}
                      onDragOver={(e) => handleDragOver(e, resource.id)}
                      onDragLeave={handleDragLeave}
                      onDrop={(e) => handleDrop(e, resource.id, viewMode === 'bays' ? 'bay' : 'technician')}
                    >
                      {/* Resource name */}
                      <div className="w-48 flex-shrink-0 px-4 py-3 border-r border-gray-200 bg-white">
                        <div className="font-medium text-gray-900">{resource.name}</div>
                        {'type' in resource && (
                          <div className="text-xs text-gray-500">{(resource as GanttBayData).type}</div>
                        )}
                        {'skill_level' in resource && (
                          <div className="text-xs text-gray-500">{(resource as GanttTechnicianData).skill_level}</div>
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

                        {/* Drop indicator */}
                        {isDropping && dropTarget && (
                          <div
                            className="absolute top-1 bottom-1 w-1 bg-primary-500 rounded z-30"
                            style={{ left: (dropTarget.hour - START_HOUR) * HOUR_WIDTH }}
                          />
                        )}

                        {/* Assignments */}
                        {timeline.map((assignment) => {
                          const { left, width } = getAssignmentPosition(assignment)
                          return (
                            <Link
                              key={assignment.job_id}
                              to={`/jobs/${assignment.job_id}`}
                              className="absolute top-2 bottom-2 rounded-md px-2 py-1 text-xs text-white overflow-hidden cursor-pointer hover:ring-2 hover:ring-offset-1 hover:ring-primary-400 transition-shadow shadow-sm"
                              style={{
                                left,
                                width,
                                backgroundColor: STATUS_COLORS[assignment.status] || '#6B7280',
                              }}
                              title={`${assignment.job_number}\n${assignment.vehicle || ''}\n${assignment.customer || ''}`}
                            >
                              <div className="font-medium truncate">{assignment.job_number}</div>
                              <div className="truncate opacity-90 text-[10px]">{assignment.vehicle}</div>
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
                  )
                })}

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
        <Card className="w-80 flex-shrink-0 p-4">
          <h2 className="text-lg font-semibold mb-4 flex items-center gap-2">
            📋 {t('gantt.pendingJobs')}
            <span className="text-sm font-normal text-gray-500">({pendingJobs.length})</span>
          </h2>
          
          <div className="space-y-3 max-h-[600px] overflow-y-auto">
            {pendingJobs.map((job) => (
              <div
                key={job.id}
                draggable
                onDragStart={(e) => handleDragStart(e, job)}
                onDragEnd={handleDragEnd}
                className={`p-3 border rounded-lg cursor-grab active:cursor-grabbing transition-all ${
                  draggedJob?.id === job.id
                    ? 'border-primary-400 bg-primary-50 shadow-md opacity-50'
                    : 'border-gray-200 hover:border-primary-300 hover:shadow-sm'
                }`}
              >
                <div className="flex items-start justify-between">
                  <div className="flex-1 min-w-0">
                    <div className="font-mono font-medium text-primary-600">
                      {job.job_number}
                    </div>
                    <div className="text-sm text-gray-900 mt-1 truncate">
                      {job.vehicle_display}
                    </div>
                    <div className="text-xs text-gray-500 truncate">
                      {job.customer_name}
                    </div>
                  </div>
                  <div className="text-right ml-2 flex-shrink-0">
                    <div className="text-xs text-gray-500">
                      {job.estimated_hours ? `${job.estimated_hours}h` : '-'}
                    </div>
                    {job.priority && (
                      <span 
                        className="inline-block mt-1 text-xs px-1.5 py-0.5 rounded font-medium"
                        style={{ 
                          backgroundColor: `${PRIORITY_COLORS[job.priority]}20`,
                          color: PRIORITY_COLORS[job.priority]
                        }}
                      >
                        {job.priority === 'urgent' ? '🔥' : job.priority}
                      </span>
                    )}
                  </div>
                </div>
                {job.service_type && (
                  <p className="text-xs text-gray-600 mt-2 line-clamp-2 bg-gray-50 rounded px-2 py-1">
                    {job.service_type}
                  </p>
                )}
              </div>
            ))}

            {pendingJobs.length === 0 && (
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
