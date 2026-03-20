import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import { CalendarIcon, ClockIcon } from '@heroicons/react/24/outline'
import classNames from 'classnames'
import { useGanttStore } from '@/store/ganttStore'
import { format } from 'date-fns'

interface ServiceItem {
  service: string
  estimatedHours: number
}

export const PromiseTimeCalculator = () => {
  const { t } = useTranslation()
  const { calculatePromiseTime, isLoading } = useGanttStore()
  
  const [services, setServices] = useState<ServiceItem[]>([
    { service: '', estimatedHours: 0 }
  ])
  const [vehicleType, setVehicleType] = useState<'sedan' | 'suv' | 'truck'>('sedan')
  const [priority, setPriority] = useState<'normal' | 'urgent'>('normal')
  const [result, setResult] = useState<{
    recommended_promise_time: string
    calculation_time: string
    estimated_hours: number
    total_duration_hours: number
    confidence_level: string
  } | null>(null)

  const handleAddService = () => {
    setServices([...services, { service: '', estimatedHours: 0 }])
  }

  const handleRemoveService = (index: number) => {
    setServices(services.filter((_, i) => i !== index))
  }

  const handleServiceChange = (index: number, field: keyof ServiceItem, value: string | number) => {
    const updated = [...services]
    updated[index] = { ...updated[index], [field]: value }
    setServices(updated)
  }

  const handleCalculate = async () => {
    const validServices = services.filter(s => s.service && s.estimatedHours > 0)
    
    if (validServices.length === 0) {
      return
    }

    const totalHours = validServices.reduce((sum, s) => sum + s.estimatedHours, 0)
    
    const promiseTime = await calculatePromiseTime({
      estimated_hours: totalHours,
      priority: priority,
    })

    if (promiseTime) {
      setResult({
        recommended_promise_time: promiseTime.recommended_promise_time,
        calculation_time: promiseTime.calculation_time,
        estimated_hours: promiseTime.estimated_hours,
        total_duration_hours: promiseTime.estimated_hours,
        confidence_level: 'high',
      })
    }
  }

  const handleReset = () => {
    setServices([{ service: '', estimatedHours: 0 }])
    setVehicleType('sedan')
    setPriority('normal')
    setResult(null)
  }

  const totalHours = services.reduce((sum, s) => sum + (s.estimatedHours || 0), 0)

  return (
    <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
      <div className="mb-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-1">
          {t('gantt.promiseTimeCalculator')}
        </h3>
        <p className="text-sm text-gray-600">
          {t('gantt.aiPoweredEta')}
        </p>
      </div>

      {/* Service Items */}
      <div className="space-y-3 mb-4">
        {services.map((service, index) => (
          <div key={index} className="flex items-center space-x-3 rtl:space-x-reverse">
            <input
              type="text"
              value={service.service}
              onChange={(e) => handleServiceChange(index, 'service', e.target.value)}
              placeholder={t('gantt.serviceName')}
              className="flex-1 rounded-lg border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 text-sm"
            />
            <input
              type="number"
              value={service.estimatedHours || ''}
              onChange={(e) => handleServiceChange(index, 'estimatedHours', parseFloat(e.target.value) || 0)}
              placeholder={t('gantt.hours')}
              min="0"
              step="0.5"
              className="w-24 rounded-lg border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 text-sm"
            />
            {services.length > 1 && (
              <button
                onClick={() => handleRemoveService(index)}
                className="px-3 py-2 text-sm text-red-600 hover:text-red-800"
              >
                {t('common.remove')}
              </button>
            )}
          </div>
        ))}
      </div>

      <button
        onClick={handleAddService}
        className="mb-4 text-sm text-blue-600 hover:text-blue-800 font-medium"
      >
        + {t('gantt.addService')}
      </button>

      {/* Options */}
      <div className="grid grid-cols-2 gap-4 mb-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            {t('gantt.vehicleType')}
          </label>
          <select
            value={vehicleType}
            onChange={(e) => setVehicleType(e.target.value as any)}
            className="block w-full rounded-lg border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 text-sm"
          >
            <option value="sedan">{t('gantt.sedan')}</option>
            <option value="suv">{t('gantt.suv')}</option>
            <option value="truck">{t('gantt.truck')}</option>
          </select>
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            {t('gantt.priority')}
          </label>
          <select
            value={priority}
            onChange={(e) => setPriority(e.target.value as any)}
            className="block w-full rounded-lg border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 text-sm"
          >
            <option value="normal">{t('gantt.normal')}</option>
            <option value="urgent">{t('gantt.urgent')}</option>
          </select>
        </div>
      </div>

      {/* Total */}
      <div className="mb-4 p-3 bg-gray-50 rounded-lg">
        <div className="flex items-center justify-between">
          <span className="text-sm font-medium text-gray-700">
            {t('gantt.totalEstimatedHours')}:
          </span>
          <span className="text-lg font-bold text-gray-900">
            {totalHours.toFixed(1)} {t('gantt.hours')}
          </span>
        </div>
      </div>

      {/* Actions */}
      <div className="flex space-x-3 rtl:space-x-reverse mb-6">
        <button
          onClick={handleCalculate}
          disabled={isLoading || totalHours === 0}
          className={classNames(
            'flex-1 rounded-lg px-4 py-2.5 text-sm font-semibold text-white shadow-sm transition',
            {
              'bg-blue-600 hover:bg-blue-700': !isLoading && totalHours > 0,
              'bg-gray-300 cursor-not-allowed': isLoading || totalHours === 0
            }
          )}
        >
          {isLoading ? t('common.calculating') : t('gantt.calculate')}
        </button>
        
        <button
          onClick={handleReset}
          className="px-4 py-2.5 text-sm font-semibold text-gray-700 bg-white border border-gray-300 rounded-lg hover:bg-gray-50 transition"
        >
          {t('common.reset')}
        </button>
      </div>

      {/* Results */}
      {result && (
        <div className="border-t border-gray-200 pt-4">
          <h4 className="text-sm font-semibold text-gray-900 mb-3">
            {t('gantt.calculatedPromiseTime')}
          </h4>
          
          <div className="space-y-3">
            <div className="flex items-center space-x-3 rtl:space-x-reverse">
              <CalendarIcon className="h-5 w-5 text-blue-600" />
              <div className="flex-1">
                <p className="text-xs text-gray-600">{t('gantt.earliestStart')}</p>
                <p className="text-sm font-semibold text-gray-900">
                  {format(new Date(result.calculation_time), 'PPpp')}
                </p>
              </div>
            </div>

            <div className="flex items-center space-x-3 rtl:space-x-reverse">
              <ClockIcon className="h-5 w-5 text-green-600" />
              <div className="flex-1">
                <p className="text-xs text-gray-600">{t('gantt.estimatedCompletion')}</p>
                <p className="text-sm font-semibold text-gray-900">
                  {format(new Date(result.recommended_promise_time), 'PPpp')}
                </p>
              </div>
            </div>

            <div className="p-3 bg-blue-50 rounded-lg">
              <div className="flex items-center justify-between mb-1">
                <span className="text-xs text-gray-600">{t('gantt.totalDuration')}</span>
                <span className="text-lg font-bold text-blue-600">
                  {result.total_duration_hours.toFixed(1)} {t('gantt.hours')}
                </span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-xs text-gray-600">{t('gantt.confidence')}</span>
                <span className={classNames(
                  'text-xs font-medium px-2 py-0.5 rounded-full',
                  {
                    'bg-green-100 text-green-800': result.confidence_level === 'high',
                    'bg-yellow-100 text-yellow-800': result.confidence_level === 'medium',
                    'bg-red-100 text-red-800': result.confidence_level === 'low',
                  }
                )}>
                  {t(`gantt.${result.confidence_level}`)}
                </span>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

export default PromiseTimeCalculator
