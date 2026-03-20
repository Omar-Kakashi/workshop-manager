import { useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useNavigate, useSearchParams, Link } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { jobService, customerService, vehicleService, bayService, serviceTypeService } from '@/services/api'
import { Button, Card, Input } from '@/components/ui'
import type { Customer, Vehicle, Bay, JobPriority } from '@/types'

const JobFormPage = () => {
  const { t } = useTranslation()
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  const [searchParams] = useSearchParams()
  
  const preselectedVehicle = searchParams.get('vehicle')
  const preselectedCustomer = searchParams.get('customer')

  const [formData, setFormData] = useState({
    customer: preselectedCustomer || '',
    vehicle: preselectedVehicle || '',
    service_type: '',
    priority: 'medium',
    customer_request: '',
    diagnosis: '',
    assigned_bay: '',
    estimated_hours: '',
    promised_date: '',
    current_mileage_in: '',
    fuel_level: 'half',
    notes: '',
    requires_inspection: true,
  })

  // Load data for dropdowns
  const { data: customersData } = useQuery({
    queryKey: ['customers-list'],
    queryFn: () => customerService.list({ page_size: 1000 }),
  })

  const { data: vehiclesData } = useQuery({
    queryKey: ['vehicles-by-customer', formData.customer],
    queryFn: () => vehicleService.list({ customer: formData.customer, page_size: 1000 }),
    enabled: !!formData.customer,
  })

  const { data: baysData } = useQuery({
    queryKey: ['bays-available'],
    queryFn: () => bayService.list(),
  })

  const { data: serviceTypesData } = useQuery({
    queryKey: ['service-types'],
    queryFn: () => serviceTypeService.list(),
  })

  const saveMutation = useMutation({
    mutationFn: (data: typeof formData) => {
      const payload = {
        ...data,
        estimated_hours: data.estimated_hours ? parseFloat(data.estimated_hours) : null,
        current_mileage_in: data.current_mileage_in ? parseInt(data.current_mileage_in) : null,
        assigned_bay: data.assigned_bay || undefined,
        service_type: data.service_type || undefined,
        priority: data.priority as JobPriority,
      }
      return jobService.create(payload as any)
    },
    onSuccess: (data) => {
      queryClient.invalidateQueries({ queryKey: ['jobs'] })
      navigate(`/jobs/${data.id}`)
    },
  })

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    saveMutation.mutate(formData)
  }

  const handleChange = (
    e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement | HTMLTextAreaElement>
  ) => {
    const { name, value, type } = e.target
    const finalValue = type === 'checkbox' ? (e.target as HTMLInputElement).checked : value
    
    if (name === 'customer') {
      // Reset vehicle when customer changes
      setFormData((prev) => ({ ...prev, customer: value, vehicle: '' }))
    } else {
      setFormData((prev) => ({ ...prev, [name]: finalValue }))
    }
  }

  return (
    <div className="p-6 max-w-4xl mx-auto">
      {/* Header */}
      <div className="mb-6">
        <div className="flex items-center gap-2 text-sm text-gray-500 mb-2">
          <Link to="/jobs" className="hover:text-primary-600">
            {t('jobs.title')}
          </Link>
          <span>/</span>
          <span>{t('common.new')}</span>
        </div>
        <h1 className="text-2xl font-bold text-gray-900">{t('jobs.createJob')}</h1>
      </div>

      <form onSubmit={handleSubmit} className="space-y-6">
        {/* Customer & Vehicle */}
        <Card>
          <h2 className="text-lg font-semibold mb-4">{t('jobs.customerVehicle')}</h2>
          
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                {t('customers.customer')} *
              </label>
              <select
                name="customer"
                value={formData.customer}
                onChange={handleChange}
                required
                className="w-full border border-gray-300 rounded-lg px-3 py-2"
              >
                <option value="">{t('common.selectOne')}</option>
                {customersData?.results?.map((customer: Customer) => (
                  <option key={customer.id} value={customer.id}>
                    {customer.display_name} {customer.company_name ? `(${customer.company_name})` : ''}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                {t('vehicles.vehicle')} *
              </label>
              <select
                name="vehicle"
                value={formData.vehicle}
                onChange={handleChange}
                required
                disabled={!formData.customer}
                className="w-full border border-gray-300 rounded-lg px-3 py-2 disabled:bg-gray-100"
              >
                <option value="">{formData.customer ? t('common.selectOne') : t('jobs.selectCustomerFirst')}</option>
                {vehiclesData?.results?.map((vehicle: Vehicle) => (
                  <option key={vehicle.id} value={vehicle.id}>
                    {vehicle.year} {vehicle.make} {vehicle.model} - {vehicle.license_plate}
                  </option>
                ))}
              </select>
            </div>
          </div>

          {/* Quick add links */}
          <div className="mt-4 flex gap-4 text-sm">
            <Link to="/customers/new" className="text-primary-600 hover:underline">
              + {t('customers.addNew')}
            </Link>
            {formData.customer && (
              <Link to={`/vehicles/new?customer=${formData.customer}`} className="text-primary-600 hover:underline">
                + {t('vehicles.addNew')}
              </Link>
            )}
          </div>
        </Card>

        {/* Service Details */}
        <Card>
          <h2 className="text-lg font-semibold mb-4">{t('jobs.serviceDetails')}</h2>
          
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                {t('jobs.serviceType')}
              </label>
              <select
                name="service_type"
                value={formData.service_type}
                onChange={handleChange}
                className="w-full border border-gray-300 rounded-lg px-3 py-2"
              >
                <option value="">{t('common.selectOne')}</option>
                {serviceTypesData?.results?.map((type: { id: string; name: string }) => (
                  <option key={type.id} value={type.id}>
                    {type.name}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                {t('jobs.priority')} *
              </label>
              <select
                name="priority"
                value={formData.priority}
                onChange={handleChange}
                required
                className="w-full border border-gray-300 rounded-lg px-3 py-2"
              >
                <option value="low">{t('jobs.priorities.low')}</option>
                <option value="medium">{t('jobs.priorities.medium')}</option>
                <option value="high">{t('jobs.priorities.high')}</option>
                <option value="urgent">{t('jobs.priorities.urgent')}</option>
              </select>
            </div>
          </div>

          <div className="mt-4">
            <label className="block text-sm font-medium text-gray-700 mb-1">
              {t('jobs.customerRequest')} *
            </label>
            <textarea
              name="customer_request"
              value={formData.customer_request}
              onChange={handleChange}
              required
              rows={4}
              className="w-full border border-gray-300 rounded-lg px-3 py-2"
              placeholder={t('jobs.customerRequestPlaceholder')}
            />
          </div>

          <div className="mt-4">
            <label className="block text-sm font-medium text-gray-700 mb-1">
              {t('jobs.diagnosis')}
            </label>
            <textarea
              name="diagnosis"
              value={formData.diagnosis}
              onChange={handleChange}
              rows={3}
              className="w-full border border-gray-300 rounded-lg px-3 py-2"
              placeholder={t('jobs.diagnosisPlaceholder')}
            />
          </div>
        </Card>

        {/* Assignment */}
        <Card>
          <h2 className="text-lg font-semibold mb-4">{t('jobs.assignment')}</h2>
          
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                {t('jobs.assignBay')}
              </label>
              <select
                name="assigned_bay"
                value={formData.assigned_bay}
                onChange={handleChange}
                className="w-full border border-gray-300 rounded-lg px-3 py-2"
              >
                <option value="">{t('common.selectOne')}</option>
                {baysData?.results?.map((bay: Bay) => (
                  <option key={bay.id} value={bay.id}>
                    {bay.name} ({bay.bay_type_name})
                  </option>
                ))}
              </select>
            </div>

            <Input
              name="estimated_hours"
              label={t('jobs.estimatedHours')}
              type="number"
              value={formData.estimated_hours}
              onChange={handleChange}
              min={0}
              step={0.5}
              placeholder="2.5"
            />

            <Input
              name="promised_date"
              label={t('jobs.promisedDate')}
              type="datetime-local"
              value={formData.promised_date}
              onChange={handleChange}
            />
          </div>
        </Card>

        {/* Vehicle Condition */}
        <Card>
          <h2 className="text-lg font-semibold mb-4">{t('jobs.vehicleCondition')}</h2>
          
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <Input
              name="current_mileage_in"
              label={t('jobs.currentMileage')}
              type="number"
              value={formData.current_mileage_in}
              onChange={handleChange}
              min={0}
              placeholder="50000"
            />

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                {t('jobs.fuelLevel')}
              </label>
              <select
                name="fuel_level"
                value={formData.fuel_level}
                onChange={handleChange}
                className="w-full border border-gray-300 rounded-lg px-3 py-2"
              >
                <option value="empty">{t('jobs.fuelLevels.empty')}</option>
                <option value="quarter">{t('jobs.fuelLevels.quarter')}</option>
                <option value="half">{t('jobs.fuelLevels.half')}</option>
                <option value="three_quarters">{t('jobs.fuelLevels.threeQuarters')}</option>
                <option value="full">{t('jobs.fuelLevels.full')}</option>
              </select>
            </div>
          </div>

          <div className="mt-4">
            <label className="flex items-center">
              <input
                type="checkbox"
                name="requires_inspection"
                checked={formData.requires_inspection}
                onChange={handleChange}
                className="h-4 w-4 text-primary-600 rounded border-gray-300"
              />
              <span className="ml-2 text-sm text-gray-700">
                {t('jobs.requiresInspection')}
              </span>
            </label>
          </div>
        </Card>

        {/* Notes */}
        <Card>
          <h2 className="text-lg font-semibold mb-4">{t('common.notes')}</h2>
          <textarea
            name="notes"
            value={formData.notes}
            onChange={handleChange}
            rows={4}
            className="w-full border border-gray-300 rounded-lg px-3 py-2"
            placeholder={t('jobs.notesPlaceholder')}
          />
        </Card>

        {/* Actions */}
        <div className="flex justify-end gap-4">
          <Button
            type="button"
            variant="outline"
            onClick={() => navigate('/jobs')}
          >
            {t('common.cancel')}
          </Button>
          <Button type="submit" disabled={saveMutation.isPending}>
            {saveMutation.isPending ? t('common.saving') : t('jobs.createJob')}
          </Button>
        </div>
      </form>
    </div>
  )
}

export default JobFormPage
