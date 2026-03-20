import { useTranslation } from 'react-i18next'
import { CpuChipIcon } from '@heroicons/react/24/outline'
import { AIChat } from '@/components/ai/AIChat'

export const AIAssistant = () => {
  const { t } = useTranslation()

  return (
    <div className="h-full flex flex-col">
      {/* Header */}
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-gray-900 flex items-center space-x-3 rtl:space-x-reverse">
          <CpuChipIcon className="h-8 w-8 text-blue-600" />
          <span>{t('ai.assistant')}</span>
        </h1>
        <p className="mt-1 text-sm text-gray-600">
          {t('ai.assistantDescription')}
        </p>
      </div>

      {/* Chat Component */}
      <div className="flex-1 min-h-0">
        <AIChat />
      </div>
    </div>
  )
}

export default AIAssistant
