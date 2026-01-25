import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Link, useNavigate } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { customerService, CustomerFilters } from '@/services/api/customers'
import { Button } from '@/components/ui/Button'
import { Input } from '@/components/ui/Input'
import { Card } from '@/components/ui/Card'
import type { Customer } from '@/types'

const CustomerListPage = () => {
  const { t } = useTranslation()
  const navigate = useNavigate()
  const [filters, setFilters] = useState<CustomerFilters>({
    page: 1,
    page_size: 20,
  })
  const [search, setSearch] = useState('')

  const { data, isLoading, error } = useQuery({
    queryKey: ['customers', filters],
    queryFn: () => customerService.list(filters),
  })

  const handleSearch = () => {
    setFilters({ ...filters, search, page: 1 })
  }

  const getStatusBadge = (customer: Customer) => {
    if (customer.is_blacklisted) {
      return <span className="px-2 py-1 text-xs font-medium rounded-full bg-red-100 text-red-800">{t('customers.blacklisted')}</span>
    }
    if (!customer.is_active) {
      return <span className="px-2 py-1 text-xs font-medium rounded-full bg-gray-100 text-gray-800">{t('customers.inactive')}</span>
    }
    return <span className="px-2 py-1 text-xs font-medium rounded-full bg-green-100 text-green-800">{t('customers.active')}</span>
  }

  return (
    <div className="p-6">
      {/* Header */}
      <div className="flex justify-between items-center mb-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">{t('customers.title')}</h1>
          <p className="text-gray-600">{t('customers.subtitle')}</p>
        </div>
        <Button onClick={() => navigate('/customers/new')}>
          + {t('customers.addNew')}
        </Button>
      </div>

      {/* Filters */}
      <Card className="mb-6">
        <div className="p-4 flex flex-wrap gap-4">
          <div className="flex-1 min-w-[200px]">
            <Input
              placeholder={t('customers.searchPlaceholder')}
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && handleSearch()}
            />
          </div>
          <select
            className="px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
            value={filters.customer_type || ''}
            onChange={(e) => setFilters({ ...filters, customer_type: e.target.value as 'individual' | 'company' || undefined, page: 1 })}
          >
            <option value="">{t('customers.allTypes')}</option>
            <option value="individual">{t('customers.individual')}</option>
            <option value="company">{t('customers.company')}</option>
          </select>
          <select
            className="px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
            value={filters.is_active === undefined ? '' : String(filters.is_active)}
            onChange={(e) => setFilters({ ...filters, is_active: e.target.value === '' ? undefined : e.target.value === 'true', page: 1 })}
          >
            <option value="">{t('customers.allStatuses')}</option>
            <option value="true">{t('customers.active')}</option>
            <option value="false">{t('customers.inactive')}</option>
          </select>
          <Button variant="secondary" onClick={handleSearch}>
            {t('common.search')}
          </Button>
        </div>
      </Card>

      {/* Table */}
      <Card>
        {isLoading ? (
          <div className="p-8 text-center">
            <div className="animate-spin h-8 w-8 border-4 border-primary-500 border-t-transparent rounded-full mx-auto"></div>
          </div>
        ) : error ? (
          <div className="p-8 text-center text-red-600">
            {t('common.error')}: {(error as Error).message}
          </div>
        ) : (
          <>
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead className="bg-gray-50 border-b border-gray-200">
                  <tr>
                    <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600 uppercase tracking-wider">
                      {t('customers.customer')}
                    </th>
                    <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600 uppercase tracking-wider">
                      {t('customers.contact')}
                    </th>
                    <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600 uppercase tracking-wider">
                      {t('customers.type')}
                    </th>
                    <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600 uppercase tracking-wider">
                      {t('customers.vehicles')}
                    </th>
                    <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600 uppercase tracking-wider">
                      {t('customers.status')}
                    </th>
                    <th className="px-4 py-3 text-right text-xs font-semibold text-gray-600 uppercase tracking-wider">
                      {t('common.actions')}
                    </th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-200">
                  {data?.results.map((customer) => (
                    <tr key={customer.id} className="hover:bg-gray-50 transition-colors">
                      <td className="px-4 py-4">
                        <Link to={`/customers/${customer.id}`} className="hover:text-primary-600">
                          <div className="font-medium text-gray-900">{customer.display_name}</div>
                          <div className="text-sm text-gray-500">{customer.customer_number}</div>
                        </Link>
                      </td>
                      <td className="px-4 py-4">
                        <div className="text-sm text-gray-900">{customer.phone}</div>
                        {customer.email && (
                          <div className="text-sm text-gray-500">{customer.email}</div>
                        )}
                      </td>
                      <td className="px-4 py-4">
                        <span className={`px-2 py-1 text-xs font-medium rounded-full ${
                          customer.customer_type === 'company' 
                            ? 'bg-blue-100 text-blue-800' 
                            : 'bg-purple-100 text-purple-800'
                        }`}>
                          {customer.customer_type === 'company' ? t('customers.company') : t('customers.individual')}
                        </span>
                      </td>
                      <td className="px-4 py-4 text-sm text-gray-500">
                        {customer.total_jobs || 0} {t('customers.jobs')}
                      </td>
                      <td className="px-4 py-4">
                        {getStatusBadge(customer)}
                      </td>
                      <td className="px-4 py-4 text-right">
                        <Link
                          to={`/customers/${customer.id}`}
                          className="text-primary-600 hover:text-primary-800 font-medium text-sm"
                        >
                          {t('common.view')}
                        </Link>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            {/* Pagination */}
            {data && (
              <div className="px-4 py-3 border-t border-gray-200 flex items-center justify-between">
                <div className="text-sm text-gray-600">
                  {t('common.showing')} {((filters.page || 1) - 1) * (filters.page_size || 20) + 1} - {Math.min((filters.page || 1) * (filters.page_size || 20), data.count)} {t('common.of')} {data.count}
                </div>
                <div className="flex gap-2">
                  <Button
                    variant="secondary"
                    size="sm"
                    disabled={!data.previous}
                    onClick={() => setFilters({ ...filters, page: (filters.page || 1) - 1 })}
                  >
                    {t('common.previous')}
                  </Button>
                  <Button
                    variant="secondary"
                    size="sm"
                    disabled={!data.next}
                    onClick={() => setFilters({ ...filters, page: (filters.page || 1) + 1 })}
                  >
                    {t('common.next')}
                  </Button>
                </div>
              </div>
            )}
          </>
        )}
      </Card>
    </div>
  )
}

export default CustomerListPage
