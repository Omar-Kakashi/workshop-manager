import { ReactNode } from 'react'
import clsx from 'clsx'
import { 
  InboxIcon, 
  DocumentIcon, 
  UserGroupIcon,
  TruckIcon,
  WrenchScrewdriverIcon,
  MagnifyingGlassIcon,
  ChatBubbleLeftIcon,
  DocumentTextIcon,
} from '@heroicons/react/24/outline'

export type EmptyStateType = 
  | 'default' 
  | 'search' 
  | 'customers' 
  | 'vehicles' 
  | 'jobs' 
  | 'documents'
  | 'notes'
  | 'quotes'

interface EmptyStateProps {
  type?: EmptyStateType
  icon?: ReactNode
  title: string
  description?: string
  action?: ReactNode
  className?: string
  compact?: boolean
}

const defaultIcons: Record<EmptyStateType, typeof InboxIcon> = {
  default: InboxIcon,
  search: MagnifyingGlassIcon,
  customers: UserGroupIcon,
  vehicles: TruckIcon,
  jobs: WrenchScrewdriverIcon,
  documents: DocumentIcon,
  notes: ChatBubbleLeftIcon,
  quotes: DocumentTextIcon,
}

export default function EmptyState({
  type = 'default',
  icon,
  title,
  description,
  action,
  className,
  compact = false,
}: EmptyStateProps) {
  const Icon = defaultIcons[type]

  return (
    <div
      className={clsx(
        'flex flex-col items-center text-center',
        compact ? 'py-8 px-4' : 'py-16 px-6',
        className
      )}
    >
      {/* Icon */}
      <div
        className={clsx(
          'flex items-center justify-center rounded-full bg-gray-100 dark:bg-gray-800',
          compact ? 'h-12 w-12 mb-4' : 'h-16 w-16 mb-6'
        )}
      >
        {icon || (
          <Icon
            className={clsx(
              'text-gray-400 dark:text-gray-500',
              compact ? 'h-6 w-6' : 'h-8 w-8'
            )}
          />
        )}
      </div>

      {/* Title */}
      <h3
        className={clsx(
          'font-medium text-gray-900 dark:text-white',
          compact ? 'text-sm' : 'text-lg'
        )}
      >
        {title}
      </h3>

      {/* Description */}
      {description && (
        <p
          className={clsx(
            'text-gray-500 dark:text-gray-400 max-w-sm',
            compact ? 'mt-1 text-xs' : 'mt-2 text-sm'
          )}
        >
          {description}
        </p>
      )}

      {/* Action */}
      {action && (
        <div className={clsx(compact ? 'mt-4' : 'mt-6')}>
          {action}
        </div>
      )}
    </div>
  )
}

// Preset empty states for common scenarios
export function NoResultsState({ onReset }: { onReset?: () => void }) {
  return (
    <EmptyState
      type="search"
      title="No results found"
      description="Try adjusting your search or filters to find what you're looking for."
      action={
        onReset && (
          <button
            onClick={onReset}
            className="text-sm font-medium text-primary-600 hover:text-primary-500"
          >
            Clear filters
          </button>
        )
      }
    />
  )
}

export function NoDataState({ 
  entityName, 
  onCreate 
}: { 
  entityName: string
  onCreate?: () => void 
}) {
  return (
    <EmptyState
      title={`No ${entityName} yet`}
      description={`Get started by creating your first ${entityName.toLowerCase()}.`}
      action={
        onCreate && (
          <button
            onClick={onCreate}
            className="btn-primary"
          >
            Create {entityName}
          </button>
        )
      }
    />
  )
}
