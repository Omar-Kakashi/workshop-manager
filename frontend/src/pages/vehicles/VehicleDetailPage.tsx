import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useParams, useNavigate, Link } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { vehicleService } from '@/services/api'
import { Button, Card } from '@/components/ui'
import { VehicleDamageMarker } from '@/components/vehicles'
import type { DamageMarker, DamageView } from '@/types'

const VehicleDetailPage = () => {
  const { t } = useTranslation()
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  const [showDamageForm, setShowDamageForm] = useState(false)
  const [selectedMarker, setSelectedMarker] = useState<DamageMarker | null>(null)
  const [newMarkerData, setNewMarkerData] = useState<{
    view: DamageView
    x: number
    y: number
  } | null>(null)

  const { data: vehicle, isLoading, error } = useQuery({
    queryKey: ['vehicle', id],
    queryFn: () => vehicleService.get(id!),
    enabled: !!id,
  })

  const { data: damageMarkers = [] } = useQuery({
    queryKey: ['vehicle-damage-markers', id],
    queryFn: () => vehicleService.damageMarkers.list(id!),
    enabled: !!id,
  })

  const deleteMutation = useMutation({
    mutationFn: () => vehicleService.delete(id!),
    onSuccess: () => {
      navigate('/vehicles')
    },
  })

  const addMarkerMutation = useMutation({
    mutationFn: (data: Partial<DamageMarker>) => vehicleService.damageMarkers.create(id!, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['vehicle-damage-markers', id] })
      setShowDamageForm(false)
      setNewMarkerData(null)
    },
  })

  const handleAddMarker = (view: DamageView, x: number, y: number) => {
    setNewMarkerData({ view, x, y })
    setShowDamageForm(true)
  }

  const handleSubmitDamage = (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault()
    const formData = new FormData(e.currentTarget)
    if (!newMarkerData) return

    addMarkerMutation.mutate({
      view: newMarkerData.view,
      x_position: newMarkerData.x,
      y_position: newMarkerData.y,
      damage_type: formData.get('damage_type') as DamageMarker['damage_type'],
      severity: formData.get('severity') as DamageMarker['severity'],
      description: formData.get('description') as string,
      is_pre_existing: formData.get('is_pre_existing') === 'on',
    })
  }

  if (isLoading) {
    return (
      <div className="flex justify-center py-12">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600" />
      </div>
    )
  }

  if (error || !vehicle) {
    return (
      <div className="p-6">
        <div className="bg-red-50 text-red-600 p-4 rounded-lg">
          {t('vehicles.notFound')}
        </div>
      </div>
    )
  }

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div className="flex justify-between items-start">
        <div>
          <div className="flex items-center gap-2 text-sm text-gray-500 mb-2">
            <Link to="/vehicles" className="hover:text-primary-600">
              {t('vehicles.title')}
            </Link>
            <span>/</span>
            <span>{vehicle.license_plate}</span>
          </div>
          <h1 className="text-2xl font-bold text-gray-900">
            {vehicle.year} {vehicle.make} {vehicle.model}
          </h1>
          <p className="text-gray-500 mt-1">{vehicle.license_plate}</p>
        </div>
        <div className="flex gap-2">
          <Link to={`/vehicles/${id}/edit`}>
            <Button variant="outline">{t('common.edit')}</Button>
          </Link>
          <Button
            variant="danger"
            onClick={() => {
              if (window.confirm(t('vehicles.confirmDelete'))) {
                deleteMutation.mutate()
              }
            }}
          >
            {t('common.delete')}
          </Button>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Vehicle Info */}
        <Card className="lg:col-span-1">
          <h2 className="text-lg font-semibold mb-4">{t('vehicles.information')}</h2>
          
          <div className="space-y-3">
            <InfoRow label={t('vehicles.make')} value={vehicle.make} />
            <InfoRow label={t('vehicles.model')} value={vehicle.model} />
            <InfoRow label={t('vehicles.year')} value={vehicle.year} />
            <InfoRow label={t('vehicles.vin')} value={vehicle.vin || '-'} />
            <InfoRow label={t('vehicles.licensePlate')} value={vehicle.license_plate} />
            <InfoRow label={t('vehicles.color')} value={vehicle.color || '-'} />
            <InfoRow label={t('vehicles.engineType')} value={vehicle.engine_type || '-'} />
            <InfoRow label={t('vehicles.transmission')} value={vehicle.transmission || '-'} />
            <InfoRow label={t('vehicles.fuelType')} value={vehicle.fuel_type ? t(`vehicles.fuelTypes.${vehicle.fuel_type}`) : '-'} />
            <InfoRow 
              label={t('vehicles.mileage')} 
              value={vehicle.current_mileage ? `${vehicle.current_mileage.toLocaleString()} km` : '-'} 
            />
          </div>

          {/* Owner info */}
          <div className="mt-6 pt-6 border-t border-gray-200">
            <h3 className="font-medium text-gray-900 mb-3">{t('vehicles.owner')}</h3>
            {vehicle.customer ? (
              <Link to={`/customers/${vehicle.customer}`} className="text-primary-600 hover:underline">
                {vehicle.customer_name}
              </Link>
            ) : (
              <span className="text-gray-500">{t('common.notAssigned')}</span>
            )}
          </div>

          {/* Insurance info */}
          {(vehicle.insurance_company || vehicle.insurance_expiry) && (
            <div className="mt-6 pt-6 border-t border-gray-200">
              <h3 className="font-medium text-gray-900 mb-3">{t('vehicles.insurance')}</h3>
              <InfoRow label={t('vehicles.company')} value={vehicle.insurance_company || '-'} />
              <InfoRow 
                label={t('vehicles.expiry')} 
                value={vehicle.insurance_expiry ? new Date(vehicle.insurance_expiry).toLocaleDateString() : '-'} 
              />
            </div>
          )}
        </Card>

        {/* Damage Marker */}
        <Card className="lg:col-span-2">
          <div className="flex justify-between items-center mb-4">
            <h2 className="text-lg font-semibold">{t('vehicles.damageMarker')}</h2>
            <span className="text-sm text-gray-500">
              {damageMarkers.length} {t('vehicles.markers')}
            </span>
          </div>

          <VehicleDamageMarker
            markers={damageMarkers}
            onAddMarker={handleAddMarker}
            onSelectMarker={setSelectedMarker}
            selectedMarkerId={selectedMarker?.id}
          />
        </Card>
      </div>

      {/* Service History */}
      <Card>
        <div className="flex justify-between items-center mb-4">
          <h2 className="text-lg font-semibold">{t('vehicles.serviceHistory')}</h2>
          <Link to={`/jobs/new?vehicle=${id}`}>
            <Button size="sm">{t('jobs.createJob')}</Button>
          </Link>
        </div>
        
        <div className="text-center py-8 text-gray-500">
          {t('vehicles.noServiceHistory')}
        </div>
      </Card>

      {/* Damage Form Modal */}
      {showDamageForm && newMarkerData && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
          <Card className="w-full max-w-md">
            <h3 className="text-lg font-semibold mb-4">{t('vehicles.addDamage')}</h3>
            
            <form onSubmit={handleSubmitDamage} className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  {t('vehicles.damageType')}
                </label>
                <select
                  name="damage_type"
                  required
                  className="w-full border border-gray-300 rounded-lg px-3 py-2"
                >
                  <option value="scratch">{t('vehicles.damageTypes.scratch')}</option>
                  <option value="dent">{t('vehicles.damageTypes.dent')}</option>
                  <option value="crack">{t('vehicles.damageTypes.crack')}</option>
                  <option value="rust">{t('vehicles.damageTypes.rust')}</option>
                  <option value="paint">{t('vehicles.damageTypes.paint')}</option>
                  <option value="broken">{t('vehicles.damageTypes.broken')}</option>
                  <option value="missing">{t('vehicles.damageTypes.missing')}</option>
                  <option value="other">{t('vehicles.damageTypes.other')}</option>
                </select>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  {t('vehicles.severity')}
                </label>
                <select
                  name="severity"
                  required
                  className="w-full border border-gray-300 rounded-lg px-3 py-2"
                >
                  <option value="minor">{t('vehicles.minor')}</option>
                  <option value="moderate">{t('vehicles.moderate')}</option>
                  <option value="major">{t('vehicles.major')}</option>
                </select>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  {t('vehicles.description')}
                </label>
                <textarea
                  name="description"
                  rows={3}
                  className="w-full border border-gray-300 rounded-lg px-3 py-2"
                />
              </div>

              <div className="flex items-center">
                <input
                  type="checkbox"
                  name="is_pre_existing"
                  id="is_pre_existing"
                  className="h-4 w-4 text-primary-600 rounded border-gray-300"
                />
                <label htmlFor="is_pre_existing" className="ml-2 text-sm text-gray-700">
                  {t('vehicles.isPreExisting')}
                </label>
              </div>

              <div className="flex justify-end gap-2 pt-4">
                <Button
                  type="button"
                  variant="outline"
                  onClick={() => {
                    setShowDamageForm(false)
                    setNewMarkerData(null)
                  }}
                >
                  {t('common.cancel')}
                </Button>
                <Button type="submit" disabled={addMarkerMutation.isPending}>
                  {addMarkerMutation.isPending ? t('common.saving') : t('common.save')}
                </Button>
              </div>
            </form>
          </Card>
        </div>
      )}
    </div>
  )
}

const InfoRow = ({ label, value }: { label: string; value: string | number }) => (
  <div className="flex justify-between">
    <span className="text-gray-500">{label}:</span>
    <span className="text-gray-900 font-medium">{value}</span>
  </div>
)

export default VehicleDetailPage
