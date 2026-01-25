import { useState } from 'react'
import { useNavigate, useParams, useSearchParams } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useTranslation } from 'react-i18next'
import { customerService } from '@/services/api/customers'
import { Button } from '@/components/ui/Button'
import { Input } from '@/components/ui/Input'
import { Card } from '@/components/ui/Card'
import type { Customer } from '@/types'

type CustomerFormData = Omit<Customer, 'id' | 'customer_number' | 'display_name' | 'created_at' | 'updated_at' | 'total_jobs' | 'total_spent'>

const CustomerFormPage = () => {
  const { id } = useParams<{ id: string }>()
  const [searchParams] = useSearchParams()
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
    ...existingCustomer,
  })

  // Update form when customer data loads
  useState(() => {
    if (existingCustomer) {
      setFormData(existingCustomer)
    }
  })

  const createMutation = useMutation({
    mutationFn: (data: Partial<Customer>) => customerService.create(data),
    onSuccess: (customer) => {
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
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin h-8 w-8 border-4 border-primary-500 border-t-transparent rounded-full"></div>
      </div>
    )
  }

  const isLoading = createMutation.isPending || updateMutation.isPending

  return (
    <div className="p-6 max-w-4xl mx-auto">
      {/* Header */}
      <div className="mb-6">
        <button onClick={() => navigate(-1)} className="text-gray-500 hover:text-gray-700 mb-2">
          ← {t('common.back')}
        </button>
        <h1 className="text-2xl font-bold text-gray-900">
          {isEdit ? t('customers.editCustomer') : t('customers.newCustomer')}
        </h1>
      </div>

      <form onSubmit={handleSubmit}>
        {/* Customer Type */}
        <Card className="mb-6">
          <div className="p-6">
            <h3 className="text-lg font-semibold mb-4">{t('customers.customerType')}</h3>
            <div className="flex gap-4">
              <label className={`flex-1 p-4 border rounded-lg cursor-pointer transition-colors ${
                formData.customer_type === 'individual' ? 'border-primary-500 bg-primary-50' : 'border-gray-200 hover:bg-gray-50'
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
                  <span className="text-2xl">👤</span>
                  <div className="font-medium mt-2">{t('customers.individual')}</div>
                </div>
              </label>
              <label className={`flex-1 p-4 border rounded-lg cursor-pointer transition-colors ${
                formData.customer_type === 'company' ? 'border-primary-500 bg-primary-50' : 'border-gray-200 hover:bg-gray-50'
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
                  <span className="text-2xl">🏢</span>
                  <div className="font-medium mt-2">{t('customers.company')}</div>
                </div>
              </label>
            </div>
          </div>
        </Card>

        {/* Basic Info */}
        <Card className="mb-6">
          <div className="p-6">
            <h3 className="text-lg font-semibold mb-4">{t('customers.basicInfo')}</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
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
                  <Input
                    label={t('customers.companyName')}
                    value={formData.company_name || ''}
                    onChange={(e) => handleChange('company_name', e.target.value)}
                    required
                    className="md:col-span-2"
                  />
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
          </div>
        </Card>

        {/* Contact Info */}
        <Card className="mb-6">
          <div className="p-6">
            <h3 className="text-lg font-semibold mb-4">{t('customers.contactInfo')}</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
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
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  {t('customers.preferredContact')}
                </label>
                <select
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
                  value={formData.preferred_contact_method}
                  onChange={(e) => handleChange('preferred_contact_method', e.target.value)}
                >
                  <option value="phone">{t('customers.phone')}</option>
                  <option value="email">{t('customers.email')}</option>
                  <option value="whatsapp">WhatsApp</option>
                  <option value="sms">SMS</option>
                </select>
              </div>
            </div>
          </div>
        </Card>

        {/* Address */}
        <Card className="mb-6">
          <div className="p-6">
            <h3 className="text-lg font-semibold mb-4">{t('customers.address')}</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <Input
                label={t('customers.addressLine1')}
                value={formData.address_line_1 || ''}
                onChange={(e) => handleChange('address_line_1', e.target.value)}
                className="md:col-span-2"
              />
              <Input
                label={t('customers.addressLine2')}
                value={formData.address_line_2 || ''}
                onChange={(e) => handleChange('address_line_2', e.target.value)}
                className="md:col-span-2"
              />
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
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  {t('customers.country')}
                </label>
                <select
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
                  value={formData.country}
                  onChange={(e) => handleChange('country', e.target.value)}
                >
                  <option value="UAE">UAE</option>
                  <option value="Saudi Arabia">Saudi Arabia</option>
                  <option value="Qatar">Qatar</option>
                  <option value="Kuwait">Kuwait</option>
                  <option value="Bahrain">Bahrain</option>
                  <option value="Oman">Oman</option>
                  <option value="Egypt">Egypt</option>
                </select>
              </div>
            </div>
          </div>
        </Card>

        {/* Settings */}
        <Card className="mb-6">
          <div className="p-6">
            <h3 className="text-lg font-semibold mb-4">{t('customers.settings')}</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  {t('customers.preferredLanguage')}
                </label>
                <select
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
                  value={formData.preferred_language}
                  onChange={(e) => handleChange('preferred_language', e.target.value)}
                >
                  <option value="en">English</option>
                  <option value="ar">العربية</option>
                </select>
              </div>
              <Input
                label={t('customers.referralSource')}
                value={formData.referral_source || ''}
                onChange={(e) => handleChange('referral_source', e.target.value)}
                placeholder={t('customers.referralSourcePlaceholder')}
              />
            </div>
            
            <div className="mt-4 space-y-3">
              <label className="flex items-center gap-3">
                <input
                  type="checkbox"
                  checked={formData.accepts_marketing}
                  onChange={(e) => handleChange('accepts_marketing', e.target.checked)}
                  className="w-4 h-4 text-primary-600 rounded focus:ring-primary-500"
                />
                <span className="text-gray-700">{t('customers.acceptsMarketing')}</span>
              </label>
              <label className="flex items-center gap-3">
                <input
                  type="checkbox"
                  checked={formData.has_portal_access}
                  onChange={(e) => handleChange('has_portal_access', e.target.checked)}
                  className="w-4 h-4 text-primary-600 rounded focus:ring-primary-500"
                />
                <span className="text-gray-700">{t('customers.enablePortalAccess')}</span>
              </label>
              <label className="flex items-center gap-3">
                <input
                  type="checkbox"
                  checked={formData.is_corporate_account}
                  onChange={(e) => handleChange('is_corporate_account', e.target.checked)}
                  className="w-4 h-4 text-primary-600 rounded focus:ring-primary-500"
                />
                <span className="text-gray-700">{t('customers.corporateAccount')}</span>
              </label>
            </div>

            {formData.is_corporate_account && (
              <div className="mt-4 grid grid-cols-2 gap-4">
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
        <Card className="mb-6">
          <div className="p-6">
            <h3 className="text-lg font-semibold mb-4">{t('customers.notes')}</h3>
            <textarea
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
              rows={4}
              value={formData.notes || ''}
              onChange={(e) => handleChange('notes', e.target.value)}
              placeholder={t('customers.notesPlaceholder')}
            />
          </div>
        </Card>

        {/* Actions */}
        <div className="flex justify-end gap-4">
          <Button variant="secondary" type="button" onClick={() => navigate(-1)}>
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
