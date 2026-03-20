import { useEffect, useState } from 'react'
import { useTranslation } from 'react-i18next'
import { 
  CpuChipIcon, 
  ChartBarIcon, 
  BellIcon,
  ArrowPathIcon 
} from '@heroicons/react/24/outline'
import { useAIStore } from '@/store/aiStore'
import { InsightCard } from '@/components/ai/InsightCard'
import { CapacityWidget } from '@/components/ai/CapacityWidget'
import { PromiseTimeCalculator } from '@/components/ai/PromiseTimeCalculator'
import websocketService from '@/services/websocketService'
import toast from 'react-hot-toast'

export const AIDashboard = () => {
  const { t } = useTranslation()
  const { insights, summary, refreshInsights, generateInsights, isLoading } = useAIStore()
  const [activeTab, setActiveTab] = useState<'all' | 'critical' | 'warning' | 'info'>('all')
  const [activeType, setActiveType] = useState<string>('all')

  useEffect(() => {
    refreshInsights()

    // Connect to WebSocket for real-time insight notifications
    const tenantId = localStorage.getItem('tenant_id')
    
    if (tenantId) {
      websocketService.connectAIInsights(tenantId, {
        onMessage: (event) => {
          if (event.type === 'new_insight') {
            toast.success(t('ai.newInsightReceived'), {
              icon: '🤖',
            })
            refreshInsights()
          }
        },
      })
    }

    return () => {
      websocketService.disconnectAI()
    }
  }, [refreshInsights, t])

  const handleGenerateInsights = async () => {
    await generateInsights()
    toast.success(t('ai.insightsGenerated'))
  }

  const filteredInsights = insights.filter(insight => {
    const severityMatch = activeTab === 'all' || insight.severity === activeTab
    const typeMatch = activeType === 'all' || insight.insight_type === activeType
    return severityMatch && typeMatch && !insight.is_dismissed
  })

  const insightTypes = Array.from(new Set(insights.map(i => i.insight_type)))

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900 flex items-center space-x-3 rtl:space-x-reverse">
            <CpuChipIcon className="h-8 w-8 text-blue-600" />
            <span>{t('ai.dashboard')}</span>
          </h1>
          <p className="mt-1 text-sm text-gray-600">
            {t('ai.dashboardDescription')}
          </p>
        </div>

        <button
          onClick={handleGenerateInsights}
          disabled={isLoading}
          className="inline-flex items-center space-x-2 rtl:space-x-reverse rounded-lg bg-blue-600 px-4 py-2 text-sm font-semibold text-white shadow-sm hover:bg-blue-700 disabled:bg-gray-300 disabled:cursor-not-allowed transition"
        >
          <ArrowPathIcon className={`h-5 w-5 ${isLoading ? 'animate-spin' : ''}`} />
          <span>{t('ai.generateInsights')}</span>
        </button>
      </div>

      {/* Summary Cards */}
      {summary && (
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div className="bg-gradient-to-br from-red-50 to-red-100 rounded-lg p-4 border border-red-200">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-red-600 font-medium">{t('ai.severity.critical')}</p>
                <p className="text-3xl font-bold text-red-700">{summary.by_severity?.critical || 0}</p>
              </div>
              <BellIcon className="h-8 w-8 text-red-600" />
            </div>
          </div>

          <div className="bg-gradient-to-br from-yellow-50 to-yellow-100 rounded-lg p-4 border border-yellow-200">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-yellow-600 font-medium">{t('ai.severity.warning')}</p>
                <p className="text-3xl font-bold text-yellow-700">{summary.by_severity?.warning || 0}</p>
              </div>
              <ChartBarIcon className="h-8 w-8 text-yellow-600" />
            </div>
          </div>

          <div className="bg-gradient-to-br from-blue-50 to-blue-100 rounded-lg p-4 border border-blue-200">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-blue-600 font-medium">{t('ai.severity.info')}</p>
                <p className="text-3xl font-bold text-blue-700">{summary.by_severity?.info || 0}</p>
              </div>
              <CpuChipIcon className="h-8 w-8 text-blue-600" />
            </div>
          </div>

          <div className="bg-gradient-to-br from-green-50 to-green-100 rounded-lg p-4 border border-green-200">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-green-600 font-medium">{t('ai.totalInsights')}</p>
                <p className="text-3xl font-bold text-green-700">{summary.total || 0}</p>
              </div>
              <ChartBarIcon className="h-8 w-8 text-green-600" />
            </div>
          </div>
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Main Content - Insights */}
        <div className="lg:col-span-2 space-y-4">
          {/* Filters */}
          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-4">
            <div className="flex flex-wrap items-center gap-4">
              <div className="flex items-center space-x-2 rtl:space-x-reverse">
                <span className="text-sm font-medium text-gray-700">{t('common.severity')}:</span>
                <div className="flex space-x-2 rtl:space-x-reverse">
                  {(['all', 'critical', 'warning', 'info'] as const).map((severity) => (
                    <button
                      key={severity}
                      onClick={() => setActiveTab(severity)}
                      className={`px-3 py-1 text-sm rounded-lg transition ${
                        activeTab === severity
                          ? 'bg-blue-600 text-white'
                          : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                      }`}
                    >
                      {severity === 'all' ? t('common.all') : t(`ai.severity.${severity}`)}
                    </button>
                  ))}
                </div>
              </div>

              <div className="flex items-center space-x-2 rtl:space-x-reverse">
                <span className="text-sm font-medium text-gray-700">{t('common.type')}:</span>
                <select
                  value={activeType}
                  onChange={(e) => setActiveType(e.target.value)}
                  className="rounded-lg border-gray-300 text-sm focus:border-blue-500 focus:ring-blue-500"
                >
                  <option value="all">{t('common.all')}</option>
                  {insightTypes.map((type) => (
                    <option key={type} value={type}>
                      {t(`ai.insightType.${type}`)}
                    </option>
                  ))}
                </select>
              </div>
            </div>
          </div>

          {/* Insights List */}
          <div className="space-y-3">
            {filteredInsights.length === 0 ? (
              <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-12 text-center">
                <CpuChipIcon className="h-16 w-16 text-gray-300 mx-auto mb-4" />
                <h3 className="text-lg font-medium text-gray-900 mb-2">
                  {t('ai.noInsights')}
                </h3>
                <p className="text-sm text-gray-600">
                  {t('ai.noInsightsDescription')}
                </p>
              </div>
            ) : (
              filteredInsights.map((insight) => (
                <InsightCard key={insight.id} insight={insight} />
              ))
            )}
          </div>
        </div>

        {/* Sidebar - Widgets */}
        <div className="space-y-6">
          <CapacityWidget />
          <PromiseTimeCalculator />
        </div>
      </div>
    </div>
  )
}

export default AIDashboard
