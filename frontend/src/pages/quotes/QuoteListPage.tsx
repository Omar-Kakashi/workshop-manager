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
  PaperAirplaneIcon,
  MagnifyingGlassIcon,
} from '@heroicons/react/24/outline'
import { 
  Button, 
  Card, 
  Input, 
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
} from '../../components/ui'
import { quoteService } from '../../services/api'
import type { Quote } from '../../types'

type StatusVariant = 'gray' | 'info' | 'success' | 'warning' | 'danger' | 'purple'

const statusConfig: Record<string, { variant: StatusVariant; icon: React.ElementType }> = {
  draft: { variant: 'gray', icon: PencilIcon },
  sent: { variant: 'info', icon: PaperAirplaneIcon },
  approved: { variant: 'success', icon: CheckCircleIcon },
  partially_approved: { variant: 'warning', icon: CheckCircleIcon },
  rejected: { variant: 'danger', icon: XCircleIcon },
  expired: { variant: 'warning', icon: ClockIcon },
  revised: { variant: 'purple', icon: DocumentArrowDownIcon },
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
      const res = await quoteService.list(params)
      setQuotes(res.results || [])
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
      quote.customer?.toLowerCase().includes(searchLower) ||
      quote.vehicle?.toLowerCase().includes(searchLower) ||
      quote.job_number?.toLowerCase().includes(searchLower)
    )
  })

  return (
    <div className="space-y-6">
      {/* Header */}
      <PageHeader
        title={t('quotes.title')}
        subtitle={t('quotes.subtitle')}
        actions={
          <Button onClick={() => navigate('/quotes/new')}>
            <PlusIcon className="h-5 w-5 mr-1.5 rtl:ml-1.5 rtl:mr-0" />
            {t('quotes.createQuote')}
          </Button>
        }
      />

      {/* Filters */}
      <Card padding="sm">
        <div className="flex flex-col sm:flex-row gap-4">
          <div className="flex-1 relative">
            <MagnifyingGlassIcon className="absolute left-3 rtl:left-auto rtl:right-3 top-1/2 -translate-y-1/2 h-5 w-5 text-gray-400" />
            <Input
              placeholder={t('common.search')}
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="pl-10 rtl:pl-3 rtl:pr-10"
            />
          </div>
          <Select
            options={[
              { value: '', label: t('quotes.allStatuses') },
              { value: 'draft', label: t('quotes.status.draft') },
              { value: 'sent', label: t('quotes.status.sent') },
              { value: 'approved', label: t('quotes.status.approved') },
              { value: 'partially_approved', label: t('quotes.status.partiallyApproved') },
              { value: 'rejected', label: t('quotes.status.rejected') },
              { value: 'expired', label: t('quotes.status.expired') },
            ]}
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            className="w-full sm:w-48"
          />
          <Button variant="secondary" onClick={() => loadQuotes()}>
            <MagnifyingGlassIcon className="h-5 w-5 sm:mr-1.5 rtl:sm:ml-1.5 rtl:sm:mr-0" />
            <span className="hidden sm:inline">{t('common.refresh')}</span>
          </Button>
        </div>
      </Card>

      {/* Quote List */}
      <Card padding="none">
        <Table>
          <TableHead>
            <TableRow>
              <TableHeaderCell>{t('quotes.quoteNumber')}</TableHeaderCell>
              <TableHeaderCell>{t('jobs.customer')}</TableHeaderCell>
              <TableHeaderCell>{t('jobs.vehicle')}</TableHeaderCell>
              <TableHeaderCell>{t('jobs.linkedJob')}</TableHeaderCell>
              <TableHeaderCell align="right">{t('quotes.total')}</TableHeaderCell>
              <TableHeaderCell align="center">{t('common.status')}</TableHeaderCell>
              <TableHeaderCell>{t('quotes.validUntil')}</TableHeaderCell>
              <TableHeaderCell align="center">{t('common.actions')}</TableHeaderCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {loading ? (
              <TableLoadingState colSpan={8} rows={5} />
            ) : filteredQuotes.length === 0 ? (
              <TableEmptyState 
                colSpan={8}
                title={t('quotes.noQuotes')}
                description={t('quotes.noQuotesDesc')}
                action={
                  <Button onClick={() => navigate('/quotes/new')}>
                    <PlusIcon className="h-5 w-5 mr-1.5" />
                    {t('quotes.createFirst')}
                  </Button>
                }
              />
            ) : (
              filteredQuotes.map(quote => {
                const config = statusConfig[quote.status] || statusConfig.draft
                const StatusIcon = config.icon
                return (
                  <TableRow 
                    key={quote.id}
                    clickable
                    onClick={() => navigate(`/quotes/${quote.id}`)}
                  >
                    <TableCell>
                      <span className="font-mono font-medium text-primary-600 dark:text-primary-400">
                        {quote.quote_number}
                      </span>
                    </TableCell>
                    <TableCell>
                      {quote.customer ? (
                        <span className="text-gray-900 dark:text-white">
                          {quote.customer}
                        </span>
                      ) : (
                        <span className="text-gray-400">-</span>
                      )}
                    </TableCell>
                    <TableCell>
                      {quote.vehicle ? (
                        <div>
                          <div className="text-gray-900 dark:text-white">
                            {quote.vehicle}
                          </div>
                        </div>
                      ) : (
                        <span className="text-gray-400">-</span>
                      )}
                    </TableCell>
                    <TableCell>
                      {quote.job_card || quote.job ? (
                        <Link 
                          to={`/jobs/${quote.job_card || quote.job}`}
                          onClick={(e) => e.stopPropagation()}
                          className="font-mono text-sm text-primary-600 hover:text-primary-700 dark:text-primary-400"
                        >
                          {quote.job_number || quote.job_card || quote.job}
                        </Link>
                      ) : (
                        <span className="text-gray-400">-</span>
                      )}
                    </TableCell>
                    <TableCell align="right">
                      <span className="font-semibold text-gray-900 dark:text-white">
                        {Number(quote.total).toFixed(2)}
                      </span>
                    </TableCell>
                    <TableCell align="center">
                      <Badge variant={config.variant} size="sm">
                        <StatusIcon className="h-3.5 w-3.5 mr-1" />
                        {t(`quotes.status.${quote.status}`)}
                      </Badge>
                    </TableCell>
                    <TableCell>
                      <span className="text-sm text-gray-600 dark:text-gray-400">
                        {quote.valid_until ? new Date(quote.valid_until).toLocaleDateString() : '-'}
                      </span>
                    </TableCell>
                    <TableCell align="center">
                      <div className="flex items-center justify-center gap-1">
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={(e) => {
                            e.stopPropagation()
                            navigate(`/quotes/${quote.id}`)
                          }}
                          title={t('common.view')}
                        >
                          <EyeIcon className="h-4 w-4" />
                        </Button>
                        {quote.status === 'draft' && (
                          <Button
                            variant="ghost"
                            size="sm"
                            onClick={(e) => {
                              e.stopPropagation()
                              navigate(`/quotes/${quote.id}/edit`)
                            }}
                            title={t('common.edit')}
                          >
                            <PencilIcon className="h-4 w-4" />
                          </Button>
                        )}
                      </div>
                    </TableCell>
                  </TableRow>
                )
              })
            )}
          </TableBody>
        </Table>
      </Card>
    </div>
  )
}
