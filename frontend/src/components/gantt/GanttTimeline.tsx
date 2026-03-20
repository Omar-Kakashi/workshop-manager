import { useEffect, useState } from 'react'
import { useTranslation } from 'react-i18next'
import {
  DndContext,
  DragEndEvent,
  DragStartEvent,
  DragOverlay,
  PointerSensor,
  useSensor,
  useSensors,
} from '@dnd-kit/core'
import classNames from 'classnames'
import { format, addHours, differenceInHours } from 'date-fns'
import { useGanttStore } from '@/store/ganttStore'
import websocketService from '@/services/websocketService'
import { dashboardService } from '@/services/api'
import type { BayTimelineItem, TechnicianTimelineItem, JobAssignment, TechnicianAssignment } from '@/types/gantt'

interface GanttTimelineProps {
  view: 'bay' | 'technician' | 'grouped'
}

export const GanttTimeline = ({ view }: GanttTimelineProps) => {
  const { t } = useTranslation()
  const {
    bayTimeline,
    technicianTimeline,
    refreshBayTimeline,
    refreshTechnicianTimeline,
    isLoading,
  } = useGanttStore()

  const [activeId, setActiveId] = useState<string | null>(null)

  const sensors = useSensors(
    useSensor(PointerSensor, {
      activationConstraint: {
        distance: 8,
      },
    })
  )

  const handleDragStart = (event: DragStartEvent) => {
    setActiveId(event.active.id as string)
  }

  useEffect(() => {
    if (view === 'bay' || view === 'grouped') {
      refreshBayTimeline()
    }
    if (view === 'technician' || view === 'grouped') {
      refreshTechnicianTimeline()
    }

    // Connect to WebSocket for real-time updates
    const tenantId = localStorage.getItem('tenant_id')
    
    if (tenantId) {
      websocketService.connectGantt(tenantId, {
        onMessage: (event) => {
          if (event.type === 'job_update') {
            if (view === 'bay' || view === 'grouped') {
              refreshBayTimeline()
            }
            if (view === 'technician' || view === 'grouped') {
              refreshTechnicianTimeline()
            }
          }

          if (event.type === 'bay_update') {
            refreshBayTimeline()
          }

          if (event.type === 'assignment_update') {
            refreshTechnicianTimeline()
          }
        },
      })
    }

    return () => {
      websocketService.disconnectGantt()
    }
  }, [view, refreshBayTimeline, refreshTechnicianTimeline])


  const handleDragEnd = (event: DragEndEvent) => {
    const { active, over } = event
    
    if (over && active.id !== over.id) {
      // Extract job and target information
      const jobId = active.id as string
      const targetId = over.id as string
      const now = new Date()
      
      try {
        // Determine if reassignment is for bay or technician
        if (targetId.startsWith('bay-')) {
          // Assign to bay
          const bayId = targetId.replace('bay-', '')
          dashboardService.assignJobToBay(jobId, bayId, now.toISOString())
            .then(() => {
              // Refresh timeline on success
              if (view === 'bay' || view === 'grouped') {
                refreshBayTimeline()
              }
            })
            .catch((error) => {
              console.error('Failed to assign job to bay:', error)
            })
        } else if (targetId.startsWith('tech-')) {
          // Assign to technician
          const technicianId = targetId.replace('tech-', '')
          const estimatedHours = 1 // Default, can be adjusted
          dashboardService.assignJobToTechnician(jobId, technicianId, now.toISOString(), estimatedHours)
            .then(() => {
              // Refresh timeline on success
              if (view === 'technician' || view === 'grouped') {
                refreshTechnicianTimeline()
              }
            })
            .catch((error) => {
              console.error('Failed to assign job to technician:', error)
            })
        }
      } catch (error) {
        console.error('Drag and drop failed:', error)
      }
    }

    setActiveId(null)
  }

  const renderTimelineHeader = () => {
    const now = new Date()
    const hours = Array.from({ length: 24 }, (_, i) => addHours(now, i))

    return (
      <div className="flex border-b border-gray-200 bg-gray-50 sticky top-0 z-10">
        <div className="w-48 flex-shrink-0 p-3 border-r border-gray-200 font-semibold text-sm">
          {view === 'bay' ? t('gantt.bays') : t('gantt.technicians')}
        </div>
        <div className="flex-1 flex">
          {hours.map((hour, idx) => (
            <div
              key={idx}
              className="flex-1 border-r border-gray-200 p-2 text-center text-xs text-gray-600"
            >
              {format(hour, 'HH:mm')}
            </div>
          ))}
        </div>
      </div>
    )
  }

  const isJobAssignment = (
    assignment: JobAssignment | TechnicianAssignment
  ): assignment is JobAssignment => 'job_card_number' in assignment

  const renderJobBlock = (assignment: JobAssignment | TechnicianAssignment) => {
    const now = new Date()
    let startTime: Date
    let endTime: Date
    
    if ('start_time' in assignment && 'end_time' in assignment) {
      startTime = new Date(assignment.start_time)
      endTime = new Date(assignment.end_time)
    } else if ('started_at' in assignment && 'estimated_hours' in assignment) {
      startTime = new Date((assignment as TechnicianAssignment).started_at || new Date())
      endTime = new Date(startTime.getTime() + ((assignment as TechnicianAssignment).estimated_hours || 1) * 60 * 60 * 1000)
    } else {
      return null
    }
    
    if (isNaN(startTime.getTime()) || isNaN(endTime.getTime())) {
      return null
    }
    
    const hoursFromStart = differenceInHours(startTime, now)
    const duration = differenceInHours(endTime, startTime)
    
    const left = (hoursFromStart / 24) * 100
    const width = (duration / 24) * 100

    const statusColors = {
      pending: 'bg-gray-400',
      in_progress: 'bg-blue-500',
      completed: 'bg-green-500',
      blocked: 'bg-red-500',
      paused: 'bg-yellow-500',
    }

    const jobNumber = isJobAssignment(assignment)
      ? assignment.job_card_number
      : assignment.job_number
    const serviceType = 'service_type' in assignment ? assignment.service_type : 'Service'
    const assignmentKey = isJobAssignment(assignment)
      ? assignment.id
      : assignment.assignment_id

    return (
      <div
        key={assignmentKey}
        className={classNames(
          'absolute h-10 rounded px-2 py-1 text-xs text-white cursor-move hover:opacity-90 transition',
          statusColors[assignment.status as keyof typeof statusColors]
        )}
        style={{
          left: `${Math.max(0, left)}%`,
          width: `${width}%`,
          top: '50%',
          transform: 'translateY(-50%)',
        }}
        title={`${jobNumber} - ${serviceType}`}
      >
        <div className="truncate font-medium">
          {jobNumber}
        </div>
        <div className="truncate text-[10px] opacity-90">
          {serviceType}
        </div>
      </div>
    )
  }

  const renderBayRow = (bay: BayTimelineItem) => {
    return (
      <div
        key={bay.bay_id}
        id={`bay-${bay.bay_id}`}
        className="flex border-b border-gray-200 hover:bg-gray-50 transition cursor-pointer"
      >
        <div className="w-48 flex-shrink-0 p-3 border-r border-gray-200">
          <div className="font-medium text-sm">{bay.bay_name}</div>
          <div className="text-xs text-gray-600">
            {bay.assignments.length} {t('gantt.assignments')}
          </div>
        </div>
        <div className="flex-1 relative" style={{ minHeight: '60px' }}>
          {bay.assignments.map((assignment) => renderJobBlock(assignment))}
          {bay.conflicts && bay.conflicts > 0 && (
            <div className="absolute top-0 right-0 m-1">
              <span className="inline-flex items-center rounded-full bg-red-100 px-2 py-0.5 text-xs font-medium text-red-800">
                {bay.conflicts} {t('gantt.conflicts')}
              </span>
            </div>
          )}
        </div>
      </div>
    )
  }

  const renderTechnicianRow = (tech: TechnicianTimelineItem) => {
    return (
      <div
        key={tech.technician_id}
        id={`tech-${tech.technician_id}`}
        className="flex border-b border-gray-200 hover:bg-gray-50 transition cursor-pointer"
      >
        <div className="w-48 flex-shrink-0 p-3 border-r border-gray-200">
          <div className="font-medium text-sm">{tech.technician_name}</div>
          <div className="text-xs text-gray-600">
            {tech.assignments.length} {t('gantt.assignments')}
          </div>
          <div className="text-xs text-gray-500 mt-1">
            {t('gantt.utilization')}: {tech.utilization_percentage.toFixed(0)}%
          </div>
        </div>
        <div className="flex-1 relative" style={{ minHeight: '60px' }}>
          {tech.assignments.map((assignment) => renderJobBlock(assignment))}
          {tech.conflicts && tech.conflicts > 0 && (
            <div className="absolute top-0 right-0 m-1">
              <span className="inline-flex items-center rounded-full bg-red-100 px-2 py-0.5 text-xs font-medium text-red-800">
                {tech.conflicts} {t('gantt.conflicts')}
              </span>
            </div>
          )}
        </div>
      </div>
    )
  }

  if (isLoading) {
    return (
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <div className="animate-pulse space-y-4">
          {Array.from({ length: 5 }).map((_, i) => (
            <div key={i} className="h-16 bg-gray-200 rounded"></div>
          ))}
        </div>
      </div>
    )
  }

  return (
    <div className="bg-white rounded-lg shadow-sm border border-gray-200 overflow-hidden">
      <DndContext
        sensors={sensors}
        onDragStart={handleDragStart}
        onDragEnd={handleDragEnd}
      >
        <div className="overflow-x-auto">
          {renderTimelineHeader()}
          
          <div className="divide-y divide-gray-200">
            {view === 'bay' && bayTimeline.map(renderBayRow)}
            {view === 'technician' && technicianTimeline.map(renderTechnicianRow)}
            {view === 'grouped' && (
              <>
                <div className="bg-gray-100 px-3 py-2 font-semibold text-sm">
                  {t('gantt.byBay')}
                </div>
                {bayTimeline.map(renderBayRow)}
                <div className="bg-gray-100 px-3 py-2 font-semibold text-sm mt-4">
                  {t('gantt.byTechnician')}
                </div>
                {technicianTimeline.map(renderTechnicianRow)}
              </>
            )}
          </div>
        </div>

        <DragOverlay>
          {activeId ? (
            <div className="bg-blue-500 text-white px-2 py-1 rounded text-xs shadow-lg">
              {t('gantt.dragging')}...
            </div>
          ) : null}
        </DragOverlay>
      </DndContext>

      <div className="px-4 py-3 bg-gray-50 border-t border-gray-200 text-xs text-gray-600">
        {t('gantt.dragDropToReassign')}
      </div>
    </div>
  )
}

export default GanttTimeline
