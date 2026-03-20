import { useState, useEffect, useRef } from 'react'
import { useNavigate, useParams, useSearchParams } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { 
  CameraIcon, 
  CheckCircleIcon, 
  XCircleIcon,
  ExclamationTriangleIcon,
  ChevronDownIcon,
  ChevronRightIcon,
  ArrowPathIcon
} from '@heroicons/react/24/outline'
import { Button, Card } from '../../components/ui'
import { inspectionService, jobService } from '../../services/api'

type InspectionStatus = 'good' | 'fair' | 'poor' | 'critical' | 'not_applicable'

interface InspectionItemResult {
  item_id: string
  item_name: string
  item_name_ar?: string
  status: InspectionStatus | null
  notes: string
  photos: File[]
  photoUrls: string[]
}

interface InspectionCategory {
  id: string
  name: string
  name_ar?: string
  items: InspectionItemResult[]
  isOpen: boolean
}

const statusConfig: Record<InspectionStatus, { color: string; icon: React.ElementType; label: string }> = {
  good: { color: 'bg-green-100 text-green-700 border-green-300', icon: CheckCircleIcon, label: 'Good' },
  fair: { color: 'bg-yellow-100 text-yellow-700 border-yellow-300', icon: ExclamationTriangleIcon, label: 'Fair' },
  poor: { color: 'bg-red-100 text-red-700 border-red-300', icon: XCircleIcon, label: 'Poor' },
  critical: { color: 'bg-red-200 text-red-800 border-red-400', icon: ExclamationTriangleIcon, label: 'Critical' },
  not_applicable: { color: 'bg-gray-100 text-gray-500 border-gray-300', icon: ArrowPathIcon, label: 'N/A' }
}

export default function InspectionFormPage() {
  const { t, i18n } = useTranslation()
  const navigate = useNavigate()
  const { id } = useParams() // Inspection ID if editing
  const [searchParams] = useSearchParams()
  const jobId = searchParams.get('job')
  const templateId = searchParams.get('template')

  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [categories, setCategories] = useState<InspectionCategory[]>([])
  const [inspectionType, setInspectionType] = useState<'pre' | 'post' | 'qc'>('pre')
  const [findings, setFindings] = useState('')
  const [recommendations, setRecommendations] = useState('')
  const [templates, setTemplates] = useState<any[]>([])
  const [selectedTemplate, setSelectedTemplate] = useState<string | null>(null)
  const [jobInfo, setJobInfo] = useState<any>(null)

  const fileInputRefs = useRef<{ [key: string]: HTMLInputElement | null }>({})
  const isArabic = i18n.language === 'ar'
  const isEditing = !!id

  useEffect(() => {
    loadInitialData()
  }, [id, templateId])

  async function loadInitialData() {
    setLoading(true)
    try {
      // Load templates
      const templatesRes = await inspectionService.templates.list()
      setTemplates(Array.isArray(templatesRes) ? templatesRes : [])

      // If editing existing inspection
      if (id) {
        const inspection = await inspectionService.get(id)
        setInspectionType(inspection.inspection_type)
        setFindings(inspection.findings || '')
        setRecommendations(inspection.recommendations || '')
        
        // Load results into categories
        if (inspection.results) {
          groupResultsIntoCategories(inspection.results)
        }
      } else if (templateId) {
        // Load template structure
        await loadTemplate(templateId)
        setSelectedTemplate(templateId)
      }

      // Load job info if provided
      if (jobId && !id) {
        const job = await jobService.get(jobId)
        setJobInfo(job)
      }
    } catch (error) {
      console.error('Failed to load data:', error)
    } finally {
      setLoading(false)
    }
  }

  async function loadTemplate(templateId: string) {
    try {
      const template = await inspectionService.templates.get(templateId)
      
      if (template.categories) {
        const formattedCategories: InspectionCategory[] = template.categories.map((cat: any) => ({
          id: cat.id,
          name: cat.name,
          name_ar: cat.name_ar,
          isOpen: true,
          items: cat.items?.map((item: any) => ({
            item_id: item.id,
            item_name: item.name,
            item_name_ar: item.name_ar,
            status: null,
            notes: '',
            photos: [],
            photoUrls: []
          })) || []
        }))
        setCategories(formattedCategories)
      }
    } catch (error) {
      console.error('Failed to load template:', error)
    }
  }

  function groupResultsIntoCategories(results: any[]) {
    // Group results by category for display
    const categoryMap = new Map<string, InspectionCategory>()
    
    results.forEach(result => {
      // Results don't have nested structure - create a default category
      const catId = 'results'
      if (!categoryMap.has(catId)) {
        categoryMap.set(catId, {
          id: 'results',
          name: 'Inspection Results',
          name_ar: 'نتائج الفحص',
          isOpen: true,
          items: []
        })
      }
      categoryMap.get(catId)!.items.push({
        item_id: result.id || result.item,
        item_name: result.item_name || result.name || 'Item',
        item_name_ar: result.item_name_ar,
        status: result.status,
        notes: result.notes || '',
        photos: [],
        photoUrls: result.photos?.map((p: any) => p.image || p.photo_url) || []
      })
    })

    setCategories(Array.from(categoryMap.values()))
  }

  function toggleCategory(categoryId: string) {
    setCategories(cats => cats.map(cat => 
      cat.id === categoryId ? { ...cat, isOpen: !cat.isOpen } : cat
    ))
  }

  function updateItemStatus(categoryId: string, itemId: string, status: InspectionStatus) {
    setCategories(cats => cats.map(cat => {
      if (cat.id !== categoryId) return cat
      return {
        ...cat,
        items: cat.items.map(item => 
          item.item_id === itemId ? { ...item, status } : item
        )
      }
    }))
  }

  function updateItemNotes(categoryId: string, itemId: string, notes: string) {
    setCategories(cats => cats.map(cat => {
      if (cat.id !== categoryId) return cat
      return {
        ...cat,
        items: cat.items.map(item => 
          item.item_id === itemId ? { ...item, notes } : item
        )
      }
    }))
  }

  function handlePhotoUpload(categoryId: string, itemId: string, files: FileList | null) {
    if (!files) return
    
    setCategories(cats => cats.map(cat => {
      if (cat.id !== categoryId) return cat
      return {
        ...cat,
        items: cat.items.map(item => {
          if (item.item_id !== itemId) return item
          const newPhotos = [...item.photos, ...Array.from(files)]
          const newUrls = Array.from(files).map(file => URL.createObjectURL(file))
          return { 
            ...item, 
            photos: newPhotos,
            photoUrls: [...item.photoUrls, ...newUrls]
          }
        })
      }
    }))
  }

  function removePhoto(categoryId: string, itemId: string, photoIndex: number) {
    setCategories(cats => cats.map(cat => {
      if (cat.id !== categoryId) return cat
      return {
        ...cat,
        items: cat.items.map(item => {
          if (item.item_id !== itemId) return item
          const newPhotos = item.photos.filter((_, i) => i !== photoIndex)
          const newUrls = item.photoUrls.filter((_, i) => i !== photoIndex)
          return { ...item, photos: newPhotos, photoUrls: newUrls }
        })
      }
    }))
  }

  function setAllStatus(status: InspectionStatus) {
    setCategories(cats => cats.map(cat => ({
      ...cat,
      items: cat.items.map(item => ({ ...item, status }))
    })))
  }

  // Calculate progress
  const totalItems = categories.reduce((sum, cat) => sum + cat.items.length, 0)
  const completedItems = categories.reduce((sum, cat) => 
    sum + cat.items.filter(item => item.status !== null).length, 0
  )
  const progress = totalItems > 0 ? Math.round((completedItems / totalItems) * 100) : 0

  // Count statuses
  const statusCounts = {
    good: 0,
    fair: 0,
    poor: 0,
    critical: 0,
    not_applicable: 0
  }
  categories.forEach(cat => {
    cat.items.forEach(item => {
      if (item.status) statusCounts[item.status]++
    })
  })

  async function handleSave(generateQuote = false) {
    setSaving(true)
    try {
      const results = categories.flatMap(cat => 
        cat.items.map(item => ({
          inspection_item: item.item_id,
          status: item.status || 'not_applicable',
          notes: item.notes
        }))
      )

      const inspectionData: any = {
        job_card: jobId || undefined,
        inspection_type: inspectionType,
        template: selectedTemplate || undefined,
        findings,
        recommendations,
        results
      }

      let savedInspection
      if (isEditing && id) {
        savedInspection = await inspectionService.update(id, inspectionData)
      } else {
        savedInspection = await inspectionService.createFull(inspectionData)
      }

      // TODO: Upload photos for each result

      if (generateQuote && savedInspection.id) {
        // Navigate to quote builder with inspection pre-filled
        navigate(`/quotes/new?inspection=${savedInspection.id}&job=${jobId || ''}`)
      } else {
        navigate(jobId ? `/jobs/${jobId}` : '/inspections')
      }
    } catch (error) {
      console.error('Failed to save inspection:', error)
    } finally {
      setSaving(false)
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
      </div>
    )
  }

  // Template selection screen
  if (!isEditing && !selectedTemplate && templates.length > 0) {
    return (
      <div className="space-y-6">
        <h1 className="text-2xl font-bold text-gray-900 dark:text-white">
          {t('inspections.selectTemplate', 'Select Inspection Template')}
        </h1>
        
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {templates.map(template => (
            <Card 
              key={template.id}
              className="cursor-pointer hover:border-primary-500 hover:shadow-lg transition-all"
              onClick={() => {
                setSelectedTemplate(template.id)
                loadTemplate(template.id)
              }}
            >
              <div className="p-6">
                <h3 className="text-lg font-semibold mb-2">
                  {isArabic && template.name_ar ? template.name_ar : template.name}
                </h3>
                <p className="text-sm text-gray-600 dark:text-gray-400 mb-4">
                  {template.description}
                </p>
                <div className="flex items-center justify-between">
                  <span className="text-sm text-gray-500">
                    {template.template_type === 'health_check_36' && '36 Points'}
                    {template.template_type === 'comprehensive_360' && '360 Points'}
                    {template.template_type === 'custom' && 'Custom'}
                  </span>
                  <Button variant="primary" size="sm">
                    {t('common.select')}
                  </Button>
                </div>
              </div>
            </Card>
          ))}
        </div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900 dark:text-white">
            {isEditing ? t('inspections.editInspection') : t('inspections.newInspection')}
          </h1>
          {jobInfo && (
            <p className="text-gray-600 dark:text-gray-400">
              {t('jobs.jobNumber')}: {jobInfo.job_number} | 
              {jobInfo.vehicle?.make} {jobInfo.vehicle?.model} - {jobInfo.vehicle?.license_plate}
            </p>
          )}
        </div>
        <div className="flex items-center gap-3">
          <Button variant="outline" onClick={() => navigate(-1)}>
            {t('common.cancel')}
          </Button>
          <Button variant="outline" onClick={() => handleSave(false)} disabled={saving}>
            {t('common.save')}
          </Button>
          <Button 
            variant="primary" 
            onClick={() => handleSave(true)} 
            disabled={saving || progress < 100}
          >
            {t('inspections.saveAndCreateQuote', 'Save & Create Quote')}
          </Button>
        </div>
      </div>

      {/* Progress Bar */}
      <Card>
        <div className="p-4">
          <div className="flex items-center justify-between mb-2">
            <span className="text-sm font-medium text-gray-700 dark:text-gray-300">
              {t('inspections.progress', 'Progress')}: {completedItems} / {totalItems}
            </span>
            <span className="text-sm font-medium text-primary-600">{progress}%</span>
          </div>
          <div className="w-full bg-gray-200 dark:bg-gray-700 rounded-full h-2.5">
            <div 
              className="bg-primary-600 h-2.5 rounded-full transition-all duration-300"
              style={{ width: `${progress}%` }}
            ></div>
          </div>
          
          {/* Status Summary */}
          <div className="flex items-center gap-4 mt-4">
            <div className="flex items-center gap-1">
              <CheckCircleIcon className="h-5 w-5 text-green-600" />
              <span className="text-sm">{statusCounts.good} Good</span>
            </div>
            <div className="flex items-center gap-1">
              <ExclamationTriangleIcon className="h-5 w-5 text-yellow-600" />
              <span className="text-sm">{statusCounts.fair} Fair</span>
            </div>
            <div className="flex items-center gap-1">
              <XCircleIcon className="h-5 w-5 text-red-600" />
              <span className="text-sm">{statusCounts.poor} Poor</span>
            </div>
          </div>

          {/* Quick Actions */}
          <div className="flex items-center gap-2 mt-4">
            <span className="text-sm text-gray-500">{t('inspections.quickSet', 'Quick set all')}:</span>
            {(['good', 'fair', 'poor', 'critical', 'not_applicable'] as InspectionStatus[]).map(status => {
              const config = statusConfig[status]
              return (
                <button
                  key={status}
                  onClick={() => setAllStatus(status)}
                  className={`px-3 py-1 rounded-md text-xs font-medium border ${config.color}`}
                >
                  {config.label}
                </button>
              )
            })}
          </div>
        </div>
      </Card>

      {/* Inspection Type */}
      <Card>
        <div className="p-4">
          <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
            {t('inspections.type', 'Inspection Type')}
          </label>
          <div className="flex items-center gap-4">
            {(['pre', 'post', 'qc'] as const).map(type => (
              <label key={type} className="flex items-center gap-2 cursor-pointer">
                <input
                  type="radio"
                  name="inspectionType"
                  value={type}
                  checked={inspectionType === type}
                  onChange={() => setInspectionType(type)}
                  className="text-primary-600"
                />
                <span>{t(`inspections.type.${type}`)}</span>
              </label>
            ))}
          </div>
        </div>
      </Card>

      {/* Checklist Categories */}
      {categories.map(category => (
        <Card key={category.id}>
          <div
            className="p-4 flex items-center justify-between cursor-pointer bg-gray-50 dark:bg-gray-800"
            onClick={() => toggleCategory(category.id)}
          >
            <h2 className="text-lg font-semibold">
              {isArabic && category.name_ar ? category.name_ar : category.name}
              <span className="text-sm font-normal text-gray-500 ml-2">
                ({category.items.filter(i => i.status).length}/{category.items.length})
              </span>
            </h2>
            {category.isOpen 
              ? <ChevronDownIcon className="h-5 w-5" />
              : <ChevronRightIcon className="h-5 w-5" />
            }
          </div>

          {category.isOpen && (
            <div className="divide-y divide-gray-100 dark:divide-gray-800">
              {category.items.map(item => (
                <div key={item.item_id} className="p-4">
                  <div className="flex items-start justify-between mb-3">
                    <span className="font-medium">
                      {isArabic && item.item_name_ar ? item.item_name_ar : item.item_name}
                    </span>
                    <div className="flex items-center gap-2">
                      {(['good', 'fair', 'poor', 'critical', 'not_applicable'] as InspectionStatus[]).map(status => {
                        const config = statusConfig[status]
                        const isSelected = item.status === status
                        return (
                          <button
                            key={status}
                            onClick={() => updateItemStatus(category.id, item.item_id, status)}
                            className={`p-2 rounded-lg border-2 transition-all ${
                              isSelected 
                                ? config.color + ' border-current' 
                                : 'border-gray-200 dark:border-gray-700 hover:border-gray-400'
                            }`}
                            title={config.label}
                          >
                            <config.icon className="h-5 w-5" />
                          </button>
                        )
                      })}
                    </div>
                  </div>

                  {/* Notes */}
                  <div className="mb-3">
                    <input
                      type="text"
                      placeholder={t('inspections.addNotes', 'Add notes...')}
                      value={item.notes}
                      onChange={(e) => updateItemNotes(category.id, item.item_id, e.target.value)}
                      className="w-full rounded-lg border-gray-300 dark:border-gray-600 dark:bg-gray-700 text-sm"
                    />
                  </div>

                  {/* Photos */}
                  <div className="flex items-center gap-2 flex-wrap">
                    {item.photoUrls.map((url, photoIndex) => (
                      <div key={photoIndex} className="relative">
                        <img 
                          src={url} 
                          alt={`Photo ${photoIndex + 1}`}
                          className="h-16 w-16 object-cover rounded-lg"
                        />
                        <button
                          onClick={() => removePhoto(category.id, item.item_id, photoIndex)}
                          className="absolute -top-2 -right-2 bg-red-500 text-white rounded-full p-0.5"
                        >
                          <XCircleIcon className="h-4 w-4" />
                        </button>
                      </div>
                    ))}
                    <button
                      onClick={() => fileInputRefs.current[item.item_id]?.click()}
                      className="h-16 w-16 border-2 border-dashed border-gray-300 dark:border-gray-600 rounded-lg flex items-center justify-center hover:border-primary-500"
                    >
                      <CameraIcon className="h-6 w-6 text-gray-400" />
                    </button>
                    <input
                      type="file"
                      accept="image/*"
                      multiple
                      className="hidden"
                      ref={el => fileInputRefs.current[item.item_id] = el}
                      onChange={(e) => handlePhotoUpload(category.id, item.item_id, e.target.files)}
                    />
                  </div>
                </div>
              ))}
            </div>
          )}
        </Card>
      ))}

      {/* Findings & Recommendations */}
      <Card>
        <div className="p-6 space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
              {t('inspections.findings', 'Findings')}
            </label>
            <textarea
              value={findings}
              onChange={(e) => setFindings(e.target.value)}
              rows={4}
              className="w-full rounded-lg border-gray-300 dark:border-gray-600 dark:bg-gray-700"
              placeholder={t('inspections.findingsPlaceholder', 'Summarize key findings from the inspection...')}
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
              {t('inspections.recommendations', 'Recommendations')}
            </label>
            <textarea
              value={recommendations}
              onChange={(e) => setRecommendations(e.target.value)}
              rows={4}
              className="w-full rounded-lg border-gray-300 dark:border-gray-600 dark:bg-gray-700"
              placeholder={t('inspections.recommendationsPlaceholder', 'List recommended repairs and services...')}
            />
          </div>
        </div>
      </Card>
    </div>
  )
}
