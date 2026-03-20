import { useState } from 'react'
import { useParams, useNavigate, Link } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useTranslation } from 'react-i18next'
import { customerService } from '@/services/api/customers'
import { vehicleService } from '@/services/api/vehicles'
import { Button, Card, CardHeader, PageHeader, Badge, PageLoading, EmptyState, StatsCard } from '@/components/ui'
import { 
  PlusIcon, 
  PencilIcon, 
  TruckIcon,
  PhoneIcon,
  EnvelopeIcon,
  MapPinIcon,
  BuildingOfficeIcon,
  DocumentTextIcon,
  ChatBubbleLeftIcon,
  NoSymbolIcon,
  CheckCircleIcon,
  BriefcaseIcon,
} from '@heroicons/react/24/outline'
import type { CustomerNote, Vehicle } from '@/types'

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
    return <PageLoading text={t('common.loading')} />
  }

  if (error || !customer) {
    return (
      <div className="space-y-6">
        <PageHeader title={t('customers.customer')} backTo="/customers" />
        <Card className="text-center py-12">
          <p className="text-red-600 dark:text-red-400">
            {t('common.error')}: {(error as Error)?.message || t('customers.notFound')}
          </p>
        </Card>
      </div>
    )
  }

  const tabs = [
    { id: 'overview', icon: BuildingOfficeIcon },
    { id: 'vehicles', icon: TruckIcon },
    { id: 'notes', icon: ChatBubbleLeftIcon },
    { id: 'documents', icon: DocumentTextIcon },
  ] as const

  return (
    <div className="space-y-6">
      {/* Header */}
      <PageHeader
        title={customer.display_name}
        subtitle={`${customer.customer_number} • ${customer.customer_type === 'company' ? t('customers.company') : t('customers.individual')}`}
        backTo="/customers"
        actions={
          <div className="flex gap-3">
            <Button variant="outline" onClick={() => navigate(`/customers/${id}/edit`)}>
              <PencilIcon className="h-4 w-4 mr-1.5" />
              {t('common.edit')}
            </Button>
            <Button onClick={() => navigate(`/jobs/new?customer=${id}`)}>
              <PlusIcon className="h-4 w-4 mr-1.5" />
              {t('jobs.newJob')}
            </Button>
          </div>
        }
      />

      {/* Status Badges */}
      <div className="flex flex-wrap gap-2">
        {customer.is_blacklisted && (
          <Badge variant="danger" size="md" dot>
            {t('customers.blacklisted')}
          </Badge>
        )}
        {!customer.is_active && (
          <Badge variant="gray" size="md" dot>
            {t('customers.inactive')}
          </Badge>
        )}
        {customer.is_corporate_account && (
          <Badge variant="info" size="md">
            <BuildingOfficeIcon className="h-3.5 w-3.5 mr-1" />
            {t('customers.corporateAccount')}
          </Badge>
        )}
        {customer.has_portal_access && (
          <Badge variant="success" size="md">
            <CheckCircleIcon className="h-3.5 w-3.5 mr-1" />
            {t('customers.portalAccess')}
          </Badge>
        )}
      </div>

      {/* Tabs */}
      <div className="border-b border-gray-200 dark:border-gray-700">
        <nav className="flex gap-1">
          {tabs.map((tab) => {
            const Icon = tab.icon
            return (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`flex items-center gap-2 py-3 px-4 border-b-2 font-medium text-sm transition-all ${
                  activeTab === tab.id
                    ? 'border-primary-500 text-primary-600 dark:text-primary-400'
                    : 'border-transparent text-gray-500 hover:text-gray-700 dark:text-gray-400 dark:hover:text-gray-300 hover:border-gray-300'
                }`}
              >
                <Icon className="h-4 w-4" />
                {t(`customers.tabs.${tab.id}`)}
              </button>
            )
          })}
        </nav>
      </div>

      {/* Tab Content */}
      {activeTab === 'overview' && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Contact Info */}
          <Card className="lg:col-span-2">
            <CardHeader title={t('customers.contactInfo')} />
            <div className="p-5 pt-0 space-y-6">
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-5">
                <div className="flex items-start gap-3">
                  <div className="w-10 h-10 rounded-lg bg-gray-100 dark:bg-gray-800 flex items-center justify-center flex-shrink-0">
                    <PhoneIcon className="h-5 w-5 text-gray-500" />
                  </div>
                  <div>
                    <label className="text-xs font-medium text-gray-500 uppercase tracking-wider">{t('customers.phone')}</label>
                    <p className="font-semibold text-gray-900 dark:text-white">{customer.phone}</p>
                    {customer.phone_secondary && (
                      <p className="text-sm text-gray-500">{customer.phone_secondary}</p>
                    )}
                  </div>
                </div>
                
                {customer.email && (
                  <div className="flex items-start gap-3">
                    <div className="w-10 h-10 rounded-lg bg-gray-100 dark:bg-gray-800 flex items-center justify-center flex-shrink-0">
                      <EnvelopeIcon className="h-5 w-5 text-gray-500" />
                    </div>
                    <div>
                      <label className="text-xs font-medium text-gray-500 uppercase tracking-wider">{t('customers.email')}</label>
                      <p className="font-semibold text-gray-900 dark:text-white">{customer.email}</p>
                    </div>
                  </div>
                )}
              </div>

              {/* Address */}
              {(customer.address_line_1 || customer.city) && (
                <div className="pt-5 border-t border-gray-100 dark:border-gray-700">
                  <div className="flex items-start gap-3">
                    <div className="w-10 h-10 rounded-lg bg-gray-100 dark:bg-gray-800 flex items-center justify-center flex-shrink-0">
                      <MapPinIcon className="h-5 w-5 text-gray-500" />
                    </div>
                    <div>
                      <label className="text-xs font-medium text-gray-500 uppercase tracking-wider">{t('customers.address')}</label>
                      <p className="text-gray-900 dark:text-white">
                        {customer.address_line_1}
                        {customer.address_line_2 && <>, {customer.address_line_2}</>}
                      </p>
                      <p className="text-sm text-gray-500">
                        {customer.city && <>{customer.city}</>}
                        {customer.state && <>, {customer.state}</>}
                        {customer.postal_code && <> {customer.postal_code}</>}
                        {customer.country && <>, {customer.country}</>}
                      </p>
                    </div>
                  </div>
                </div>
              )}

              {/* Company Info */}
              {customer.customer_type === 'company' && (
                <div className="pt-5 border-t border-gray-100 dark:border-gray-700">
                  <div className="flex items-start gap-3">
                    <div className="w-10 h-10 rounded-lg bg-gray-100 dark:bg-gray-800 flex items-center justify-center flex-shrink-0">
                      <BuildingOfficeIcon className="h-5 w-5 text-gray-500" />
                    </div>
                    <div className="flex-1">
                      <label className="text-xs font-medium text-gray-500 uppercase tracking-wider">{t('customers.companyDetails')}</label>
                      <div className="grid grid-cols-2 gap-4 mt-2">
                        <div>
                          <p className="text-sm text-gray-500">{t('customers.companyName')}</p>
                          <p className="font-medium text-gray-900 dark:text-white">{customer.company_name}</p>
                        </div>
                        {customer.tax_id && (
                          <div>
                            <p className="text-sm text-gray-500">{t('customers.taxId')}</p>
                            <p className="font-medium text-gray-900 dark:text-white">{customer.tax_id}</p>
                          </div>
                        )}
                        {customer.contact_person && (
                          <div>
                            <p className="text-sm text-gray-500">{t('customers.contactPerson')}</p>
                            <p className="font-medium text-gray-900 dark:text-white">{customer.contact_person}</p>
                          </div>
                        )}
                      </div>
                    </div>
                  </div>
                </div>
              )}
            </div>
          </Card>

          {/* Stats & Actions */}
          <div className="space-y-6">
            {/* Statistics */}
            <div className="grid grid-cols-1 gap-4">
              <StatsCard
                title={t('customers.totalJobs')}
                value={customer.total_jobs || 0}
                icon={BriefcaseIcon}
                color="primary"
              />
              <StatsCard
                title={t('customers.totalSpent')}
                value={`$${(customer.total_spent || 0).toFixed(2)}`}
                icon={BriefcaseIcon}
                color="success"
              />
              <StatsCard
                title={t('customers.vehicles')}
                value={vehiclesData?.count || 0}
                icon={TruckIcon}
                color="info"
              />
            </div>

            {/* Actions */}
            <Card>
              <CardHeader title={t('customers.quickActions')} />
              <div className="p-5 pt-0 space-y-2">
                <Button 
                  variant="outline" 
                  className="w-full justify-start"
                  onClick={() => navigate(`/vehicles/new?customer=${id}`)}
                >
                  <PlusIcon className="h-4 w-4 mr-2" />
                  {t('vehicles.addVehicle')}
                </Button>
                <Button 
                  variant={customer.is_blacklisted ? 'primary' : 'danger'}
                  className="w-full justify-start"
                  onClick={() => toggleBlacklistMutation.mutate(undefined)}
                >
                  {customer.is_blacklisted ? (
                    <>
                      <CheckCircleIcon className="h-4 w-4 mr-2" />
                      {t('customers.removeFromBlacklist')}
                    </>
                  ) : (
                    <>
                      <NoSymbolIcon className="h-4 w-4 mr-2" />
                      {t('customers.addToBlacklist')}
                    </>
                  )}
                </Button>
              </div>
            </Card>
          </div>
        </div>
      )}

      {activeTab === 'vehicles' && (
        <Card>
          <CardHeader 
            title={t('customers.vehicles')} 
            action={
              <Button size="sm" onClick={() => navigate(`/vehicles/new?customer=${id}`)}>
                <PlusIcon className="h-4 w-4 mr-1.5" />
                {t('vehicles.addVehicle')}
              </Button>
            }
          />
          <div className="p-5 pt-0">
            {vehiclesData?.results.length === 0 ? (
              <EmptyState
                type="vehicles"
                title={t('customers.noVehicles')}
                description={t('customers.noVehiclesDesc')}
                action={
                  <Button onClick={() => navigate(`/vehicles/new?customer=${id}`)}>
                    <PlusIcon className="h-4 w-4 mr-1.5" />
                    {t('vehicles.addFirst')}
                  </Button>
                }
              />
            ) : (
              <div className="space-y-3">
                {vehiclesData?.results.map((vehicle: Vehicle) => (
                  <Link
                    key={vehicle.id}
                    to={`/vehicles/${vehicle.id}`}
                    className="block p-4 border border-gray-200 dark:border-gray-700 rounded-xl hover:bg-gray-50 dark:hover:bg-gray-800 transition-all hover:shadow-sm group"
                  >
                    <div className="flex justify-between items-center">
                      <div className="flex items-center gap-3">
                        <div className="w-12 h-12 rounded-lg bg-gray-100 dark:bg-gray-700 flex items-center justify-center">
                          <TruckIcon className="h-6 w-6 text-gray-500" />
                        </div>
                        <div>
                          <div className="font-medium text-gray-900 dark:text-white group-hover:text-primary-600 dark:group-hover:text-primary-400 transition-colors">
                            {vehicle.year} {vehicle.make} {vehicle.model}
                          </div>
                          <div className="text-sm text-gray-500">
                            <span className="font-mono">{vehicle.license_plate}</span>
                            {vehicle.color && <> • {vehicle.color}</>}
                          </div>
                        </div>
                      </div>
                      <div className="text-right">
                        <div className="text-sm font-medium text-gray-900 dark:text-white">
                          {vehicle.current_mileage?.toLocaleString()} {vehicle.mileage_unit || 'km'}
                        </div>
                        <div className="text-xs text-gray-500">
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
          <CardHeader 
            title={t('customers.notes')} 
            action={
              <Button size="sm">
                <PlusIcon className="h-4 w-4 mr-1.5" />
                {t('customers.addNote')}
              </Button>
            }
          />
          <div className="p-5 pt-0">
            {!notes || notes.length === 0 ? (
              <EmptyState
                type="notes"
                title={t('customers.noNotes')}
                description={t('customers.noNotesDesc')}
                action={
                  <Button>
                    <PlusIcon className="h-4 w-4 mr-1.5" />
                    {t('customers.addFirstNote')}
                  </Button>
                }
              />
            ) : (
              <div className="space-y-3">
                {notes.map((note: CustomerNote) => (
                  <div key={note.id} className="p-4 border border-gray-200 dark:border-gray-700 rounded-xl">
                    <div className="flex justify-between items-start mb-2">
                      <div className="flex items-center gap-2">
                        <Badge 
                          variant={
                            note.note_type === 'complaint' ? 'danger' :
                            note.note_type === 'follow_up' ? 'warning' :
                            note.note_type === 'internal' ? 'purple' : 'gray'
                          }
                          size="sm"
                        >
                          {note.note_type}
                        </Badge>
                        {note.is_pinned && (
                          <span className="text-yellow-500 text-sm">📌</span>
                        )}
                      </div>
                      <span className="text-xs text-gray-500">
                        {new Date(note.created_at).toLocaleDateString()}
                      </span>
                    </div>
                    <h4 className="font-medium text-gray-900 dark:text-white mb-1">{note.title}</h4>
                    <p className="text-gray-600 dark:text-gray-400 text-sm">{note.content}</p>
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
          <CardHeader 
            title={t('customers.documents')} 
            action={
              <Button size="sm">
                <PlusIcon className="h-4 w-4 mr-1.5" />
                {t('customers.uploadDocument')}
              </Button>
            }
          />
          <div className="p-5 pt-0">
            <EmptyState
              type="documents"
              title={t('customers.noDocuments')}
              description={t('customers.noDocumentsDesc')}
              action={
                <Button>
                  <PlusIcon className="h-4 w-4 mr-1.5" />
                  {t('customers.uploadFirst')}
                </Button>
              }
            />
          </div>
        </Card>
      )}
    </div>
  )
}

export default CustomerDetailPage
