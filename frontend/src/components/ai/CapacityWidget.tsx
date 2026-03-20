import { useEffect } from 'react'
import { useTranslation } from 'react-i18next'
import { PieChart, Pie, Cell, ResponsiveContainer, Legend, Tooltip } from 'recharts'
import { useGanttStore } from '@/store/ganttStore'

export const CapacityWidget = () => {
  const { t } = useTranslation()
  const { capacity, refreshCapacity, isLoading } = useGanttStore()

  useEffect(() => {
    refreshCapacity()
    
    // Refresh every 5 minutes
    const interval = setInterval(() => {
      refreshCapacity()
    }, 5 * 60 * 1000)

    return () => clearInterval(interval)
  }, [refreshCapacity])

  if (isLoading || !capacity) {
    return (
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <div className="animate-pulse">
          <div className="h-6 bg-gray-200 rounded w-1/2 mb-4"></div>
          <div className="h-48 bg-gray-200 rounded"></div>
        </div>
      </div>
    )
  }

  const bayData = [
    { name: t('gantt.bayOccupied'), value: capacity.bays.total - capacity.bays.free, color: '#EF4444' },
    { name: t('gantt.bayAvailable'), value: capacity.bays.free, color: '#10B981' },
  ]

  const techData = [
    { name: t('gantt.techBusy'), value: capacity.technicians.total - capacity.technicians.available, color: '#F59E0B' },
    { name: t('gantt.techAvailable'), value: capacity.technicians.available, color: '#3B82F6' },
  ]

  const bayUtilization = (capacity.bays.utilization_percentage || 0).toFixed(1)
  const techUtilization = (capacity.technicians.utilization_percentage || 0).toFixed(1)

  return (
    <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
      <div className="mb-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-1">
          {t('gantt.workshopCapacity')}
        </h3>
        <p className="text-sm text-gray-600">
          {t('gantt.realTimeUtilization')}
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Bay Capacity */}
        <div>
          <div className="mb-3">
            <div className="flex items-center justify-between mb-1">
              <h4 className="text-sm font-medium text-gray-700">
                {t('gantt.bayCapacity')}
              </h4>
              <span className="text-2xl font-bold text-gray-900">
                {bayUtilization}%
              </span>
            </div>
            <div className="flex items-center space-x-2 rtl:space-x-reverse text-xs text-gray-600">
              <span>
                {capacity.bays.free} / {capacity.bays.total} {t('gantt.available')}
              </span>
            </div>
          </div>

          <ResponsiveContainer width="100%" height={180}>
            <PieChart>
              <Pie
                data={bayData}
                cx="50%"
                cy="50%"
                innerRadius={50}
                outerRadius={70}
                paddingAngle={2}
                dataKey="value"
              >
                {bayData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={entry.color} />
                ))}
              </Pie>
              <Tooltip />
              <Legend 
                verticalAlign="bottom" 
                height={36}
                formatter={(value) => <span className="text-xs">{value}</span>}
              />
            </PieChart>
          </ResponsiveContainer>
        </div>

        {/* Technician Capacity */}
        <div>
          <div className="mb-3">
            <div className="flex items-center justify-between mb-1">
              <h4 className="text-sm font-medium text-gray-700">
                {t('gantt.technicianCapacity')}
              </h4>
              <span className="text-2xl font-bold text-gray-900">
                {techUtilization}%
              </span>
            </div>
            <div className="flex items-center space-x-2 rtl:space-x-reverse text-xs text-gray-600">
              <span>
                {capacity.technicians.available} / {capacity.technicians.total} {t('gantt.available')}
              </span>
            </div>
          </div>

          <ResponsiveContainer width="100%" height={180}>
            <PieChart>
              <Pie
                data={techData}
                cx="50%"
                cy="50%"
                innerRadius={50}
                outerRadius={70}
                paddingAngle={2}
                dataKey="value"
              >
                {techData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={entry.color} />
                ))}
              </Pie>
              <Tooltip />
              <Legend 
                verticalAlign="bottom" 
                height={36}
                formatter={(value) => <span className="text-xs">{value}</span>}
              />
            </PieChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Summary Stats */}
      <div className="mt-6 grid grid-cols-2 gap-4 pt-4 border-t border-gray-200">
        <div>
          <p className="text-xs text-gray-600 mb-1">{t('gantt.activeJobs')}</p>
          <p className="text-2xl font-bold text-gray-900">{capacity.active_jobs}</p>
        </div>
        <div>
          <p className="text-xs text-gray-600 mb-1">{t('gantt.overdueJobs')}</p>
          <p className="text-2xl font-bold text-red-600">{capacity.overdue_jobs}</p>
        </div>
        <div>
          <p className="text-xs text-gray-600 mb-1">{t('gantt.avgUtilization')}</p>
          <p className="text-2xl font-bold text-gray-900">
            {((parseFloat(bayUtilization) + parseFloat(techUtilization)) / 2).toFixed(1)}%
          </p>
        </div>
        <div>
          <p className="text-xs text-gray-600 mb-1">{t('gantt.estimatedCapacity')}</p>
          <p className="text-2xl font-bold text-green-600">{capacity.capacity.estimated_hours}h</p>
        </div>
      </div>

      <div className="mt-4 text-xs text-gray-500 text-center">
        {t('common.lastUpdated')}: {new Date().toLocaleTimeString()}
      </div>
    </div>
  )
}

export default CapacityWidget
