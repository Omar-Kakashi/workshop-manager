import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import { 
  ExclamationTriangleIcon, 
  InformationCircleIcon, 
  CheckCircleIcon,
  XMarkIcon 
} from '@heroicons/react/24/outline'
import classNames from 'classnames'
import  type { AIInsight } from '@/types/ai'
import { useAIStore } from '@/store/aiStore'

interface InsightCardProps {
  insight: AIInsight
}

export const InsightCard = ({ insight }: InsightCardProps) => {
  const { t } = useTranslation()
  const { markRead, dismiss } = useAIStore()
  const [isExpanded, setIsExpanded] = useState(false)

  const severityConfig = {
    critical: {
      icon: ExclamationTriangleIcon,
      bgColor: 'bg-red-50',
      borderColor: 'border-red-500',
      iconColor: 'text-red-600',
      badgeColor: 'bg-red-100 text-red-800',
    },
    warning: {
      icon: InformationCircleIcon,
      bgColor: 'bg-yellow-50',
      borderColor: 'border-yellow-500',
      iconColor: 'text-yellow-600',
      badgeColor: 'bg-yellow-100 text-yellow-800',
    },
    info: {
      icon: CheckCircleIcon,
      bgColor: 'bg-blue-50',
      borderColor: 'border-blue-500',
      iconColor: 'text-blue-600',
      badgeColor: 'bg-blue-100 text-blue-800',
    },
  }

  const config = severityConfig[insight.severity]
  const Icon = config.icon

  const handleMarkRead = async () => {
    if (!insight.is_read) {
      await markRead(insight.id)
    }
  }

  const handleDismiss = async () => {
    await dismiss(insight.id)
  }

  const handleToggleExpand = () => {
    setIsExpanded(!isExpanded)
    if (!isExpanded && !insight.is_read) {
      handleMarkRead()
    }
  }

  return (
    <div
      className={classNames(
        'rounded-lg border-l-4 p-4 shadow-sm transition-all hover:shadow-md',
        config.bgColor,
        config.borderColor,
        { 'opacity-60': insight.is_dismissed }
      )}
    >
      <div className="flex items-start justify-between">
        <div className="flex items-start space-x-3 rtl:space-x-reverse flex-1">
          <Icon className={classNames('h-6 w-6 mt-0.5', config.iconColor)} />
          
          <div className="flex-1 min-w-0">
            <div className="flex items-center space-x-2 rtl:space-x-reverse mb-2">
              <span
                className={classNames(
                  'inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium',
                  config.badgeColor
                )}
              >
                {t(`ai.severity.${insight.severity}`)}
              </span>
              
              <span className="text-xs text-gray-500">
                {t(`ai.insightType.${insight.insight_type}`)}
              </span>
              
              {!insight.is_read && (
                <span className="inline-flex h-2 w-2 rounded-full bg-blue-600" />
              )}
            </div>

            <h3 className="text-sm font-semibold text-gray-900 mb-1">
              {insight.title}
            </h3>

            <p className={classNames(
              'text-sm text-gray-700',
              { 'line-clamp-2': !isExpanded }
            )}>
              {insight.description}
            </p>

            {isExpanded && insight.recommendations.length > 0 && (
              <div className="mt-3">
                <h4 className="text-xs font-semibold text-gray-700 mb-2">
                  {t('ai.recommendations')}:
                </h4>
                <ul className="list-disc list-inside space-y-1">
                  {insight.recommendations.map((rec, idx) => (
                    <li key={idx} className="text-sm text-gray-700">
                      {rec}
                    </li>
                  ))}
                </ul>
              </div>
            )}

            {isExpanded && insight.actions.length > 0 && (
              <div className="mt-3">
                <h4 className="text-xs font-semibold text-gray-700 mb-2">
                  {t('ai.actions')}:
                </h4>
                <div className="space-y-2">
                  {insight.actions.map((action) => (
                    <div
                      key={action.id}
                      className="flex items-center justify-between text-sm"
                    >
                      <span className={classNames(
                        action.action_status === 'completed' ? 'text-gray-500 line-through' : 'text-gray-700'
                      )}>
                        {action.action_type_display}
                      </span>
                      {action.action_status === 'completed' && (
                        <CheckCircleIcon className="h-4 w-4 text-green-600" />
                      )}
                    </div>
                  ))}
                </div>
              </div>
            )}

            <div className="mt-2 flex items-center space-x-4 rtl:space-x-reverse text-xs text-gray-500">
              <span>{new Date(insight.created_at).toLocaleString()}</span>
              
              <button
                onClick={handleToggleExpand}
                className="text-blue-600 hover:text-blue-800 font-medium"
              >
                {isExpanded ? t('common.showLess') : t('common.showMore')}
              </button>
            </div>
          </div>
        </div>

        {!insight.is_dismissed && (
          <button
            onClick={handleDismiss}
            className="ml-3 rtl:ml-0 rtl:mr-3 text-gray-400 hover:text-gray-600"
          >
            <XMarkIcon className="h-5 w-5" />
          </button>
        )}
      </div>
    </div>
  )
}

export default InsightCard
