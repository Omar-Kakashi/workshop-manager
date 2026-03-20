"""
Operations URL Configuration - Phase 2
Core workshop operations: Job Cards, Quotes, Inspections, QC, Gantt
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    # Service & Bay
    ServiceCategoryViewSet, ServiceTypeViewSet,
    BayTypeViewSet, BayViewSet,
    # Job Card
    JobCardViewSet, JobServiceLineViewSet,
    # Inspection
    InspectionTemplateViewSet, InspectionViewSet,
    # Quotes
    QuoteViewSet, QuoteItemViewSet,
    # QC
    QCTemplateViewSet, QCCheckViewSet, DeliveryChecklistViewSet,
    # Time & Assignments
    TimeEntryViewSet, JobAssignmentViewSet, BayAssignmentViewSet,
    # Appointments
    TimeSlotViewSet, AppointmentViewSet,
    # Customer Satisfaction
    QuickCSSurveyViewSet,
    # Production Groups & Objectives
    ProductionGroupViewSet, GroupMembershipViewSet, ProductionObjectiveViewSet,
    # Dashboard
    GanttDashboardView, DashboardKPIView,
)

router = DefaultRouter()

# Service & Bay
router.register(r'service-categories', ServiceCategoryViewSet, basename='service-category')
router.register(r'service-types', ServiceTypeViewSet, basename='service-type')
router.register(r'bay-types', BayTypeViewSet, basename='bay-type')
router.register(r'bays', BayViewSet, basename='bay')

# Job Cards
router.register(r'jobs', JobCardViewSet, basename='job')
router.register(r'job-service-lines', JobServiceLineViewSet, basename='job-service-line')

# Inspections
router.register(r'inspection-templates', InspectionTemplateViewSet, basename='inspection-template')
router.register(r'inspections', InspectionViewSet, basename='inspection')

# Quotes
router.register(r'quotes', QuoteViewSet, basename='quote')
router.register(r'quote-items', QuoteItemViewSet, basename='quote-item')

# Quality Control
router.register(r'qc-templates', QCTemplateViewSet, basename='qc-template')
router.register(r'qc-checks', QCCheckViewSet, basename='qc-check')
router.register(r'delivery-checklists', DeliveryChecklistViewSet, basename='delivery-checklist')

# Time & Assignments
router.register(r'time-entries', TimeEntryViewSet, basename='time-entry')
router.register(r'job-assignments', JobAssignmentViewSet, basename='job-assignment')
router.register(r'bay-assignments', BayAssignmentViewSet, basename='bay-assignment')

# Appointments
router.register(r'time-slots', TimeSlotViewSet, basename='time-slot')
router.register(r'appointments', AppointmentViewSet, basename='appointment')

# Customer Satisfaction
router.register(r'cs-surveys', QuickCSSurveyViewSet, basename='cs-survey')

# Production Groups & Objectives (Large/Enterprise tier)
router.register(r'production-groups', ProductionGroupViewSet, basename='production-group')
router.register(r'group-memberships', GroupMembershipViewSet, basename='group-membership')
router.register(r'production-objectives', ProductionObjectiveViewSet, basename='production-objective')

app_name = 'operations'

urlpatterns = [
    path('', include(router.urls)),
    # Dashboard endpoints
    path('dashboard/gantt/', GanttDashboardView.as_view(), name='gantt-dashboard'),
    path('dashboard/kpi/', DashboardKPIView.as_view(), name='dashboard-kpi'),
]
