import { ReactNode } from 'react'
import clsx from 'clsx'

export type BadgeVariant = 
  | 'gray' 
  | 'primary' 
  | 'success' 
  | 'warning' 
  | 'danger' 
  | 'info' 
  | 'purple'
  | 'emerald'
  | 'amber'
  | 'cyan'
  | 'indigo'
  | 'pink'
  | 'teal'

interface BadgeProps {
  children: ReactNode
  variant?: BadgeVariant
  size?: 'sm' | 'md' | 'lg'
  dot?: boolean
  icon?: ReactNode
  className?: string
}

const variantClasses: Record<BadgeVariant, string> = {
  gray: 'bg-gray-100 text-gray-700 dark:bg-gray-700 dark:text-gray-300',
  primary: 'bg-primary-100 text-primary-700 dark:bg-primary-900/30 dark:text-primary-400',
  success: 'bg-emerald-100 text-emerald-700 dark:bg-emerald-900/30 dark:text-emerald-400',
  warning: 'bg-amber-100 text-amber-700 dark:bg-amber-900/30 dark:text-amber-400',
  danger: 'bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-400',
  info: 'bg-blue-100 text-blue-700 dark:bg-blue-900/30 dark:text-blue-400',
  purple: 'bg-purple-100 text-purple-700 dark:bg-purple-900/30 dark:text-purple-400',
  emerald: 'bg-emerald-100 text-emerald-700 dark:bg-emerald-900/30 dark:text-emerald-400',
  amber: 'bg-amber-100 text-amber-700 dark:bg-amber-900/30 dark:text-amber-400',
  cyan: 'bg-cyan-100 text-cyan-700 dark:bg-cyan-900/30 dark:text-cyan-400',
  indigo: 'bg-indigo-100 text-indigo-700 dark:bg-indigo-900/30 dark:text-indigo-400',
  pink: 'bg-pink-100 text-pink-700 dark:bg-pink-900/30 dark:text-pink-400',
  teal: 'bg-teal-100 text-teal-700 dark:bg-teal-900/30 dark:text-teal-400',
}

const dotColors: Record<BadgeVariant, string> = {
  gray: 'bg-gray-500',
  primary: 'bg-primary-500',
  success: 'bg-emerald-500',
  warning: 'bg-amber-500',
  danger: 'bg-red-500',
  info: 'bg-blue-500',
  purple: 'bg-purple-500',
  emerald: 'bg-emerald-500',
  amber: 'bg-amber-500',
  cyan: 'bg-cyan-500',
  indigo: 'bg-indigo-500',
  pink: 'bg-pink-500',
  teal: 'bg-teal-500',
}

const sizeClasses = {
  sm: 'px-2 py-0.5 text-xs',
  md: 'px-2.5 py-0.5 text-xs',
  lg: 'px-3 py-1 text-sm',
}

export default function Badge({ 
  children, 
  variant = 'gray', 
  size = 'md',
  dot = false,
  icon,
  className 
}: BadgeProps) {
  return (
    <span
      className={clsx(
        'inline-flex items-center gap-1.5 rounded-full font-medium',
        variantClasses[variant],
        sizeClasses[size],
        className
      )}
    >
      {dot && (
        <span 
          className={clsx(
            'h-1.5 w-1.5 rounded-full',
            dotColors[variant]
          )} 
        />
      )}
      {icon && (
        <span className="flex-shrink-0">{icon}</span>
      )}
      {children}
    </span>
  )
}

// Status badge helper for common job/quote statuses
export function StatusBadge({ status, size = 'md' }: { status: string; size?: 'sm' | 'md' | 'lg' }) {
  const statusConfig: Record<string, { variant: BadgeVariant; label: string }> = {
    // Job statuses
    pending: { variant: 'gray', label: 'Pending' },
    checked_in: { variant: 'info', label: 'Checked In' },
    pre_inspection: { variant: 'purple', label: 'Pre-Inspection' },
    quote_sent: { variant: 'warning', label: 'Quote Sent' },
    waiting_approval: { variant: 'amber', label: 'Waiting Approval' },
    approved: { variant: 'success', label: 'Approved' },
    parts_ordering: { variant: 'indigo', label: 'Parts Ordering' },
    waiting_parts: { variant: 'amber', label: 'Waiting Parts' },
    in_progress: { variant: 'info', label: 'In Progress' },
    work_completed: { variant: 'teal', label: 'Work Completed' },
    quality_check: { variant: 'cyan', label: 'Quality Check' },
    ready: { variant: 'emerald', label: 'Ready' },
    delivered: { variant: 'success', label: 'Delivered' },
    on_hold: { variant: 'danger', label: 'On Hold' },
    cancelled: { variant: 'gray', label: 'Cancelled' },
    // Quote statuses
    draft: { variant: 'gray', label: 'Draft' },
    sent: { variant: 'info', label: 'Sent' },
    partially_approved: { variant: 'warning', label: 'Partial' },
    rejected: { variant: 'danger', label: 'Rejected' },
    expired: { variant: 'amber', label: 'Expired' },
    revised: { variant: 'purple', label: 'Revised' },
    // Customer statuses
    active: { variant: 'success', label: 'Active' },
    inactive: { variant: 'gray', label: 'Inactive' },
    blacklisted: { variant: 'danger', label: 'Blacklisted' },
  }

  const config = statusConfig[status] || { variant: 'gray' as BadgeVariant, label: status }
  
  return (
    <Badge variant={config.variant} size={size} dot>
      {config.label}
    </Badge>
  )
}
