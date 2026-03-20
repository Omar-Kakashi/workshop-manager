import { useState, useRef, useEffect } from 'react'
import { useTranslation } from 'react-i18next'
import { PaperAirplaneIcon } from '@heroicons/react/24/solid'
import { UserCircleIcon, CpuChipIcon } from '@heroicons/react/24/outline'
import ReactMarkdown from 'react-markdown'
import classNames from 'classnames'
import { useAIStore } from '@/store/aiStore'


export const AIChat = () => {
  const { t } = useTranslation()
  const { queries, lastResponse, isLoading, ask } = useAIStore()
  const [input, setInput] = useState('')
  const messagesEndRef = useRef<HTMLDivElement>(null)
  const inputRef = useRef<HTMLTextAreaElement>(null)

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [queries, lastResponse])

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    
    if (!input.trim() || isLoading) return

    const question = input.trim()
    setInput('')
    
    await ask({ query: question })
    
    // Refocus input
    inputRef.current?.focus()
  }

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSubmit(e)
    }
  }

  // Combine queries and current response for display
  const messages: Array<{ role: 'user' | 'assistant', content: string, timestamp?: string }> = [
    ...queries.map(q => ([
      { role: 'user' as const, content: q.query_text, timestamp: q.created_at },
      { role: 'assistant' as const, content: q.response_text, timestamp: q.created_at }
    ])).flat(),
  ]

  // Add current loading state
  if (isLoading && input === '') {
    messages.push({ role: 'assistant', content: '...' })
  }

  return (
    <div className="flex flex-col h-full bg-white rounded-lg shadow-sm border border-gray-200">
      {/* Header */}
      <div className="flex items-center justify-between px-4 py-3 border-b border-gray-200">
        <div className="flex items-center space-x-2 rtl:space-x-reverse">
          <CpuChipIcon className="h-5 w-5 text-blue-600" />
          <h2 className="text-lg font-semibold text-gray-900">
            {t('ai.assistant')}
          </h2>
        </div>
        <span className="text-xs text-gray-500">
          {t('ai.poweredBy')}: OpenAI GPT-4
        </span>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {messages.length === 0 ? (
          <div className="flex flex-col items-center justify-center h-full text-center">
            <CpuChipIcon className="h-16 w-16 text-gray-300 mb-4" />
            <h3 className="text-lg font-medium text-gray-900 mb-2">
              {t('ai.welcomeTitle')}
            </h3>
            <p className="text-sm text-gray-600 max-w-md">
              {t('ai.welcomeDescription')}
            </p>
            <div className="mt-6 grid grid-cols-1 gap-2 w-full max-w-md">
              <button
                onClick={() => setInput(t('ai.sampleQuestion1'))}
                className="px-4 py-2 text-sm text-left text-gray-700 bg-gray-50 rounded-lg hover:bg-gray-100 transition"
              >
                {t('ai.sampleQuestion1')}
              </button>
              <button
                onClick={() => setInput(t('ai.sampleQuestion2'))}
                className="px-4 py-2 text-sm text-left text-gray-700 bg-gray-50 rounded-lg hover:bg-gray-100 transition"
              >
                {t('ai.sampleQuestion2')}
              </button>
              <button
                onClick={() => setInput(t('ai.sampleQuestion3'))}
                className="px-4 py-2 text-sm text-left text-gray-700 bg-gray-50 rounded-lg hover:bg-gray-100 transition"
              >
                {t('ai.sampleQuestion3')}
              </button>
            </div>
          </div>
        ) : (
          <>
            {messages.map((message, idx) => (
              <div
                key={idx}
                className={classNames(
                  'flex items-start space-x-3 rtl:space-x-reverse',
                  {
                    'justify-end': message.role === 'user'
                  }
                )}
              >
                {message.role === 'assistant' && (
                  <div className="flex-shrink-0">
                    <div className="h-8 w-8 rounded-full bg-blue-100 flex items-center justify-center">
                      <CpuChipIcon className="h-5 w-5 text-blue-600" />
                    </div>
                  </div>
                )}

                <div
                  className={classNames(
                    'flex-1 max-w-3xl rounded-lg px-4 py-3',
                    {
                      'bg-blue-600 text-white': message.role === 'user',
                      'bg-gray-100 text-gray-900': message.role === 'assistant'
                    }
                  )}
                >
                  {message.role === 'assistant' ? (
                    isLoading && idx === messages.length - 1 ? (
                      <div className="flex items-center space-x-2 rtl:space-x-reverse">
                        <div className="animate-pulse flex space-x-1 rtl:space-x-reverse">
                          <div className="h-2 w-2 bg-gray-400 rounded-full"></div>
                          <div className="h-2 w-2 bg-gray-400 rounded-full"></div>
                          <div className="h-2 w-2 bg-gray-400 rounded-full"></div>
                        </div>
                      </div>
                    ) : (
                      <div className="prose prose-sm max-w-none">
                        <ReactMarkdown
                          components={{
                            p: ({ children }) => <p className="mb-2 last:mb-0">{children}</p>,
                            ul: ({ children }) => <ul className="list-disc list-inside mb-2">{children}</ul>,
                            ol: ({ children }) => <ol className="list-decimal list-inside mb-2">{children}</ol>,
                            code: ({ children }) => (
                              <code className="bg-gray-200 px-1 py-0.5 rounded text-xs">{children}</code>
                            ),
                          }}
                        >
                          {message.content}
                        </ReactMarkdown>
                      </div>
                    )
                  ) : (
                    <p className="text-sm">{message.content}</p>
                  )}

                  {message.timestamp && (
                    <p className="text-xs mt-1 opacity-70">
                      {new Date(message.timestamp).toLocaleTimeString()}
                    </p>
                  )}
                </div>

                {message.role === 'user' && (
                  <div className="flex-shrink-0">
                    <div className="h-8 w-8 rounded-full bg-gray-200 flex items-center justify-center">
                      <UserCircleIcon className="h-5 w-5 text-gray-600" />
                    </div>
                  </div>
                )}
              </div>
            ))}
            <div ref={messagesEndRef} />
          </>
        )}
      </div>

      {/* Input */}
      <form onSubmit={handleSubmit} className="border-t border-gray-200 p-4">
        <div className="flex items-end space-x-3 rtl:space-x-reverse">
          <div className="flex-1">
            <textarea
              ref={inputRef}
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder={t('ai.inputPlaceholder')}
              rows={1}
              className="block w-full rounded-lg border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 resize-none"
              disabled={isLoading}
            />
          </div>
          <button
            type="submit"
            disabled={isLoading || !input.trim()}
            className={classNames(
              'inline-flex items-center justify-center rounded-lg px-4 py-2.5 text-sm font-semibold text-white shadow-sm transition',
              {
                'bg-blue-600 hover:bg-blue-700': !isLoading && input.trim(),
                'bg-gray-300 cursor-not-allowed': isLoading || !input.trim()
              }
            )}
          >
            <PaperAirplaneIcon className="h-5 w-5" />
          </button>
        </div>
      </form>
    </div>
  )
}

export default AIChat
