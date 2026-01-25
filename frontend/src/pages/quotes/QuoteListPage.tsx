import { useState, useEffect } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { 
  PlusIcon, 
  EyeIcon, 
  PencilIcon,
  DocumentArrowDownIcon,
  CheckCircleIcon,
  XCircleIcon,
  ClockIcon,
  PaperAirplaneIcon
} from '@heroicons/react/24/outline'
import { Button, Card, Input } from '../../components/ui'
import { operationsApi } from '../../services/api'
import type { Quote } from '../../types'

const statusColors: Record<string, string> = {
  draft: 'bg-gray-100 text-gray-800',
  sent: 'bg-blue-100 text-blue-800',
  approved: 'bg-green-100 text-green-800',
  partially_approved: 'bg-yellow-100 text-yellow-800',
  rejected: 'bg-red-100 text-red-800',
  expired: 'bg-orange-100 text-orange-800',
  revised: 'bg-purple-100 text-purple-800'
}

const statusIcons: Record<string, React.ElementType> = {
  draft: PencilIcon,
  sent: PaperAirplaneIcon,
  approved: CheckCircleIcon,
  partially_approved: CheckCircleIcon,
  rejected: XCircleIcon,
  expired: ClockIcon,
  revised: DocumentArrowDownIcon
}

export default function QuoteListPage() {
  const { t } = useTranslation()
  const navigate = useNavigate()
  const [quotes, setQuotes] = useState<Quote[]>([])
  const [loading, setLoading] = useState(true)
  const [search, setSearch] = useState('')
  const [statusFilter, setStatusFilter] = useState('')

  useEffect(() => {
    loadQuotes()
  }, [statusFilter])

  async function loadQuotes() {
    setLoading(true)
    try {
      const params: any = {}
      if (statusFilter) params.status = statusFilter
      const res = await operationsApi.getQuotes(params)
      setQuotes(res.data.results || res.data)
    } catch (error) {
      console.error('Failed to load quotes:', error)
    } finally {
      setLoading(false)
    }
  }

  const filteredQuotes = quotes.filter(quote => {
    if (!search) return true
    const searchLower = search.toLowerCase()
    return (
      quote.quote_number?.toLowerCase().includes(searchLower) ||
      quote.customer?.first_name?.toLowerCase().includes(searchLower) ||
      quote.customer?.last_name?.toLowerCase().includes(searchLower) ||
      quote.vehicle?.license_plate?.toLowerCase().includes(searchLower)
    )
  })

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900 dark:text-white">
          {t('quotes.title')}
        </h1>
        <Button onClick={() => navigate('/quotes/new')}>
          <PlusIcon className="h-5 w-5 mr-2" />
          {t('quotes.createQuote')}
        </Button>
      </div>

      {/* Filters */}
      <Card>
        <div className="p-4 flex flex-wrap gap-4">
          <div className="flex-1 min-w-64">
            <Input
              placeholder={t('common.search')}
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </div>
          <select
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            className="rounded-lg border-gray-300 dark:border-gray-600 dark:bg-gray-700"
          >
            <option value="">{t('quotes.allStatuses')}</option>
            <option value="draft">{t('quotes.status.draft')}</option>
            <option value="sent">{t('quotes.status.sent')}</option>
            <option value="approved">{t('quotes.status.approved')}</option>
            <option value="partially_approved">{t('quotes.status.partiallyApproved')}</option>
            <option value="rejected">{t('quotes.status.rejected')}</option>
            <option value="expired">{t('quotes.status.expired')}</option>
          </select>
        </div>
      </Card>

      {/* Quote List */}
      <Card>
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="border-b border-gray-200 dark:border-gray-700 bg-gray-50 dark:bg-gray-800">
                <th className="py-3 px-4 text-left text-sm font-medium text-gray-500">{t('quotes.quoteNumber')}</th>
                <th className="py-3 px-4 text-left text-sm font-medium text-gray-500">{t('jobs.customer')}</th>
                <th className="py-3 px-4 text-left text-sm font-medium text-gray-500">{t('jobs.vehicle')}</th>
                <th className="py-3 px-4 text-left text-sm font-medium text-gray-500">{t('jobs.linkedJob')}</th>
                <th className="py-3 px-4 text-right text-sm font-medium text-gray-500">{t('quotes.total')}</th>
                <th className="py-3 px-4 text-center text-sm font-medium text-gray-500">{t('common.status')}</th>
                <th className="py-3 px-4 text-left text-sm font-medium text-gray-500">{t('quotes.validUntil')}</th>
                <th className="py-3 px-4 text-center text-sm font-medium text-gray-500">{t('common.actions')}</th>
              </tr>
            </thead>
            <tbody>
              {loading ? (
                <tr>
                  <td colSpan={8} className="py-8 text-center">
                    <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600 mx-auto"></div>
                  </td>
                </tr>
              ) : filteredQuotes.length === 0 ? (
                <tr>
                  <td colSpan={8} className="py-8 text-center text-gray-500">
                    {t('quotes.noQuotes')}
                  </td>
                </tr>
              ) : (
                filteredQuotes.map(quote => {
                  const StatusIcon = statusIcons[quote.status] || ClockIcon
                  return (
                    <tr 
                      key={quote.id} 
                      className="border-b border-gray-100 dark:border-gray-800 hover:bg-gray-50 dark:hover:bg-gray-800/50"
                    >
                      <td className="py-3 px-4">
                        <Link 
                          to={`/quotes/${quote.id}`}
                          className="font-medium text-primary-600 hover:text-primary-700"
                        >
                          {quote.quote_number}
                        </Link>
                      </td>
                      <td className="py-3 px-4">
                        {quote.customer ? (
                          <Link 
                            to={`/customers/${quote.customer.id}`}
                            className="hover:text-primary-600"
                          >
                            {quote.customer.first_name} {quote.customer.last_name}
                          </Link>
                        ) : '-'}
                      </td>
                      <td className="py-3 px-4">
                        {quote.vehicle ? (
                          <span className="text-sm">
                            {quote.vehicle.make} {quote.vehicle.model}
                            <br />
                            <span className="text-gray-500">{quote.vehicle.license_plate}</span>
                          </span>
                        ) : '-'}
                      </td>
                      <td className="py-3 px-4">
                        {quote.job_card ? (
                          <Link 
                            to={`/jobs/${quote.job_card.id}`}
                            className="text-sm text-primary-600 hover:text-primary-700"
                          >
                            {quote.job_card.job_number}
                          </Link>
                        ) : '-'}
                      </td>
                      <td className="py-3 px-4 text-right font-medium">
                        {Number(quote.total).toFixed(2)}
                      </td>
                      <td className="py-3 px-4">
                        <div className="flex justify-center">
                          <span className={`inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-medium ${statusColors[quote.status]}`}>
                            <StatusIcon className="h-3.5 w-3.5" />
                            {t(`quotes.status.${quote.status}`)}
                          </span>
                        </div>
                      </td>
                      <td className="py-3 px-4 text-sm">
                        {quote.valid_until ? new Date(quote.valid_until).toLocaleDateString() : '-'}
                      </td>
                      <td className="py-3 px-4">
                        <div className="flex items-center justify-center gap-2">
                          <button
                            onClick={() => navigate(`/quotes/${quote.id}`)}
                            className="p-1 text-gray-400 hover:text-primary-600"
                            title={t('common.view')}
                          >
                            <EyeIcon className="h-5 w-5" />
                          </button>
                          {quote.status === 'draft' && (
                            <button
                              onClick={() => navigate(`/quotes/${quote.id}/edit`)}
                              className="p-1 text-gray-400 hover:text-primary-600"
                              title={t('common.edit')}
                            >
                              <PencilIcon className="h-5 w-5" />
                            </button>
                          )}
                        </div>
                      </td>
                    </tr>
                  )
                })
              )}
            </tbody>
          </table>
        </div>
      </Card>
    </div>
  )
}
