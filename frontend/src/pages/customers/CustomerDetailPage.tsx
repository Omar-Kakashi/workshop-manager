import { useState } from 'react'
import { useParams, useNavigate, Link } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useTranslation } from 'react-i18next'
import { customerService } from '@/services/api/customers'
import { vehicleService } from '@/services/api/vehicles'
import { Button } from '@/components/ui/Button'
import { Card } from '@/components/ui/Card'
import type { Customer, CustomerNote, Vehicle } from '@/types'

const CustomerDetailPage = () => {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const { t } = useTranslation()
  const queryClient = useQueryClient()
  const [activeTab, setActiveTab] = useState<'overview' | 'vehicles' | 'notes' | 'documents'>('overview')

  // Fetch customer
  const { data: customer, isLoading, error } = useQuery({
    queryKey: ['customer', id],
    queryFn: () => customerService.get(id!),
    enabled: !!id,
  })

  // Fetch customer vehicles
  const { data: vehiclesData } = useQuery({
    queryKey: ['vehicles', { customer: id }],
    queryFn: () => vehicleService.list({ customer: id }),
    enabled: !!id,
  })

  // Fetch customer notes
  const { data: notes } = useQuery({
    queryKey: ['customer-notes', id],
    queryFn: () => customerService.notes.list(id!),
    enabled: !!id && activeTab === 'notes',
  })

  // Toggle blacklist mutation
  const toggleBlacklistMutation = useMutation({
    mutationFn: (reason?: string) => customerService.toggleBlacklist(id!, reason),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['customer', id] })
    },
  })

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin h-8 w-8 border-4 border-primary-500 border-t-transparent rounded-full"></div>
      </div>
    )
  }

  if (error || !customer) {
    return (
      <div className="p-6">
        <div className="bg-red-50 text-red-600 p-4 rounded-lg">
          {t('common.error')}: {(error as Error)?.message || t('customers.notFound')}
        </div>
      </div>
    )
  }

  return (
    <div className="p-6">
      {/* Header */}
      <div className="flex justify-between items-start mb-6">
        <div>
          <div className="flex items-center gap-3 mb-2">
            <button onClick={() => navigate('/customers')} className="text-gray-500 hover:text-gray-700">
              ← {t('common.back')}
            </button>
          </div>
          <h1 className="text-2xl font-bold text-gray-900">{customer.display_name}</h1>
          <p className="text-gray-600">{customer.customer_number} • {customer.customer_type === 'company' ? t('customers.company') : t('customers.individual')}</p>
        </div>
        <div className="flex gap-2">
          <Button variant="secondary" onClick={() => navigate(`/customers/${id}/edit`)}>
            {t('common.edit')}
          </Button>
          <Button onClick={() => navigate(`/jobs/new?customer=${id}`)}>
            + {t('jobs.newJob')}
          </Button>
        </div>
      </div>

      {/* Status Badges */}
      <div className="flex gap-2 mb-6">
        {customer.is_blacklisted && (
          <span className="px-3 py-1 bg-red-100 text-red-800 rounded-full text-sm font-medium">
            🚫 {t('customers.blacklisted')}
          </span>
        )}
        {customer.is_corporate_account && (
          <span className="px-3 py-1 bg-blue-100 text-blue-800 rounded-full text-sm font-medium">
            🏢 {t('customers.corporateAccount')}
          </span>
        )}
        {customer.has_portal_access && (
          <span className="px-3 py-1 bg-green-100 text-green-800 rounded-full text-sm font-medium">
            🌐 {t('customers.portalAccess')}
          </span>
        )}
      </div>

      {/* Tabs */}
      <div className="border-b border-gray-200 mb-6">
        <nav className="flex gap-4">
          {(['overview', 'vehicles', 'notes', 'documents'] as const).map((tab) => (
            <button
              key={tab}
              onClick={() => setActiveTab(tab)}
              className={`py-3 px-1 border-b-2 font-medium text-sm transition-colors ${
                activeTab === tab
                  ? 'border-primary-500 text-primary-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700'
              }`}
            >
              {t(`customers.tabs.${tab}`)}
            </button>
          ))}
        </nav>
      </div>

      {/* Tab Content */}
      {activeTab === 'overview' && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Contact Info */}
          <Card className="lg:col-span-2">
            <div className="p-6">
              <h3 className="text-lg font-semibold mb-4">{t('customers.contactInfo')}</h3>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="text-sm text-gray-500">{t('customers.phone')}</label>
                  <p className="font-medium">{customer.phone}</p>
                </div>
                {customer.phone_secondary && (
                  <div>
                    <label className="text-sm text-gray-500">{t('customers.phoneSecondary')}</label>
                    <p className="font-medium">{customer.phone_secondary}</p>
                  </div>
                )}
                {customer.email && (
                  <div>
                    <label className="text-sm text-gray-500">{t('customers.email')}</label>
                    <p className="font-medium">{customer.email}</p>
                  </div>
                )}
                <div>
                  <label className="text-sm text-gray-500">{t('customers.preferredContact')}</label>
                  <p className="font-medium capitalize">{customer.preferred_contact_method}</p>
                </div>
                <div>
                  <label className="text-sm text-gray-500">{t('customers.language')}</label>
                  <p className="font-medium">{customer.preferred_language === 'ar' ? 'العربية' : 'English'}</p>
                </div>
              </div>

              {/* Address */}
              {(customer.address_line_1 || customer.city) && (
                <div className="mt-6 pt-6 border-t border-gray-200">
                  <h4 className="text-sm font-semibold text-gray-500 mb-2">{t('customers.address')}</h4>
                  <p className="text-gray-900">
                    {customer.address_line_1}
                    {customer.address_line_2 && <>, {customer.address_line_2}</>}
                    {customer.city && <>, {customer.city}</>}
                    {customer.state && <>, {customer.state}</>}
                    {customer.postal_code && <> {customer.postal_code}</>}
                    {customer.country && <>, {customer.country}</>}
                  </p>
                </div>
              )}

              {/* Company Info */}
              {customer.customer_type === 'company' && (
                <div className="mt-6 pt-6 border-t border-gray-200">
                  <h4 className="text-sm font-semibold text-gray-500 mb-2">{t('customers.companyDetails')}</h4>
                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <label className="text-sm text-gray-500">{t('customers.companyName')}</label>
                      <p className="font-medium">{customer.company_name}</p>
                    </div>
                    {customer.tax_id && (
                      <div>
                        <label className="text-sm text-gray-500">{t('customers.taxId')}</label>
                        <p className="font-medium">{customer.tax_id}</p>
                      </div>
                    )}
                    {customer.contact_person && (
                      <div>
                        <label className="text-sm text-gray-500">{t('customers.contactPerson')}</label>
                        <p className="font-medium">{customer.contact_person}</p>
                      </div>
                    )}
                  </div>
                </div>
              )}
            </div>
          </Card>

          {/* Stats & Actions */}
          <div className="space-y-6">
            <Card>
              <div className="p-6">
                <h3 className="text-lg font-semibold mb-4">{t('customers.statistics')}</h3>
                <div className="space-y-4">
                  <div className="flex justify-between">
                    <span className="text-gray-500">{t('customers.totalJobs')}</span>
                    <span className="font-semibold">{customer.total_jobs || 0}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-500">{t('customers.totalSpent')}</span>
                    <span className="font-semibold">${customer.total_spent?.toFixed(2) || '0.00'}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-500">{t('customers.vehicles')}</span>
                    <span className="font-semibold">{vehiclesData?.count || 0}</span>
                  </div>
                </div>
              </div>
            </Card>

            <Card>
              <div className="p-6">
                <h3 className="text-lg font-semibold mb-4">{t('customers.actions')}</h3>
                <div className="space-y-2">
                  <Button 
                    variant="secondary" 
                    className="w-full"
                    onClick={() => navigate(`/vehicles/new?customer=${id}`)}
                  >
                    + {t('vehicles.addVehicle')}
                  </Button>
                  <Button 
                    variant={customer.is_blacklisted ? 'primary' : 'danger'}
                    className="w-full"
                    onClick={() => toggleBlacklistMutation.mutate()}
                  >
                    {customer.is_blacklisted ? t('customers.removeFromBlacklist') : t('customers.addToBlacklist')}
                  </Button>
                </div>
              </div>
            </Card>
          </div>
        </div>
      )}

      {activeTab === 'vehicles' && (
        <Card>
          <div className="p-6">
            <div className="flex justify-between items-center mb-4">
              <h3 className="text-lg font-semibold">{t('customers.vehicles')}</h3>
              <Button onClick={() => navigate(`/vehicles/new?customer=${id}`)}>
                + {t('vehicles.addVehicle')}
              </Button>
            </div>
            
            {vehiclesData?.results.length === 0 ? (
              <p className="text-gray-500 text-center py-8">{t('customers.noVehicles')}</p>
            ) : (
              <div className="space-y-4">
                {vehiclesData?.results.map((vehicle: Vehicle) => (
                  <Link
                    key={vehicle.id}
                    to={`/vehicles/${vehicle.id}`}
                    className="block p-4 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors"
                  >
                    <div className="flex justify-between items-center">
                      <div>
                        <div className="font-medium text-gray-900">
                          {vehicle.year} {vehicle.make} {vehicle.model}
                        </div>
                        <div className="text-sm text-gray-500">
                          {vehicle.license_plate} {vehicle.color && `• ${vehicle.color}`}
                        </div>
                      </div>
                      <div className="text-right">
                        <div className="text-sm text-gray-500">
                          {vehicle.current_mileage?.toLocaleString()} {vehicle.mileage_unit}
                        </div>
                        <div className="text-sm text-gray-400">
                          {vehicle.service_count || 0} {t('customers.services')}
                        </div>
                      </div>
                    </div>
                  </Link>
                ))}
              </div>
            )}
          </div>
        </Card>
      )}

      {activeTab === 'notes' && (
        <Card>
          <div className="p-6">
            <div className="flex justify-between items-center mb-4">
              <h3 className="text-lg font-semibold">{t('customers.notes')}</h3>
              <Button>+ {t('customers.addNote')}</Button>
            </div>
            
            {!notes || notes.length === 0 ? (
              <p className="text-gray-500 text-center py-8">{t('customers.noNotes')}</p>
            ) : (
              <div className="space-y-4">
                {notes.map((note: CustomerNote) => (
                  <div key={note.id} className="p-4 border border-gray-200 rounded-lg">
                    <div className="flex justify-between items-start mb-2">
                      <div className="flex items-center gap-2">
                        <span className={`px-2 py-1 text-xs font-medium rounded-full ${
                          note.note_type === 'complaint' ? 'bg-red-100 text-red-800' :
                          note.note_type === 'follow_up' ? 'bg-yellow-100 text-yellow-800' :
                          note.note_type === 'internal' ? 'bg-purple-100 text-purple-800' :
                          'bg-gray-100 text-gray-800'
                        }`}>
                          {note.note_type}
                        </span>
                        {note.is_pinned && <span className="text-yellow-500">📌</span>}
                      </div>
                      <span className="text-sm text-gray-500">
                        {new Date(note.created_at).toLocaleDateString()}
                      </span>
                    </div>
                    <h4 className="font-medium mb-1">{note.title}</h4>
                    <p className="text-gray-600 text-sm">{note.content}</p>
                    <p className="text-xs text-gray-400 mt-2">
                      {t('customers.by')} {note.created_by_name}
                    </p>
                  </div>
                ))}
              </div>
            )}
          </div>
        </Card>
      )}

      {activeTab === 'documents' && (
        <Card>
          <div className="p-6">
            <div className="flex justify-between items-center mb-4">
              <h3 className="text-lg font-semibold">{t('customers.documents')}</h3>
              <Button>+ {t('customers.uploadDocument')}</Button>
            </div>
            <p className="text-gray-500 text-center py-8">{t('customers.noDocuments')}</p>
          </div>
        </Card>
      )}
    </div>
  )
}

export default CustomerDetailPage
