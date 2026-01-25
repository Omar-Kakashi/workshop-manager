import { useState, useEffect } from 'react'
import { useNavigate, useParams, useSearchParams } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { 
  PlusIcon, 
  TrashIcon, 
  PaperAirplaneIcon,
  CheckCircleIcon,
  XCircleIcon,
  DocumentDuplicateIcon
} from '@heroicons/react/24/outline'
import { Button, Card, Input } from '../../components/ui'
import { operationsApi, customersApi, vehiclesApi } from '../../services/api'
import type { Quote, QuoteItem, Customer, Vehicle, JobCard } from '../../types'

type QuoteItemType = 'labor' | 'part' | 'sublet'

interface QuoteItemForm {
  id?: number
  type: QuoteItemType
  description: string
  quantity: number
  unit_price: number
  total: number
  is_approved: boolean | null
}

const defaultQuoteItem: QuoteItemForm = {
  type: 'labor',
  description: '',
  quantity: 1,
  unit_price: 0,
  total: 0,
  is_approved: null
}

export default function QuoteBuilderPage() {
  const { t } = useTranslation()
  const navigate = useNavigate()
  const { id } = useParams()
  const [searchParams] = useSearchParams()
  const jobId = searchParams.get('job')

  const [loading, setLoading] = useState(false)
  const [saving, setSaving] = useState(false)
  
  // Quote data
  const [quoteNumber, setQuoteNumber] = useState('')
  const [status, setStatus] = useState<string>('draft')
  const [customerId, setCustomerId] = useState<number | null>(null)
  const [vehicleId, setVehicleId] = useState<number | null>(null)
  const [jobCardId, setJobCardId] = useState<number | null>(null)
  const [validUntil, setValidUntil] = useState('')
  const [notes, setNotes] = useState('')
  const [taxRate, setTaxRate] = useState(5) // Default 5% VAT
  const [discount, setDiscount] = useState(0)
  const [discountReason, setDiscountReason] = useState('')
  
  // Line items
  const [items, setItems] = useState<QuoteItemForm[]>([{ ...defaultQuoteItem }])
  
  // Lookup data
  const [customers, setCustomers] = useState<Customer[]>([])
  const [vehicles, setVehicles] = useState<Vehicle[]>([])
  const [selectedCustomer, setSelectedCustomer] = useState<Customer | null>(null)
  const [selectedVehicle, setSelectedVehicle] = useState<Vehicle | null>(null)
  const [linkedJob, setLinkedJob] = useState<JobCard | null>(null)

  const isEditing = !!id

  // Calculate totals
  const subtotal = items.reduce((sum, item) => sum + item.total, 0)
  const taxAmount = (subtotal - discount) * (taxRate / 100)
  const total = subtotal - discount + taxAmount

  useEffect(() => {
    loadInitialData()
  }, [id, jobId])

  useEffect(() => {
    // Load vehicles when customer changes
    if (customerId) {
      loadCustomerVehicles(customerId)
    } else {
      setVehicles([])
    }
  }, [customerId])

  async function loadInitialData() {
    setLoading(true)
    try {
      // Load customers
      const customersRes = await customersApi.getCustomers()
      setCustomers(customersRes.data.results || customersRes.data)

      // If editing, load quote
      if (id) {
        const quoteRes = await operationsApi.getQuote(Number(id))
        const quote = quoteRes.data
        setQuoteNumber(quote.quote_number)
        setStatus(quote.status)
        setCustomerId(quote.customer?.id || null)
        setVehicleId(quote.vehicle?.id || null)
        setJobCardId(quote.job_card?.id || null)
        setValidUntil(quote.valid_until?.split('T')[0] || '')
        setNotes(quote.notes || '')
        setTaxRate(Number(quote.tax_rate) || 5)
        setDiscount(Number(quote.discount) || 0)
        setDiscountReason(quote.discount_reason || '')
        
        if (quote.items && quote.items.length > 0) {
          setItems(quote.items.map((item: any) => ({
            id: item.id,
            type: item.item_type as QuoteItemType,
            description: item.description,
            quantity: Number(item.quantity),
            unit_price: Number(item.unit_price),
            total: Number(item.total),
            is_approved: item.is_approved
          })))
        }

        if (quote.customer) setSelectedCustomer(quote.customer)
        if (quote.vehicle) setSelectedVehicle(quote.vehicle)
        if (quote.job_card) setLinkedJob(quote.job_card)
      }

      // If creating from job, load job data
      if (jobId && !id) {
        const jobRes = await operationsApi.getJob(Number(jobId))
        const job = jobRes.data
        setJobCardId(job.id)
        setLinkedJob(job)
        if (job.customer) {
          setCustomerId(job.customer.id)
          setSelectedCustomer(job.customer)
        }
        if (job.vehicle) {
          setVehicleId(job.vehicle.id)
          setSelectedVehicle(job.vehicle)
        }
      }
    } catch (error) {
      console.error('Failed to load data:', error)
    } finally {
      setLoading(false)
    }
  }

  async function loadCustomerVehicles(customerId: number) {
    try {
      const res = await vehiclesApi.getVehicles({ customer: customerId })
      setVehicles(res.data.results || res.data)
    } catch (error) {
      console.error('Failed to load vehicles:', error)
    }
  }

  function handleCustomerChange(customerId: number) {
    setCustomerId(customerId)
    setVehicleId(null)
    const customer = customers.find(c => c.id === customerId)
    setSelectedCustomer(customer || null)
  }

  function handleItemChange(index: number, field: keyof QuoteItemForm, value: any) {
    const newItems = [...items]
    newItems[index] = { ...newItems[index], [field]: value }
    
    // Recalculate total when quantity or price changes
    if (field === 'quantity' || field === 'unit_price') {
      newItems[index].total = newItems[index].quantity * newItems[index].unit_price
    }
    
    setItems(newItems)
  }

  function addItem() {
    setItems([...items, { ...defaultQuoteItem }])
  }

  function removeItem(index: number) {
    if (items.length > 1) {
      setItems(items.filter((_, i) => i !== index))
    }
  }

  function duplicateItem(index: number) {
    const itemToCopy = { ...items[index], id: undefined }
    setItems([...items, itemToCopy])
  }

  async function handleSave(sendToCustomer = false) {
    setSaving(true)
    try {
      const quoteData = {
        customer: customerId,
        vehicle: vehicleId,
        job_card: jobCardId,
        valid_until: validUntil || null,
        notes,
        tax_rate: taxRate,
        discount,
        discount_reason: discountReason,
        items: items.map(item => ({
          item_type: item.type,
          description: item.description,
          quantity: item.quantity,
          unit_price: item.unit_price,
        }))
      }

      let quote
      if (isEditing) {
        quote = await operationsApi.updateQuote(Number(id), quoteData)
      } else {
        quote = await operationsApi.createQuote(quoteData)
      }

      if (sendToCustomer) {
        await operationsApi.sendQuote(quote.data.id)
      }

      navigate('/quotes')
    } catch (error) {
      console.error('Failed to save quote:', error)
    } finally {
      setSaving(false)
    }
  }

  async function handleApprove() {
    if (!id) return
    try {
      await operationsApi.approveQuote(Number(id))
      navigate('/quotes')
    } catch (error) {
      console.error('Failed to approve quote:', error)
    }
  }

  async function handleReject() {
    if (!id) return
    const reason = prompt(t('quotes.rejectReason', 'Rejection reason:'))
    try {
      await operationsApi.rejectQuote(Number(id), reason || '')
      navigate('/quotes')
    } catch (error) {
      console.error('Failed to reject quote:', error)
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900 dark:text-white">
            {isEditing ? t('quotes.editQuote') : t('quotes.createQuote')}
          </h1>
          {quoteNumber && (
            <p className="text-gray-600 dark:text-gray-400">
              {t('quotes.quoteNumber')}: {quoteNumber}
            </p>
          )}
        </div>
        <div className="flex items-center gap-3">
          {isEditing && status === 'sent' && (
            <>
              <Button
                variant="outline"
                onClick={handleReject}
                className="text-red-600 border-red-600 hover:bg-red-50"
              >
                <XCircleIcon className="h-5 w-5 mr-2" />
                {t('quotes.markRejected')}
              </Button>
              <Button
                variant="primary"
                onClick={handleApprove}
                className="bg-green-600 hover:bg-green-700"
              >
                <CheckCircleIcon className="h-5 w-5 mr-2" />
                {t('quotes.markApproved')}
              </Button>
            </>
          )}
          <Button variant="outline" onClick={() => navigate('/quotes')}>
            {t('common.cancel')}
          </Button>
          <Button
            variant="outline"
            onClick={() => handleSave(false)}
            disabled={saving}
          >
            {t('common.save')}
          </Button>
          {status === 'draft' && (
            <Button
              variant="primary"
              onClick={() => handleSave(true)}
              disabled={saving}
            >
              <PaperAirplaneIcon className="h-5 w-5 mr-2" />
              {t('quotes.sendToCustomer')}
            </Button>
          )}
        </div>
      </div>

      {/* Linked Job Card */}
      {linkedJob && (
        <Card className="bg-blue-50 dark:bg-blue-900/20 border-blue-200 dark:border-blue-800">
          <div className="p-4">
            <p className="text-sm text-blue-800 dark:text-blue-200">
              <strong>{t('quotes.linkedToJob')}:</strong> {linkedJob.job_number} - {linkedJob.customer_request}
            </p>
          </div>
        </Card>
      )}

      {/* Customer & Vehicle Selection */}
      <Card>
        <div className="p-6">
          <h2 className="text-lg font-semibold mb-4">{t('quotes.customerDetails')}</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                {t('jobs.customer')} *
              </label>
              <select
                value={customerId || ''}
                onChange={(e) => handleCustomerChange(Number(e.target.value))}
                className="w-full rounded-lg border-gray-300 dark:border-gray-600 dark:bg-gray-700"
                disabled={!!linkedJob}
              >
                <option value="">{t('customers.selectCustomer')}</option>
                {customers.map(customer => (
                  <option key={customer.id} value={customer.id}>
                    {customer.first_name} {customer.last_name}
                    {customer.company_name && ` (${customer.company_name})`}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                {t('jobs.vehicle')}
              </label>
              <select
                value={vehicleId || ''}
                onChange={(e) => setVehicleId(Number(e.target.value) || null)}
                className="w-full rounded-lg border-gray-300 dark:border-gray-600 dark:bg-gray-700"
                disabled={!customerId || !!linkedJob}
              >
                <option value="">{t('vehicles.selectVehicle')}</option>
                {vehicles.map(vehicle => (
                  <option key={vehicle.id} value={vehicle.id}>
                    {vehicle.year} {vehicle.make} {vehicle.model} - {vehicle.license_plate}
                  </option>
                ))}
              </select>
            </div>
          </div>
        </div>
      </Card>

      {/* Quote Items */}
      <Card>
        <div className="p-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold">{t('quotes.items')}</h2>
            <Button variant="outline" onClick={addItem}>
              <PlusIcon className="h-5 w-5 mr-2" />
              {t('quotes.addItem')}
            </Button>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b border-gray-200 dark:border-gray-700">
                  <th className="py-3 px-2 text-left text-sm font-medium text-gray-500">#</th>
                  <th className="py-3 px-2 text-left text-sm font-medium text-gray-500">{t('quotes.itemType')}</th>
                  <th className="py-3 px-2 text-left text-sm font-medium text-gray-500">{t('quotes.description')}</th>
                  <th className="py-3 px-2 text-right text-sm font-medium text-gray-500">{t('quotes.quantity')}</th>
                  <th className="py-3 px-2 text-right text-sm font-medium text-gray-500">{t('quotes.unitPrice')}</th>
                  <th className="py-3 px-2 text-right text-sm font-medium text-gray-500">{t('quotes.lineTotal')}</th>
                  <th className="py-3 px-2 text-center text-sm font-medium text-gray-500">{t('common.actions')}</th>
                </tr>
              </thead>
              <tbody>
                {items.map((item, index) => (
                  <tr key={index} className="border-b border-gray-100 dark:border-gray-800">
                    <td className="py-3 px-2 text-gray-600">{index + 1}</td>
                    <td className="py-3 px-2">
                      <select
                        value={item.type}
                        onChange={(e) => handleItemChange(index, 'type', e.target.value)}
                        className="w-24 rounded border-gray-300 dark:border-gray-600 dark:bg-gray-700 text-sm"
                      >
                        <option value="labor">{t('quotes.labor')}</option>
                        <option value="part">{t('quotes.part')}</option>
                        <option value="sublet">{t('quotes.sublet')}</option>
                      </select>
                    </td>
                    <td className="py-3 px-2">
                      <input
                        type="text"
                        value={item.description}
                        onChange={(e) => handleItemChange(index, 'description', e.target.value)}
                        className="w-full rounded border-gray-300 dark:border-gray-600 dark:bg-gray-700 text-sm"
                        placeholder={t('quotes.description')}
                      />
                    </td>
                    <td className="py-3 px-2">
                      <input
                        type="number"
                        value={item.quantity}
                        onChange={(e) => handleItemChange(index, 'quantity', Number(e.target.value))}
                        className="w-20 text-right rounded border-gray-300 dark:border-gray-600 dark:bg-gray-700 text-sm"
                        min="1"
                        step="1"
                      />
                    </td>
                    <td className="py-3 px-2">
                      <input
                        type="number"
                        value={item.unit_price}
                        onChange={(e) => handleItemChange(index, 'unit_price', Number(e.target.value))}
                        className="w-28 text-right rounded border-gray-300 dark:border-gray-600 dark:bg-gray-700 text-sm"
                        min="0"
                        step="0.01"
                      />
                    </td>
                    <td className="py-3 px-2 text-right font-medium">
                      {item.total.toFixed(2)}
                    </td>
                    <td className="py-3 px-2">
                      <div className="flex items-center justify-center gap-1">
                        <button
                          onClick={() => duplicateItem(index)}
                          className="p-1 text-gray-400 hover:text-blue-600"
                          title={t('common.duplicate')}
                        >
                          <DocumentDuplicateIcon className="h-5 w-5" />
                        </button>
                        <button
                          onClick={() => removeItem(index)}
                          className="p-1 text-gray-400 hover:text-red-600"
                          title={t('common.delete')}
                          disabled={items.length === 1}
                        >
                          <TrashIcon className="h-5 w-5" />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </Card>

      {/* Totals & Settings */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Quote Settings */}
        <Card>
          <div className="p-6">
            <h2 className="text-lg font-semibold mb-4">{t('quotes.settings')}</h2>
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                  {t('quotes.validUntil')}
                </label>
                <input
                  type="date"
                  value={validUntil}
                  onChange={(e) => setValidUntil(e.target.value)}
                  className="w-full rounded-lg border-gray-300 dark:border-gray-600 dark:bg-gray-700"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                  {t('quotes.taxRate', 'Tax Rate')} (%)
                </label>
                <input
                  type="number"
                  value={taxRate}
                  onChange={(e) => setTaxRate(Number(e.target.value))}
                  className="w-full rounded-lg border-gray-300 dark:border-gray-600 dark:bg-gray-700"
                  min="0"
                  max="100"
                  step="0.1"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                  {t('quotes.discount')}
                </label>
                <input
                  type="number"
                  value={discount}
                  onChange={(e) => setDiscount(Number(e.target.value))}
                  className="w-full rounded-lg border-gray-300 dark:border-gray-600 dark:bg-gray-700"
                  min="0"
                  step="0.01"
                />
              </div>
              {discount > 0 && (
                <div>
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                    {t('quotes.discountReason', 'Discount Reason')}
                  </label>
                  <input
                    type="text"
                    value={discountReason}
                    onChange={(e) => setDiscountReason(e.target.value)}
                    className="w-full rounded-lg border-gray-300 dark:border-gray-600 dark:bg-gray-700"
                  />
                </div>
              )}
              <div>
                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                  {t('quotes.notes', 'Notes')}
                </label>
                <textarea
                  value={notes}
                  onChange={(e) => setNotes(e.target.value)}
                  rows={3}
                  className="w-full rounded-lg border-gray-300 dark:border-gray-600 dark:bg-gray-700"
                />
              </div>
            </div>
          </div>
        </Card>

        {/* Totals */}
        <Card>
          <div className="p-6">
            <h2 className="text-lg font-semibold mb-4">{t('quotes.summary', 'Summary')}</h2>
            <div className="space-y-3">
              <div className="flex justify-between">
                <span className="text-gray-600 dark:text-gray-400">{t('quotes.subtotal')}</span>
                <span className="font-medium">{subtotal.toFixed(2)}</span>
              </div>
              {discount > 0 && (
                <div className="flex justify-between text-green-600">
                  <span>{t('quotes.discount')}</span>
                  <span>-{discount.toFixed(2)}</span>
                </div>
              )}
              <div className="flex justify-between">
                <span className="text-gray-600 dark:text-gray-400">
                  {t('quotes.tax')} ({taxRate}%)
                </span>
                <span className="font-medium">{taxAmount.toFixed(2)}</span>
              </div>
              <hr className="border-gray-200 dark:border-gray-700" />
              <div className="flex justify-between text-lg font-bold">
                <span>{t('quotes.total')}</span>
                <span className="text-primary-600">{total.toFixed(2)}</span>
              </div>
            </div>
          </div>
        </Card>
      </div>
    </div>
  )
}
