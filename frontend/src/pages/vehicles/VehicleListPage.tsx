import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Link, useSearchParams } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { vehicleService } from '@/services/api'
import { Button, Input, Card } from '@/components/ui'
import type { Vehicle } from '@/types'

const VehicleListPage = () => {
  const { t } = useTranslation()
  const [searchParams, setSearchParams] = useSearchParams()
  const [searchTerm, setSearchTerm] = useState(searchParams.get('search') || '')

  const { data, isLoading, error } = useQuery({
    queryKey: ['vehicles', searchParams.toString()],
    queryFn: () => vehicleService.getAll({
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
      <div className="p-6">
        <div className="bg-red-50 text-red-600 p-4 rounded-lg">
          {t('common.error')}: {(error as Error).message}
        </div>
      </div>
    )
  }

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">{t('vehicles.title')}</h1>
          <p className="text-gray-500">{t('vehicles.subtitle')}</p>
        </div>
        <Link to="/vehicles/new">
          <Button>{t('vehicles.addVehicle')}</Button>
        </Link>
      </div>

      {/* Search */}
      <Card>
        <form onSubmit={handleSearch} className="flex gap-4">
          <Input
            placeholder={t('vehicles.searchPlaceholder')}
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="flex-1"
          />
          <Button type="submit">{t('common.search')}</Button>
        </form>
      </Card>

      {/* Vehicle List */}
      {isLoading ? (
        <div className="flex justify-center py-12">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600" />
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {data?.results?.map((vehicle: Vehicle) => (
            <Link key={vehicle.id} to={`/vehicles/${vehicle.id}`}>
              <Card className="hover:shadow-lg transition-shadow cursor-pointer h-full">
                <div className="flex items-start gap-4">
                  <div className="w-16 h-16 bg-gray-100 rounded-lg flex items-center justify-center text-2xl">
                    🚗
                  </div>
                  <div className="flex-1 min-w-0">
                    <h3 className="font-semibold text-gray-900 truncate">
                      {vehicle.year} {vehicle.make} {vehicle.model}
                    </h3>
                    <p className="text-sm text-gray-500">{vehicle.license_plate}</p>
                    <p className="text-xs text-gray-400 truncate">
                      VIN: {vehicle.vin || t('common.notProvided')}
                    </p>
                  </div>
                </div>
                
                <div className="mt-4 pt-4 border-t border-gray-100">
                  <div className="flex justify-between text-sm">
                    <span className="text-gray-500">{t('vehicles.color')}:</span>
                    <span className="text-gray-900">{vehicle.color || '-'}</span>
                  </div>
                  <div className="flex justify-between text-sm mt-1">
                    <span className="text-gray-500">{t('vehicles.mileage')}:</span>
                    <span className="text-gray-900">
                      {vehicle.current_mileage?.toLocaleString() || '-'} km
                    </span>
                  </div>
                  <div className="flex justify-between text-sm mt-1">
                    <span className="text-gray-500">{t('vehicles.owner')}:</span>
                    <span className="text-gray-900 truncate ml-2">
                      {vehicle.customer_name || t('common.unknown')}
                    </span>
                  </div>
                </div>

                {vehicle.fuel_type && (
                  <div className="mt-3">
                    <span className={`inline-flex items-center px-2 py-1 text-xs font-medium rounded-full ${
                      vehicle.fuel_type === 'electric'
                        ? 'bg-green-100 text-green-700'
                        : vehicle.fuel_type === 'hybrid'
                        ? 'bg-blue-100 text-blue-700'
                        : 'bg-gray-100 text-gray-700'
                    }`}>
                      {t(`vehicles.fuelTypes.${vehicle.fuel_type}`)}
                    </span>
                  </div>
                )}
              </Card>
            </Link>
          ))}
        </div>
      )}

      {/* Empty state */}
      {!isLoading && data?.results?.length === 0 && (
        <Card className="text-center py-12">
          <div className="text-6xl mb-4">🚗</div>
          <h3 className="text-lg font-medium text-gray-900">{t('vehicles.noVehicles')}</h3>
          <p className="text-gray-500 mt-1">{t('vehicles.noVehiclesDesc')}</p>
          <Link to="/vehicles/new">
            <Button className="mt-4">{t('vehicles.addFirst')}</Button>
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
