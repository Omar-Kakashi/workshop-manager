import clsx from 'clsx'

interface LoadingSpinnerProps {
  size?: 'sm' | 'md' | 'lg' | 'xl'
  className?: string
  color?: 'primary' | 'white' | 'current'
  fullScreen?: boolean
  text?: string
}

const sizeClasses = {
  sm: 'h-4 w-4 border-2',
  md: 'h-8 w-8 border-2',
  lg: 'h-12 w-12 border-3',
  xl: 'h-16 w-16 border-4',
}

const colorClasses = {
  primary: 'border-primary-600 border-t-transparent',
  white: 'border-white border-t-transparent',
  current: 'border-current border-t-transparent',
}

export default function LoadingSpinner({
  size = 'md',
  className,
  color = 'primary',
  fullScreen = false,
  text,
}: LoadingSpinnerProps) {
  const spinner = (
    <div className={clsx('flex flex-col items-center gap-3', className)}>
      <div
        className={clsx(
          'animate-spin rounded-full',
          sizeClasses[size],
          colorClasses[color]
        )}
      />
      {text && (
        <p className="text-sm text-gray-500 dark:text-gray-400 animate-pulse">
          {text}
        </p>
      )}
    </div>
  )

  if (fullScreen) {
    return (
      <div className="fixed inset-0 bg-white/80 dark:bg-gray-900/80 backdrop-blur-sm flex items-center justify-center z-50">
        {spinner}
      </div>
    )
  }

  return spinner
}

// Page loading component
export function PageLoading({ text }: { text?: string }) {
  return (
    <div className="flex items-center justify-center py-16">
      <LoadingSpinner size="lg" text={text} />
    </div>
  )
}

// Inline loading for buttons or small areas
export function InlineLoading({ size = 'sm' }: { size?: 'sm' | 'md' }) {
  return (
    <span className="inline-flex items-center gap-2">
      <LoadingSpinner size={size} color="current" />
    </span>
  )
}

// Card skeleton for loading states
export function CardSkeleton({ lines = 3 }: { lines?: number }) {
  return (
    <div className="card p-6 animate-pulse">
      <div className="skeleton h-4 w-32 mb-4" />
      <div className="space-y-3">
        {Array.from({ length: lines }).map((_, i) => (
          <div 
            key={i} 
            className="skeleton h-3"
            style={{ width: `${Math.random() * 40 + 60}%` }}
          />
        ))}
      </div>
    </div>
  )
}
