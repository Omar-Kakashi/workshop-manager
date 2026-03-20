import { useState, useEffect } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useTranslation } from 'react-i18next'
import { customerService } from '@/services/api/customers'
import { Button, Input, Card, CardHeader, Select, PageHeader, PageLoading } from '@/components/ui'
import { UserIcon, BuildingOfficeIcon } from '@heroicons/react/24/outline'
import type { Customer } from '@/types'

type CustomerFormData = Omit<Customer, 'id' | 'customer_number' | 'display_name' | 'created_at' | 'updated_at' | 'total_jobs' | 'total_spent'>

const CustomerFormPage = () => {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const { t } = useTranslation()
  const queryClient = useQueryClient()
  const isEdit = !!id

  // Fetch existing customer for edit
  const { data: existingCustomer, isLoading: loadingCustomer } = useQuery({
    queryKey: ['customer', id],
    queryFn: () => customerService.get(id!),
    enabled: isEdit,
  })

  const [formData, setFormData] = useState<Partial<CustomerFormData>>({
    customer_type: 'individual',
    preferred_contact_method: 'phone',
    preferred_language: 'en',
    country: 'UAE',
    is_active: true,
    is_blacklisted: false,
    accepts_marketing: true,
    has_portal_access: false,
    is_corporate_account: false,
  })

  // Update form when customer data loads
  useEffect(() => {
    if (existingCustomer) {
      setFormData(existingCustomer)
    }
  }, [existingCustomer])

  const createMutation = useMutation({
    mutationFn: (data: Partial<Customer>) => customerService.create(data),
    onSuccess: (customer: Customer) => {
      queryClient.invalidateQueries({ queryKey: ['customers'] })
      navigate(`/customers/${customer.id}`)
    },
  })

  const updateMutation = useMutation({
    mutationFn: (data: Partial<Customer>) => customerService.update(id!, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['customer', id] })
      queryClient.invalidateQueries({ queryKey: ['customers'] })
      navigate(`/customers/${id}`)
    },
  })

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (isEdit) {
      updateMutation.mutate(formData)
    } else {
      createMutation.mutate(formData)
    }
  }

  const handleChange = (field: keyof CustomerFormData, value: unknown) => {
    setFormData((prev) => ({ ...prev, [field]: value }))
  }

  if (isEdit && loadingCustomer) {
    return <PageLoading text={t('common.loading')} />
  }

  const isLoading = createMutation.isPending || updateMutation.isPending
  const error = createMutation.error || updateMutation.error

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      {/* Header */}
      <PageHeader
        title={isEdit ? t('customers.editCustomer') : t('customers.newCustomer')}
        subtitle={isEdit ? t('customers.editCustomerDesc') : t('customers.newCustomerDesc')}
        backTo={isEdit ? `/customers/${id}` : '/customers'}
      />

      {/* Error Alert */}
      {error && (
        <div className="bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 text-red-600 dark:text-red-400 p-4 rounded-xl text-sm">
          {(error as Error).message || t('common.error')}
        </div>
      )}

      <form onSubmit={handleSubmit} className="space-y-6">
        {/* Customer Type */}
        <Card>
          <CardHeader title={t('customers.customerType')} />
          <div className="p-5 pt-0 flex gap-4">
            <label className={`flex-1 p-5 border-2 rounded-xl cursor-pointer transition-all ${
              formData.customer_type === 'individual' 
                ? 'border-primary-500 bg-primary-50 dark:bg-primary-900/20 ring-2 ring-primary-500/20' 
                : 'border-gray-200 dark:border-gray-700 hover:bg-gray-50 dark:hover:bg-gray-800'
            }`}>
              <input
                type="radio"
                name="customer_type"
                value="individual"
                checked={formData.customer_type === 'individual'}
                onChange={() => handleChange('customer_type', 'individual')}
                className="sr-only"
              />
              <div className="text-center">
                <div className="mx-auto w-12 h-12 rounded-xl bg-gray-100 dark:bg-gray-700 flex items-center justify-center mb-3">
                  <UserIcon className="h-6 w-6 text-gray-600 dark:text-gray-300" />
                </div>
                <div className="font-medium text-gray-900 dark:text-white">{t('customers.individual')}</div>
                <div className="text-xs text-gray-500 mt-1">{t('customers.individualDesc')}</div>
              </div>
            </label>
            <label className={`flex-1 p-5 border-2 rounded-xl cursor-pointer transition-all ${
              formData.customer_type === 'company' 
                ? 'border-primary-500 bg-primary-50 dark:bg-primary-900/20 ring-2 ring-primary-500/20' 
                : 'border-gray-200 dark:border-gray-700 hover:bg-gray-50 dark:hover:bg-gray-800'
            }`}>
              <input
                type="radio"
                name="customer_type"
                value="company"
                checked={formData.customer_type === 'company'}
                onChange={() => handleChange('customer_type', 'company')}
                className="sr-only"
              />
              <div className="text-center">
                <div className="mx-auto w-12 h-12 rounded-xl bg-gray-100 dark:bg-gray-700 flex items-center justify-center mb-3">
                  <BuildingOfficeIcon className="h-6 w-6 text-gray-600 dark:text-gray-300" />
                </div>
                <div className="font-medium text-gray-900 dark:text-white">{t('customers.company')}</div>
                <div className="text-xs text-gray-500 mt-1">{t('customers.companyDesc')}</div>
              </div>
            </label>
          </div>
        </Card>

        {/* Basic Info */}
        <Card>
          <CardHeader title={t('customers.basicInfo')} />
          <div className="p-5 pt-0 grid grid-cols-1 md:grid-cols-2 gap-4">
            <Input
              label={t('customers.firstName')}
              value={formData.first_name || ''}
              onChange={(e) => handleChange('first_name', e.target.value)}
              required
            />
            <Input
              label={t('customers.lastName')}
              value={formData.last_name || ''}
              onChange={(e) => handleChange('last_name', e.target.value)}
              required
            />
            
            {formData.customer_type === 'company' && (
              <>
                <div className="md:col-span-2">
                  <Input
                    label={t('customers.companyName')}
                    value={formData.company_name || ''}
                    onChange={(e) => handleChange('company_name', e.target.value)}
                    required
                  />
                </div>
                <Input
                  label={t('customers.taxId')}
                  value={formData.tax_id || ''}
                  onChange={(e) => handleChange('tax_id', e.target.value)}
                />
                <Input
                  label={t('customers.contactPerson')}
                  value={formData.contact_person || ''}
                  onChange={(e) => handleChange('contact_person', e.target.value)}
                />
              </>
            )}
          </div>
        </Card>

        {/* Contact Info */}
        <Card>
          <CardHeader title={t('customers.contactInfo')} />
          <div className="p-5 pt-0 grid grid-cols-1 md:grid-cols-2 gap-4">
            <Input
              label={t('customers.phone')}
              type="tel"
              value={formData.phone || ''}
              onChange={(e) => handleChange('phone', e.target.value)}
              required
            />
            <Input
              label={t('customers.phoneSecondary')}
              type="tel"
              value={formData.phone_secondary || ''}
              onChange={(e) => handleChange('phone_secondary', e.target.value)}
            />
            <Input
              label={t('customers.email')}
              type="email"
              value={formData.email || ''}
              onChange={(e) => handleChange('email', e.target.value)}
            />
            <Select
              label={t('customers.preferredContact')}
              options={[
                { value: 'phone', label: t('customers.phone') },
                { value: 'email', label: t('customers.email') },
                { value: 'whatsapp', label: 'WhatsApp' },
                { value: 'sms', label: 'SMS' },
              ]}
              value={formData.preferred_contact_method || 'phone'}
              onChange={(e) => handleChange('preferred_contact_method', e.target.value)}
            />
          </div>
        </Card>

        {/* Address */}
        <Card>
          <CardHeader title={t('customers.address')} />
          <div className="p-5 pt-0 grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="md:col-span-2">
              <Input
                label={t('customers.addressLine1')}
                value={formData.address_line_1 || ''}
                onChange={(e) => handleChange('address_line_1', e.target.value)}
              />
            </div>
            <div className="md:col-span-2">
              <Input
                label={t('customers.addressLine2')}
                value={formData.address_line_2 || ''}
                onChange={(e) => handleChange('address_line_2', e.target.value)}
              />
            </div>
            <Input
              label={t('customers.city')}
              value={formData.city || ''}
              onChange={(e) => handleChange('city', e.target.value)}
            />
            <Input
              label={t('customers.state')}
              value={formData.state || ''}
              onChange={(e) => handleChange('state', e.target.value)}
            />
            <Input
              label={t('customers.postalCode')}
              value={formData.postal_code || ''}
              onChange={(e) => handleChange('postal_code', e.target.value)}
            />
            <Select
              label={t('customers.country')}
              options={[
                { value: 'UAE', label: 'UAE' },
                { value: 'Saudi Arabia', label: 'Saudi Arabia' },
                { value: 'Qatar', label: 'Qatar' },
                { value: 'Kuwait', label: 'Kuwait' },
                { value: 'Bahrain', label: 'Bahrain' },
                { value: 'Oman', label: 'Oman' },
                { value: 'Egypt', label: 'Egypt' },
              ]}
              value={formData.country || 'UAE'}
              onChange={(e) => handleChange('country', e.target.value)}
            />
          </div>
        </Card>

        {/* Settings */}
        <Card>
          <CardHeader title={t('customers.settings')} />
          <div className="p-5 pt-0 space-y-5">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <Select
                label={t('customers.preferredLanguage')}
                options={[
                  { value: 'en', label: 'English' },
                  { value: 'ar', label: 'العربية' },
                ]}
                value={formData.preferred_language || 'en'}
                onChange={(e) => handleChange('preferred_language', e.target.value)}
              />
              <Input
                label={t('customers.referralSource')}
                value={formData.referral_source || ''}
                onChange={(e) => handleChange('referral_source', e.target.value)}
                placeholder={t('customers.referralSourcePlaceholder')}
              />
            </div>
            
            <div className="space-y-3 pt-2">
              <label className="flex items-center gap-3 cursor-pointer group">
                <input
                  type="checkbox"
                  checked={formData.accepts_marketing}
                  onChange={(e) => handleChange('accepts_marketing', e.target.checked)}
                  className="w-4 h-4 text-primary-600 rounded border-gray-300 dark:border-gray-600 focus:ring-primary-500"
                />
                <span className="text-gray-700 dark:text-gray-300 group-hover:text-gray-900 dark:group-hover:text-white transition-colors">
                  {t('customers.acceptsMarketing')}
                </span>
              </label>
              <label className="flex items-center gap-3 cursor-pointer group">
                <input
                  type="checkbox"
                  checked={formData.has_portal_access}
                  onChange={(e) => handleChange('has_portal_access', e.target.checked)}
                  className="w-4 h-4 text-primary-600 rounded border-gray-300 dark:border-gray-600 focus:ring-primary-500"
                />
                <span className="text-gray-700 dark:text-gray-300 group-hover:text-gray-900 dark:group-hover:text-white transition-colors">
                  {t('customers.enablePortalAccess')}
                </span>
              </label>
              <label className="flex items-center gap-3 cursor-pointer group">
                <input
                  type="checkbox"
                  checked={formData.is_corporate_account}
                  onChange={(e) => handleChange('is_corporate_account', e.target.checked)}
                  className="w-4 h-4 text-primary-600 rounded border-gray-300 dark:border-gray-600 focus:ring-primary-500"
                />
                <span className="text-gray-700 dark:text-gray-300 group-hover:text-gray-900 dark:group-hover:text-white transition-colors">
                  {t('customers.corporateAccount')}
                </span>
              </label>
            </div>

            {formData.is_corporate_account && (
              <div className="grid grid-cols-2 gap-4 pt-2 border-t border-gray-100 dark:border-gray-700 mt-4">
                <Input
                  label={t('customers.creditLimit')}
                  type="number"
                  value={formData.credit_limit || ''}
                  onChange={(e) => handleChange('credit_limit', parseFloat(e.target.value))}
                />
                <Input
                  label={t('customers.paymentTermsDays')}
                  type="number"
                  value={formData.payment_terms_days || ''}
                  onChange={(e) => handleChange('payment_terms_days', parseInt(e.target.value))}
                />
              </div>
            )}
          </div>
        </Card>

        {/* Notes */}
        <Card>
          <CardHeader title={t('customers.notes')} />
          <div className="p-5 pt-0">
            <textarea
              className="input-base min-h-[120px] resize-y"
              rows={4}
              value={formData.notes || ''}
              onChange={(e) => handleChange('notes', e.target.value)}
              placeholder={t('customers.notesPlaceholder')}
            />
          </div>
        </Card>

        {/* Actions */}
        <div className="flex justify-end gap-3 pt-4">
          <Button variant="outline" type="button" onClick={() => navigate(-1)}>
            {t('common.cancel')}
          </Button>
          <Button type="submit" disabled={isLoading}>
            {isLoading ? t('common.saving') : isEdit ? t('common.save') : t('customers.createCustomer')}
          </Button>
        </div>
      </form>
    </div>
  )
}

export default CustomerFormPage
