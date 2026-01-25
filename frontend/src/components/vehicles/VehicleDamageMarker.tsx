import { useState, useRef, MouseEvent } from 'react'
import { useTranslation } from 'react-i18next'
import type { DamageMarker, DamageView } from '@/types'

interface VehicleDamageMarkerProps {
  markers: DamageMarker[]
  onAddMarker?: (view: DamageView, x: number, y: number) => void
  onSelectMarker?: (marker: DamageMarker) => void
  selectedMarkerId?: string
  readonly?: boolean
}

// SVG viewBox dimensions
const VIEW_WIDTH = 400
const VIEW_HEIGHT = 300

// Damage type colors
const DAMAGE_COLORS: Record<string, string> = {
  scratch: '#FCD34D', // yellow
  dent: '#F97316', // orange
  crack: '#EF4444', // red
  rust: '#92400E', // brown
  paint: '#8B5CF6', // purple
  broken: '#DC2626', // dark red
  missing: '#1F2937', // dark gray
  other: '#6B7280', // gray
}

// Severity sizes
const SEVERITY_SIZES: Record<string, number> = {
  minor: 8,
  moderate: 12,
  major: 16,
}

const VehicleDamageMarker = ({
  markers,
  onAddMarker,
  onSelectMarker,
  selectedMarkerId,
  readonly = false,
}: VehicleDamageMarkerProps) => {
  const { t } = useTranslation()
  const [activeView, setActiveView] = useState<DamageView>('front')
  const svgRef = useRef<SVGSVGElement>(null)

  const views: { id: DamageView; label: string; icon: string }[] = [
    { id: 'front', label: t('vehicles.views.front'), icon: '🚗' },
    { id: 'back', label: t('vehicles.views.back'), icon: '🚙' },
    { id: 'left', label: t('vehicles.views.left'), icon: '◀️' },
    { id: 'right', label: t('vehicles.views.right'), icon: '▶️' },
    { id: 'top', label: t('vehicles.views.top'), icon: '⬆️' },
  ]

  const handleSvgClick = (e: MouseEvent<SVGSVGElement>) => {
    if (readonly || !onAddMarker) return

    const svg = svgRef.current
    if (!svg) return

    const rect = svg.getBoundingClientRect()
    const x = ((e.clientX - rect.left) / rect.width) * VIEW_WIDTH
    const y = ((e.clientY - rect.top) / rect.height) * VIEW_HEIGHT

    onAddMarker(activeView, x, y)
  }

  const activeMarkers = markers.filter((m) => m.view === activeView)

  // Simple vehicle outline SVGs for each view
  const renderVehicleOutline = () => {
    switch (activeView) {
      case 'front':
        return (
          <g stroke="#94A3B8" strokeWidth="2" fill="none">
            {/* Body */}
            <rect x="80" y="100" width="240" height="150" rx="20" />
            {/* Roof */}
            <path d="M 120 100 L 140 50 L 260 50 L 280 100" />
            {/* Windshield */}
            <path d="M 140 50 L 140 100 L 260 100 L 260 50" fill="#E2E8F0" />
            {/* Headlights */}
            <ellipse cx="110" cy="150" rx="20" ry="15" fill="#FEF3C7" />
            <ellipse cx="290" cy="150" rx="20" ry="15" fill="#FEF3C7" />
            {/* Grille */}
            <rect x="150" y="170" width="100" height="30" rx="5" />
            {/* Wheels */}
            <ellipse cx="120" cy="250" rx="35" ry="20" fill="#1F2937" />
            <ellipse cx="280" cy="250" rx="35" ry="20" fill="#1F2937" />
          </g>
        )
      case 'back':
        return (
          <g stroke="#94A3B8" strokeWidth="2" fill="none">
            {/* Body */}
            <rect x="80" y="100" width="240" height="150" rx="20" />
            {/* Roof */}
            <path d="M 120 100 L 140 50 L 260 50 L 280 100" />
            {/* Rear window */}
            <path d="M 140 50 L 140 100 L 260 100 L 260 50" fill="#E2E8F0" />
            {/* Tail lights */}
            <ellipse cx="110" cy="150" rx="20" ry="15" fill="#FCA5A5" />
            <ellipse cx="290" cy="150" rx="20" ry="15" fill="#FCA5A5" />
            {/* License plate */}
            <rect x="160" y="180" width="80" height="25" rx="3" fill="#F3F4F6" />
            {/* Wheels */}
            <ellipse cx="120" cy="250" rx="35" ry="20" fill="#1F2937" />
            <ellipse cx="280" cy="250" rx="35" ry="20" fill="#1F2937" />
          </g>
        )
      case 'left':
      case 'right':
        return (
          <g stroke="#94A3B8" strokeWidth="2" fill="none" transform={activeView === 'right' ? 'scale(-1,1) translate(-400,0)' : ''}>
            {/* Body */}
            <path d="M 50 180 L 50 140 L 80 100 L 150 80 L 250 80 L 290 100 L 350 140 L 350 180 Z" />
            {/* Windows */}
            <path d="M 90 100 L 120 85 L 180 85 L 180 140 L 90 140 Z" fill="#E2E8F0" />
            <path d="M 190 85 L 250 85 L 280 110 L 280 140 L 190 140 Z" fill="#E2E8F0" />
            {/* Door line */}
            <line x1="185" y1="85" x2="185" y2="180" />
            {/* Door handles */}
            <rect x="140" y="120" width="20" height="5" rx="2" />
            <rect x="220" y="120" width="20" height="5" rx="2" />
            {/* Front wheel */}
            <circle cx="100" cy="200" r="40" fill="#1F2937" />
            <circle cx="100" cy="200" r="25" stroke="#6B7280" fill="#374151" />
            {/* Rear wheel */}
            <circle cx="300" cy="200" r="40" fill="#1F2937" />
            <circle cx="300" cy="200" r="25" stroke="#6B7280" fill="#374151" />
            {/* Mirrors */}
            <ellipse cx="85" cy="110" rx="10" ry="8" fill="#94A3B8" />
          </g>
        )
      case 'top':
        return (
          <g stroke="#94A3B8" strokeWidth="2" fill="none">
            {/* Body outline */}
            <path d="M 120 50 L 280 50 L 300 80 L 300 220 L 280 250 L 120 250 L 100 220 L 100 80 Z" />
            {/* Windshield */}
            <path d="M 130 60 L 270 60 L 290 90 L 110 90 Z" fill="#E2E8F0" />
            {/* Roof */}
            <rect x="110" y="100" width="180" height="80" rx="10" fill="#CBD5E1" />
            {/* Rear window */}
            <path d="M 130 240 L 270 240 L 290 210 L 110 210 Z" fill="#E2E8F0" />
            {/* Mirrors */}
            <ellipse cx="95" cy="85" rx="12" ry="8" fill="#94A3B8" />
            <ellipse cx="305" cy="85" rx="12" ry="8" fill="#94A3B8" />
            {/* Center line */}
            <line x1="200" y1="60" x2="200" y2="240" strokeDasharray="5,5" stroke="#CBD5E1" />
          </g>
        )
    }
  }

  return (
    <div className="border border-gray-200 rounded-lg overflow-hidden">
      {/* View tabs */}
      <div className="flex border-b border-gray-200 bg-gray-50">
        {views.map((view) => (
          <button
            key={view.id}
            onClick={() => setActiveView(view.id)}
            className={`flex-1 px-4 py-3 text-sm font-medium transition-colors ${
              activeView === view.id
                ? 'bg-white text-primary-600 border-b-2 border-primary-500'
                : 'text-gray-500 hover:text-gray-700 hover:bg-gray-100'
            }`}
          >
            <span className="mr-2">{view.icon}</span>
            {view.label}
            {markers.filter((m) => m.view === view.id).length > 0 && (
              <span className="ml-2 px-2 py-0.5 text-xs bg-red-100 text-red-600 rounded-full">
                {markers.filter((m) => m.view === view.id).length}
              </span>
            )}
          </button>
        ))}
      </div>

      {/* SVG Canvas */}
      <div className="relative bg-gray-50 p-4">
        <svg
          ref={svgRef}
          viewBox={`0 0 ${VIEW_WIDTH} ${VIEW_HEIGHT}`}
          className={`w-full h-auto max-h-[400px] ${!readonly ? 'cursor-crosshair' : ''}`}
          onClick={handleSvgClick}
        >
          {/* Grid background */}
          <defs>
            <pattern id="grid" width="20" height="20" patternUnits="userSpaceOnUse">
              <path d="M 20 0 L 0 0 0 20" fill="none" stroke="#E5E7EB" strokeWidth="0.5" />
            </pattern>
          </defs>
          <rect width="100%" height="100%" fill="url(#grid)" />

          {/* Vehicle outline */}
          {renderVehicleOutline()}

          {/* Damage markers */}
          {activeMarkers.map((marker) => (
            <g
              key={marker.id}
              onClick={(e) => {
                e.stopPropagation()
                onSelectMarker?.(marker)
              }}
              className="cursor-pointer"
            >
              <circle
                cx={marker.x_position}
                cy={marker.y_position}
                r={SEVERITY_SIZES[marker.severity] + 4}
                fill={selectedMarkerId === marker.id ? '#3B82F6' : 'transparent'}
                opacity={0.3}
              />
              <circle
                cx={marker.x_position}
                cy={marker.y_position}
                r={SEVERITY_SIZES[marker.severity]}
                fill={marker.is_repaired ? '#10B981' : DAMAGE_COLORS[marker.damage_type]}
                stroke={selectedMarkerId === marker.id ? '#1D4ED8' : '#FFFFFF'}
                strokeWidth="2"
              />
              {marker.is_pre_existing && (
                <text
                  x={marker.x_position}
                  y={marker.y_position + 4}
                  textAnchor="middle"
                  fontSize="10"
                  fill="white"
                  fontWeight="bold"
                >
                  P
                </text>
              )}
            </g>
          ))}
        </svg>

        {/* Instructions */}
        {!readonly && (
          <div className="absolute bottom-2 left-2 text-xs text-gray-500 bg-white/80 px-2 py-1 rounded">
            {t('vehicles.clickToMark')}
          </div>
        )}
      </div>

      {/* Legend */}
      <div className="p-4 bg-gray-50 border-t border-gray-200">
        <div className="text-xs font-medium text-gray-500 mb-2">{t('vehicles.damageLegend')}</div>
        <div className="flex flex-wrap gap-3">
          {Object.entries(DAMAGE_COLORS).map(([type, color]) => (
            <div key={type} className="flex items-center gap-1">
              <div
                className="w-3 h-3 rounded-full"
                style={{ backgroundColor: color }}
              />
              <span className="text-xs text-gray-600 capitalize">{t(`vehicles.damageTypes.${type}`)}</span>
            </div>
          ))}
        </div>
        <div className="flex gap-4 mt-2 pt-2 border-t border-gray-200">
          <div className="flex items-center gap-1">
            <div className="w-2 h-2 rounded-full bg-gray-400" />
            <span className="text-xs text-gray-500">{t('vehicles.minor')}</span>
          </div>
          <div className="flex items-center gap-1">
            <div className="w-3 h-3 rounded-full bg-gray-400" />
            <span className="text-xs text-gray-500">{t('vehicles.moderate')}</span>
          </div>
          <div className="flex items-center gap-1">
            <div className="w-4 h-4 rounded-full bg-gray-400" />
            <span className="text-xs text-gray-500">{t('vehicles.major')}</span>
          </div>
          <div className="flex items-center gap-1">
            <div className="w-3 h-3 rounded-full bg-green-500" />
            <span className="text-xs text-gray-500">{t('vehicles.repaired')}</span>
          </div>
          <div className="flex items-center gap-1">
            <div className="w-3 h-3 rounded-full bg-gray-400 flex items-center justify-center text-white text-[8px] font-bold">
              P
            </div>
            <span className="text-xs text-gray-500">{t('vehicles.preExisting')}</span>
          </div>
        </div>
      </div>

      {/* Active markers list */}
      {activeMarkers.length > 0 && (
        <div className="p-4 border-t border-gray-200">
          <div className="text-sm font-medium text-gray-700 mb-2">
            {t('vehicles.markersOnView', { view: activeView, count: activeMarkers.length })}
          </div>
          <div className="space-y-2 max-h-40 overflow-y-auto">
            {activeMarkers.map((marker) => (
              <div
                key={marker.id}
                onClick={() => onSelectMarker?.(marker)}
                className={`flex items-center justify-between p-2 rounded border cursor-pointer transition-colors ${
                  selectedMarkerId === marker.id
                    ? 'border-primary-500 bg-primary-50'
                    : 'border-gray-200 hover:bg-gray-50'
                }`}
              >
                <div className="flex items-center gap-2">
                  <div
                    className="w-4 h-4 rounded-full"
                    style={{ backgroundColor: marker.is_repaired ? '#10B981' : DAMAGE_COLORS[marker.damage_type] }}
                  />
                  <div>
                    <span className="text-sm font-medium capitalize">
                      {t(`vehicles.damageTypes.${marker.damage_type}`)}
                    </span>
                    <span className="text-xs text-gray-500 ml-2">
                      ({t(`vehicles.${marker.severity}`)})
                    </span>
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  {marker.is_pre_existing && (
                    <span className="text-xs bg-gray-100 text-gray-600 px-2 py-0.5 rounded">
                      {t('vehicles.preExisting')}
                    </span>
                  )}
                  {marker.is_repaired && (
                    <span className="text-xs bg-green-100 text-green-600 px-2 py-0.5 rounded">
                      {t('vehicles.repaired')}
                    </span>
                  )}
                  {marker.photo && <span className="text-gray-400">📷</span>}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}

export default VehicleDamageMarker
