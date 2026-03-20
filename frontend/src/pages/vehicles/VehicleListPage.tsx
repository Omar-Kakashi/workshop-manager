import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Link, useSearchParams, useNavigate } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { vehicleService } from '@/services/api'
import { 
  Button, 
  Input, 
  Card, 
  PageHeader,
  Badge,
  EmptyState,
  PageLoading,
} from '@/components/ui'
import { 
  PlusIcon, 
  MagnifyingGlassIcon, 
  TruckIcon,
} from '@heroicons/react/24/outline'
import type { Vehicle } from '@/types'

const FUEL_TYPE_STYLES: Record<string, { variant: 'success' | 'info' | 'gray' | 'purple' | 'warning'; label: string }> = {
  electric: { variant: 'success', label: 'Electric' },
  hybrid: { variant: 'info', label: 'Hybrid' },
  petrol: { variant: 'gray', label: 'Petrol' },
  diesel: { variant: 'purple', label: 'Diesel' },
  gas: { variant: 'warning', label: 'Gas' },
}

const VehicleListPage = () => {
  const { t } = useTranslation()
  const navigate = useNavigate()
  const [searchParams, setSearchParams] = useSearchParams()
  const [searchTerm, setSearchTerm] = useState(searchParams.get('search') || '')

  const { data, isLoading, error } = useQuery({
    queryKey: ['vehicles', searchParams.toString()],
    queryFn: () => vehicleService.list({
      search: searchParams.get('search') || undefined,
      page: Number(searchParams.get('page')) || 1,
    }),
  })

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault()
    setSearchParams({ search: searchTerm, page: '1' })
  }

  if (error) {
    return (
      <div className="space-y-6">
        <PageHeader title={t('vehicles.title')} subtitle={t('vehicles.subtitle')} />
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
        title={t('vehicles.title')}
        subtitle={t('vehicles.subtitle')}
        actions={
          <Button onClick={() => navigate('/vehicles/new')}>
            <PlusIcon className="h-5 w-5 mr-1.5 rtl:ml-1.5 rtl:mr-0" />
            {t('vehicles.addVehicle')}
          </Button>
        }
      />

      {/* Search */}
      <Card padding="sm">
        <form onSubmit={handleSearch} className="flex flex-col sm:flex-row gap-4">
          <div className="flex-1 relative">
            <MagnifyingGlassIcon className="absolute left-3 rtl:left-auto rtl:right-3 top-1/2 -translate-y-1/2 h-5 w-5 text-gray-400" />
            <Input
              placeholder={t('vehicles.searchPlaceholder')}
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="pl-10 rtl:pl-3 rtl:pr-10"
            />
          </div>
          <Button type="submit">
            <MagnifyingGlassIcon className="h-5 w-5 sm:mr-1.5 rtl:sm:ml-1.5 rtl:sm:mr-0" />
            <span className="hidden sm:inline">{t('common.search')}</span>
          </Button>
        </form>
      </Card>

      {/* Vehicle List */}
      {isLoading ? (
        <PageLoading text={t('common.loading')} />
      ) : !data?.results?.length ? (
        <Card>
          <EmptyState
            type="vehicles"
            title={t('vehicles.noVehicles')}
            description={t('vehicles.noVehiclesDesc')}
            action={
              <Link to="/vehicles/new">
                <Button>
                  <PlusIcon className="h-5 w-5 mr-1.5" />
                  {t('vehicles.addFirst')}
                </Button>
              </Link>
            }
          />
        </Card>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-5">
          {data.results.map((vehicle: Vehicle) => {
            const fuelStyle = FUEL_TYPE_STYLES[vehicle.fuel_type || 'petrol'] || FUEL_TYPE_STYLES.petrol
            return (
              <Link key={vehicle.id} to={`/vehicles/${vehicle.id}`}>
                <Card hover className="h-full group">
                  <div className="flex items-start gap-4">
                    {/* Vehicle Icon */}
                    <div className="flex-shrink-0 w-14 h-14 bg-gradient-to-br from-gray-100 to-gray-200 dark:from-gray-700 dark:to-gray-800 rounded-xl flex items-center justify-center shadow-sm group-hover:shadow transition-shadow">
                      <TruckIcon className="h-7 w-7 text-gray-500 dark:text-gray-400" />
                    </div>
                    
                    {/* Vehicle Info */}
                    <div className="flex-1 min-w-0">
                      <h3 className="font-semibold text-gray-900 dark:text-white truncate group-hover:text-primary-600 dark:group-hover:text-primary-400 transition-colors">
                        {vehicle.year} {vehicle.make} {vehicle.model}
                      </h3>
                      <p className="text-sm font-mono text-primary-600 dark:text-primary-400">
                        {vehicle.license_plate}
                      </p>
                      <p className="text-xs text-gray-400 dark:text-gray-500 truncate mt-0.5">
                        VIN: {vehicle.vin || t('common.notProvided')}
                      </p>
                    </div>
                  </div>
                  
                  {/* Details */}
                  <div className="mt-4 pt-4 border-t border-gray-100 dark:border-gray-700 space-y-2">
                    <div className="flex justify-between text-sm">
                      <span className="text-gray-500 dark:text-gray-400">{t('vehicles.color')}:</span>
                      <span className="text-gray-900 dark:text-white font-medium">{vehicle.color || '-'}</span>
                    </div>
                    <div className="flex justify-between text-sm">
                      <span className="text-gray-500 dark:text-gray-400">{t('vehicles.mileage')}:</span>
                      <span className="text-gray-900 dark:text-white font-medium">
                        {vehicle.current_mileage?.toLocaleString() || '-'} km
                      </span>
                    </div>
                    <div className="flex justify-between text-sm">
                      <span className="text-gray-500 dark:text-gray-400">{t('vehicles.owner')}:</span>
                      <span className="text-gray-900 dark:text-white font-medium truncate ml-2 max-w-[50%]">
                        {vehicle.customer_name || t('common.unknown')}
                      </span>
                    </div>
                  </div>

                  {/* Fuel Type Badge */}
                  {vehicle.fuel_type && (
                    <div className="mt-3 flex items-center gap-2">
                      <Badge variant={fuelStyle.variant} size="sm">
                        {t(`vehicles.fuelTypes.${vehicle.fuel_type}`)}
                      </Badge>
                    </div>
                  )}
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

export default VehicleListPage
