import { ReactNode } from 'react'
import clsx from 'clsx'

interface TableProps {
  children: ReactNode
  className?: string
}

export function Table({ children, className }: TableProps) {
  return (
    <div className="table-container">
      <table className={clsx('table', className)}>
        {children}
      </table>
    </div>
  )
}

interface TableHeadProps {
  children: ReactNode
  className?: string
}

export function TableHead({ children, className }: TableHeadProps) {
  return <thead className={className}>{children}</thead>
}

interface TableBodyProps {
  children: ReactNode
  className?: string
}

export function TableBody({ children, className }: TableBodyProps) {
  return <tbody className={className}>{children}</tbody>
}

interface TableRowProps {
  children: ReactNode
  className?: string
  onClick?: () => void
  clickable?: boolean
}

export function TableRow({ children, className, onClick, clickable }: TableRowProps) {
  return (
    <tr 
      className={clsx(
        clickable && 'cursor-pointer',
        className
      )}
      onClick={onClick}
    >
      {children}
    </tr>
  )
}

interface TableHeaderCellProps {
  children?: ReactNode
  className?: string
  align?: 'left' | 'center' | 'right'
  width?: string
}

export function TableHeaderCell({ 
  children, 
  className, 
  align = 'left',
  width,
}: TableHeaderCellProps) {
  return (
    <th 
      className={clsx(
        align === 'center' && 'text-center',
        align === 'right' && 'text-right rtl:text-left',
        className
      )}
      style={{ width }}
    >
      {children}
    </th>
  )
}

interface TableCellProps {
  children?: ReactNode
  className?: string
  align?: 'left' | 'center' | 'right'
}

export function TableCell({ children, className, align = 'left' }: TableCellProps) {
  return (
    <td 
      className={clsx(
        align === 'center' && 'text-center',
        align === 'right' && 'text-right rtl:text-left',
        className
      )}
    >
      {children}
    </td>
  )
}

// Empty state for tables
interface TableEmptyStateProps {
  colSpan: number
  icon?: ReactNode
  title: string
  description?: string
  action?: ReactNode
}

export function TableEmptyState({ 
  colSpan, 
  icon, 
  title, 
  description, 
  action 
}: TableEmptyStateProps) {
  return (
    <tr>
      <td colSpan={colSpan} className="py-12 text-center">
        {icon && (
          <div className="flex justify-center mb-4 text-gray-400">
            {icon}
          </div>
        )}
        <h3 className="text-sm font-medium text-gray-900 dark:text-white">
          {title}
        </h3>
        {description && (
          <p className="mt-1 text-sm text-gray-500 dark:text-gray-400">
            {description}
          </p>
        )}
        {action && <div className="mt-4">{action}</div>}
      </td>
    </tr>
  )
}

// Loading state for tables
interface TableLoadingStateProps {
  colSpan: number
  rows?: number
}

export function TableLoadingState({ colSpan, rows = 5 }: TableLoadingStateProps) {
  return (
    <>
      {Array.from({ length: rows }).map((_, index) => (
        <tr key={index}>
          {Array.from({ length: colSpan }).map((_, cellIndex) => (
            <td key={cellIndex} className="py-4 px-4">
              <div className="skeleton h-4 w-full max-w-[200px]" />
            </td>
          ))}
        </tr>
      ))}
    </>
  )
}
