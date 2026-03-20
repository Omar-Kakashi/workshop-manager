import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { useNavigate } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { customerService, CustomerFilters } from '@/services/api/customers'
import { 
  Button, 
  Input, 
  Card, 
  PageHeader,
  Badge,
  Select,
  Table,
  TableHead,
  TableBody,
  TableRow,
  TableHeaderCell,
  TableCell,
  TableEmptyState,
  TableLoadingState,
} from '@/components/ui'
import { PlusIcon, MagnifyingGlassIcon, EyeIcon } from '@heroicons/react/24/outline'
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
      return <Badge variant="danger" size="sm" dot>{t('customers.blacklisted')}</Badge>
    }
    if (!customer.is_active) {
      return <Badge variant="gray" size="sm" dot>{t('customers.inactive')}</Badge>
    }
    return <Badge variant="success" size="sm" dot>{t('customers.active')}</Badge>
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <PageHeader
        title={t('customers.title')}
        subtitle={t('customers.subtitle')}
        actions={
          <Button onClick={() => navigate('/customers/new')}>
            <PlusIcon className="h-5 w-5 mr-1.5 rtl:ml-1.5 rtl:mr-0" />
            {t('customers.addNew')}
          </Button>
        }
      />

      {/* Filters */}
      <Card padding="sm">
        <div className="flex flex-col sm:flex-row gap-4">
          <div className="flex-1 relative">
            <MagnifyingGlassIcon className="absolute left-3 rtl:left-auto rtl:right-3 top-1/2 -translate-y-1/2 h-5 w-5 text-gray-400" />
            <Input
              placeholder={t('customers.searchPlaceholder')}
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && handleSearch()}
              className="pl-10 rtl:pl-3 rtl:pr-10"
            />
          </div>
          <Select
            options={[
              { value: '', label: t('customers.allTypes') },
              { value: 'individual', label: t('customers.individual') },
              { value: 'company', label: t('customers.company') },
            ]}
            value={filters.customer_type || ''}
            onChange={(e) => setFilters({ ...filters, customer_type: e.target.value as 'individual' | 'company' || undefined, page: 1 })}
            className="w-full sm:w-40"
          />
          <Select
            options={[
              { value: '', label: t('customers.allStatuses') },
              { value: 'true', label: t('customers.active') },
              { value: 'false', label: t('customers.inactive') },
            ]}
            value={filters.is_active === undefined ? '' : String(filters.is_active)}
            onChange={(e) => setFilters({ ...filters, is_active: e.target.value === '' ? undefined : e.target.value === 'true', page: 1 })}
            className="w-full sm:w-40"
          />
          <Button variant="secondary" onClick={handleSearch}>
            <MagnifyingGlassIcon className="h-5 w-5 sm:mr-1.5 rtl:sm:ml-1.5 rtl:sm:mr-0" />
            <span className="hidden sm:inline">{t('common.search')}</span>
          </Button>
        </div>
      </Card>

      {/* Table */}
      <Card padding="none">
        {error ? (
          <div className="p-8 text-center">
            <p className="text-red-600 dark:text-red-400">
              {t('common.error')}: {(error as Error).message}
            </p>
          </div>
        ) : (
          <>
            <Table>
              <TableHead>
                <TableRow>
                  <TableHeaderCell>{t('customers.customer')}</TableHeaderCell>
                  <TableHeaderCell>{t('customers.contact')}</TableHeaderCell>
                  <TableHeaderCell>{t('customers.type')}</TableHeaderCell>
                  <TableHeaderCell align="center">{t('customers.vehicles')}</TableHeaderCell>
                  <TableHeaderCell align="center">{t('customers.status')}</TableHeaderCell>
                  <TableHeaderCell align="right">{t('common.actions')}</TableHeaderCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {isLoading ? (
                  <TableLoadingState colSpan={6} rows={5} />
                ) : !data?.results?.length ? (
                  <TableEmptyState 
                    colSpan={6}
                    title={t('customers.noCustomers')}
                    description={t('customers.noCustomersDesc')}
                    action={
                      <Button onClick={() => navigate('/customers/new')}>
                        <PlusIcon className="h-5 w-5 mr-1.5" />
                        {t('customers.addFirst')}
                      </Button>
                    }
                  />
                ) : (
                  data.results.map((customer: Customer) => (
                    <TableRow key={customer.id} clickable onClick={() => navigate(`/customers/${customer.id}`)}>
                      <TableCell>
                        <div className="font-medium text-gray-900 dark:text-white">
                          {customer.display_name}
                        </div>
                        <div className="text-xs text-gray-500">{customer.customer_number}</div>
                      </TableCell>
                      <TableCell>
                        <div className="text-gray-900 dark:text-white">{customer.phone}</div>
                        {customer.email && (
                          <div className="text-xs text-gray-500 truncate max-w-[200px]">{customer.email}</div>
                        )}
                      </TableCell>
                      <TableCell>
                        <Badge variant={customer.customer_type === 'company' ? 'info' : 'purple'} size="sm">
                          {customer.customer_type === 'company' ? t('customers.company') : t('customers.individual')}
                        </Badge>
                      </TableCell>
                      <TableCell align="center">
                        <span className="text-gray-600 dark:text-gray-400">
                          {customer.total_jobs || 0}
                        </span>
                      </TableCell>
                      <TableCell align="center">
                        {getStatusBadge(customer)}
                      </TableCell>
                      <TableCell align="right">
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={(e) => {
                            e.stopPropagation()
                            navigate(`/customers/${customer.id}`)
                          }}
                        >
                          <EyeIcon className="h-4 w-4 mr-1" />
                          {t('common.view')}
                        </Button>
                      </TableCell>
                    </TableRow>
                  ))
                )}
              </TableBody>
            </Table>

            {/* Pagination */}
            {data && data.count > 0 && (
              <div className="px-4 py-4 border-t border-gray-200 dark:border-gray-700 flex flex-col sm:flex-row items-center justify-between gap-4">
                <div className="text-sm text-gray-600 dark:text-gray-400">
                  {t('common.showing')} <span className="font-medium">{((filters.page || 1) - 1) * (filters.page_size || 20) + 1}</span> - <span className="font-medium">{Math.min((filters.page || 1) * (filters.page_size || 20), data.count)}</span> {t('common.of')} <span className="font-medium">{data.count}</span>
                </div>
                <div className="flex gap-2">
                  <Button
                    variant="outline"
                    size="sm"
                    disabled={!data.previous}
                    onClick={() => setFilters({ ...filters, page: (filters.page || 1) - 1 })}
                  >
                    {t('common.previous')}
                  </Button>
                  <Button
                    variant="outline"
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
