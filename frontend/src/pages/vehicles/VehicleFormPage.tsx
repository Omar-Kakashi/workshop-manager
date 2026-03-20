import { useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useParams, useNavigate, Link } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { vehicleService, customerService } from '@/services/api'
import { Button, Card, Input } from '@/components/ui'
import type { Customer, Vehicle } from '@/types'

const VehicleFormPage = () => {
  const { t } = useTranslation()
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  const isEdit = !!id

  const [vinLoading, setVinLoading] = useState(false)
  const [formData, setFormData] = useState({
    customer: '',
    make: '',
    model: '',
    year: new Date().getFullYear(),
    vin: '',
    license_plate: '',
    color: '',
    engine_type: '',
    transmission: '',
    fuel_type: '',
    current_mileage: '',
    insurance_company: '',
    insurance_expiry: '',
    notes: '',
  })

  // Load existing vehicle data if editing
  useQuery({
    queryKey: ['vehicle', id],
    queryFn: () => vehicleService.get(id!),
    enabled: isEdit,
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    onSuccess: (data: any) => {
      setFormData({
        customer: data.customer || '',
        make: data.make || '',
        model: data.model || '',
        year: data.year || new Date().getFullYear(),
        vin: data.vin || '',
        license_plate: data.license_plate || '',
        color: data.color || '',
        engine_type: data.engine_type || '',
        transmission: data.transmission || '',
        fuel_type: data.fuel_type || '',
        current_mileage: data.current_mileage?.toString() || '',
        insurance_company: data.insurance_company || '',
        insurance_expiry: data.insurance_expiry || '',
        notes: data.notes || '',
      })
    } 
  } as Parameters<typeof useQuery>[0])

  // Load customers for dropdown
  const { data: customersData } = useQuery({
    queryKey: ['customers-list'],
    queryFn: () => customerService.list({ page_size: 1000 }),
  })

  const saveMutation = useMutation({
    mutationFn: (data: typeof formData) => {
      const payload = {
        ...data,
        current_mileage: data.current_mileage ? parseInt(data.current_mileage) : undefined,
        customer: data.customer || undefined,
        transmission: (data.transmission || undefined) as Vehicle['transmission'] | undefined,
        fuel_type: (data.fuel_type || undefined) as Vehicle['fuel_type'] | undefined,
      }
      return isEdit
        ? vehicleService.update(id!, payload)
        : vehicleService.create(payload)
    },
    onSuccess: (data) => {
      queryClient.invalidateQueries({ queryKey: ['vehicles'] })
      navigate(`/vehicles/${data.id}`)
    },
  })

  const handleVinDecode = async () => {
    if (!formData.vin || formData.vin.length < 11) {
      alert(t('vehicles.vinTooShort'))
      return
    }

    setVinLoading(true)
    try {
      const decoded = await vehicleService.decodeVin(formData.vin)
      setFormData((prev) => ({
        ...prev,
        make: decoded.make || prev.make,
        model: decoded.model || prev.model,
        year: decoded.year || prev.year,
        engine_type: decoded.engine_type || prev.engine_type,
        fuel_type: decoded.fuel_type || prev.fuel_type,
      }))
    } catch (error) {
      console.error('VIN decode failed:', error)
      alert(t('vehicles.vinDecodeFailed'))
    } finally {
      setVinLoading(false)
    }
  }

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    saveMutation.mutate(formData)
  }

  const handleChange = (
    e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement | HTMLTextAreaElement>
  ) => {
    const { name, value } = e.target
    setFormData((prev) => ({ ...prev, [name]: value }))
  }

  return (
    <div className="p-6 max-w-4xl mx-auto">
      {/* Header */}
      <div className="mb-6">
        <div className="flex items-center gap-2 text-sm text-gray-500 mb-2">
          <Link to="/vehicles" className="hover:text-primary-600">
            {t('vehicles.title')}
          </Link>
          <span>/</span>
          <span>{isEdit ? t('common.edit') : t('common.new')}</span>
        </div>
        <h1 className="text-2xl font-bold text-gray-900">
          {isEdit ? t('vehicles.editVehicle') : t('vehicles.addVehicle')}
        </h1>
      </div>

      <form onSubmit={handleSubmit} className="space-y-6">
        {/* Customer Selection */}
        <Card>
          <h2 className="text-lg font-semibold mb-4">{t('vehicles.owner')}</h2>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              {t('customers.customer')}
            </label>
            <select
              name="customer"
              value={formData.customer}
              onChange={handleChange}
              className="w-full border border-gray-300 rounded-lg px-3 py-2"
            >
              <option value="">{t('common.selectOne')}</option>
              {customersData?.results?.map((customer: Customer) => (
                <option key={customer.id} value={customer.id}>
                  {customer.display_name}
                </option>
              ))}
            </select>
          </div>
        </Card>

        {/* VIN Decode */}
        <Card>
          <h2 className="text-lg font-semibold mb-4">{t('vehicles.vinDecode')}</h2>
          <div className="flex gap-4">
            <div className="flex-1">
              <Input
                name="vin"
                label={t('vehicles.vin')}
                value={formData.vin}
                onChange={handleChange}
                placeholder="1HGBH41JXMN109186"
                maxLength={17}
              />
            </div>
            <div className="flex items-end">
              <Button
                type="button"
                variant="outline"
                onClick={handleVinDecode}
                disabled={vinLoading}
              >
                {vinLoading ? t('common.loading') : t('vehicles.decodeVin')}
              </Button>
            </div>
          </div>
          <p className="text-xs text-gray-500 mt-2">{t('vehicles.vinDecodeHint')}</p>
        </Card>

        {/* Basic Vehicle Info */}
        <Card>
          <h2 className="text-lg font-semibold mb-4">{t('vehicles.basicInfo')}</h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <Input
              name="make"
              label={t('vehicles.make')}
              value={formData.make}
              onChange={handleChange}
              required
              placeholder="Toyota"
            />
            <Input
              name="model"
              label={t('vehicles.model')}
              value={formData.model}
              onChange={handleChange}
              required
              placeholder="Camry"
            />
            <Input
              name="year"
              label={t('vehicles.year')}
              type="number"
              value={formData.year}
              onChange={handleChange}
              required
              min={1900}
              max={new Date().getFullYear() + 1}
            />
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mt-4">
            <Input
              name="license_plate"
              label={t('vehicles.licensePlate')}
              value={formData.license_plate}
              onChange={handleChange}
              required
              placeholder="ABC 1234"
            />
            <Input
              name="color"
              label={t('vehicles.color')}
              value={formData.color}
              onChange={handleChange}
              placeholder="Silver"
            />
          </div>
        </Card>

        {/* Technical Info */}
        <Card>
          <h2 className="text-lg font-semibold mb-4">{t('vehicles.technicalInfo')}</h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <Input
              name="engine_type"
              label={t('vehicles.engineType')}
              value={formData.engine_type}
              onChange={handleChange}
              placeholder="2.5L 4-Cylinder"
            />
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                {t('vehicles.transmission')}
              </label>
              <select
                name="transmission"
                value={formData.transmission}
                onChange={handleChange}
                className="w-full border border-gray-300 rounded-lg px-3 py-2"
              >
                <option value="">{t('common.selectOne')}</option>
                <option value="automatic">{t('vehicles.transmissions.automatic')}</option>
                <option value="manual">{t('vehicles.transmissions.manual')}</option>
                <option value="cvt">{t('vehicles.transmissions.cvt')}</option>
                <option value="dct">{t('vehicles.transmissions.dct')}</option>
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                {t('vehicles.fuelType')}
              </label>
              <select
                name="fuel_type"
                value={formData.fuel_type}
                onChange={handleChange}
                className="w-full border border-gray-300 rounded-lg px-3 py-2"
              >
                <option value="">{t('common.selectOne')}</option>
                <option value="petrol">{t('vehicles.fuelTypes.petrol')}</option>
                <option value="diesel">{t('vehicles.fuelTypes.diesel')}</option>
                <option value="electric">{t('vehicles.fuelTypes.electric')}</option>
                <option value="hybrid">{t('vehicles.fuelTypes.hybrid')}</option>
                <option value="lpg">{t('vehicles.fuelTypes.lpg')}</option>
              </select>
            </div>
          </div>

          <div className="mt-4">
            <Input
              name="current_mileage"
              label={t('vehicles.currentMileage')}
              type="number"
              value={formData.current_mileage}
              onChange={handleChange}
              placeholder="50000"
              min={0}
            />
          </div>
        </Card>

        {/* Insurance */}
        <Card>
          <h2 className="text-lg font-semibold mb-4">{t('vehicles.insurance')}</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <Input
              name="insurance_company"
              label={t('vehicles.insuranceCompany')}
              value={formData.insurance_company}
              onChange={handleChange}
              placeholder="Company Name"
            />
            <Input
              name="insurance_expiry"
              label={t('vehicles.insuranceExpiry')}
              type="date"
              value={formData.insurance_expiry}
              onChange={handleChange}
            />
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
            placeholder={t('vehicles.notesPlaceholder')}
          />
        </Card>

        {/* Actions */}
        <div className="flex justify-end gap-4">
          <Button
            type="button"
            variant="outline"
            onClick={() => navigate('/vehicles')}
          >
            {t('common.cancel')}
          </Button>
          <Button type="submit" disabled={saveMutation.isPending}>
            {saveMutation.isPending ? t('common.saving') : t('common.save')}
          </Button>
        </div>
      </form>
    </div>
  )
}

export default VehicleFormPage
