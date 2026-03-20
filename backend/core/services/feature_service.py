"""
Feature Service - Tier-based Feature Management

Controls feature availability based on workshop tier.
"""
from apps.tenants.models import WorkshopProfile


class FeatureService:
    """Service for managing tier-based feature availability."""
    
    # Feature matrix by tier
    TIER_FEATURES = {
        'micro': {
            'role_based_access': False,
            'technician_assignment': False,
            'bay_management': False,
            'qc_workflow': False,
            'gantt_dashboard': False,
            'production_objectives': False,
            'groups': False,
            'capacity_calculator': False,
            'promise_time_ai': False,
        },
        'small': {
            'role_based_access': True,
            'technician_assignment': True,
            'bay_management': 'basic',
            'qc_workflow': 'simple',
            'gantt_dashboard': False,
            'production_objectives': False,
            'groups': False,
            'capacity_calculator': False,
            'promise_time_ai': False,
        },
        'medium': {
            'role_based_access': True,
            'technician_assignment': True,
            'bay_management': True,
            'qc_workflow': True,
            'gantt_dashboard': True,
            'production_objectives': 'optional',
            'groups': False,
            'capacity_calculator': True,
            'promise_time_ai': True,
        },
        'large': {
            'role_based_access': True,
            'technician_assignment': True,
            'bay_management': True,
            'qc_workflow': True,
            'gantt_dashboard': True,
            'production_objectives': True,
            'groups': True,
            'capacity_calculator': True,
            'promise_time_ai': True,
            'cost_of_sale_tracking': True,
            'three_day_call_in': True,
        },
        'enterprise': {
            'role_based_access': True,
            'technician_assignment': True,
            'bay_management': True,
            'qc_workflow': True,
            'gantt_dashboard': True,
            'production_objectives': True,
            'groups': True,
            'super_groups': True,
            'multi_location': True,
            'capacity_calculator': True,
            'promise_time_ai': True,
            'cost_of_sale_tracking': True,
            'three_day_call_in': True,
            'team_pay': True,
        },
    }
    
    @staticmethod
    def is_feature_enabled(tenant, feature_name):
        """
        Check if a feature is enabled for this tenant's tier.
        
        Args:
            tenant: Tenant instance or tenant ID
            feature_name: Feature to check
            
        Returns:
            bool or str: True/False or feature level (e.g., 'basic', 'optional')
        """
        try:
            profile = WorkshopProfile.objects.get(tenant=tenant)
            tier_features = FeatureService.TIER_FEATURES.get(profile.workshop_tier, {})
            return tier_features.get(feature_name, False)
        except WorkshopProfile.DoesNotExist:
            # Default to small tier if no profile
            return FeatureService.TIER_FEATURES['small'].get(feature_name, False)
    
    @staticmethod
    def get_enabled_features(tenant):
        """
        Get all enabled features for a tenant.
        
        Args:
            tenant: Tenant instance
            
        Returns:
            dict of enabled features
        """
        try:
            profile = WorkshopProfile.objects.get(tenant=tenant)
            return FeatureService.TIER_FEATURES.get(profile.workshop_tier, {})
        except WorkshopProfile.DoesNotExist:
            return FeatureService.TIER_FEATURES['small']
    
    @staticmethod
    def get_feature_requirements(feature_name):
        """
        Get minimum tier required for a feature.
        
        Args:
            feature_name: Feature to check
            
        Returns:
            str: Minimum tier name or None
        """
        for tier, features in FeatureService.TIER_FEATURES.items():
            if features.get(feature_name):
                return tier
        return None
    
    @staticmethod
    def check_feature_access(tenant, feature_name, raise_exception=False):
        """
        Check feature access and optionally raise exception if denied.
        
        Args:
            tenant: Tenant instance
            feature_name: Feature to check
            raise_exception: Whether to raise exception if access denied
            
        Returns:
            bool: True if access granted
            
        Raises:
            PermissionError: If access denied and raise_exception=True
        """
        has_access = FeatureService.is_feature_enabled(tenant, feature_name)
        
        if not has_access and raise_exception:
            try:
                profile = WorkshopProfile.objects.get(tenant=tenant)
                current_tier = profile.get_workshop_tier_display()
            except WorkshopProfile.DoesNotExist:
                current_tier = 'Small'
            
            min_tier = FeatureService.get_feature_requirements(feature_name)
            raise PermissionError(
                f"Feature '{feature_name}' requires {min_tier.title()} tier or higher. "
                f"Current tier: {current_tier}"
            )
        
        return bool(has_access)


class WorkflowService:
    """Service for tier-based workflow simplifications."""
    
    @staticmethod
    def simplify_for_tier(tenant, workflow_type):
        """
        Get simplified workflow steps based on tier.
        
        Args:
            tenant: Tenant instance
            workflow_type: Type of workflow (e.g., 'job_card', 'inspection')
            
        Returns:
            dict with simplified workflow configuration
        """
        try:
            profile = WorkshopProfile.objects.get(tenant=tenant)
            tier = profile.workshop_tier
        except WorkshopProfile.DoesNotExist:
            tier = 'small'
        
        workflows = {
            'job_card': {
                'micro': {
                    'skip_bay_assignment': True,
                    'skip_tech_assignment': True,
                    'skip_qc': True,
                    'auto_assign_owner': True,
                },
                'small': {
                    'skip_bay_assignment': False,
                    'skip_tech_assignment': False,
                    'skip_qc': False,
                    'simple_qc': True,
                },
                'medium': {
                    'skip_bay_assignment': False,
                    'skip_tech_assignment': False,
                    'skip_qc': False,
                    'full_qc': True,
                },
                'large': {
                    'skip_bay_assignment': False,
                    'skip_tech_assignment': False,
                    'skip_qc': False,
                    'full_qc': True,
                    'require_production_tracking': True,
                },
                'enterprise': {
                    'skip_bay_assignment': False,
                    'skip_tech_assignment': False,
                    'skip_qc': False,
                    'full_qc': True,
                    'require_production_tracking': True,
                    'group_based_dispatch': True,
                },
            },
            'inspection': {
                'micro': {
                    'default_template': 'quick_36',
                    'optional': True,
                },
                'small': {
                    'default_template': 'quick_36',
                    'optional': False,
                },
                'medium': {
                    'default_template': 'comprehensive_360',
                    'optional': False,
                },
                'large': {
                    'default_template': 'comprehensive_360',
                    'optional': False,
                    'mandatory_photos': True,
                },
                'enterprise': {
                    'default_template': 'comprehensive_360',
                    'optional': False,
                    'mandatory_photos': True,
                    'require_video': True,
                },
            },
        }
        
        return workflows.get(workflow_type, {}).get(tier, {})
