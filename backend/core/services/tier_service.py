"""
Tier Service - Workshop Tier Detection and Management

Automatically detects and updates workshop tier based on resource counts.
Handles tier changes and feature enablement.
"""
from django.utils import timezone
from apps.tenants.models import WorkshopProfile
from apps.users.models import User
from apps.operations.models import Bay


class TierService:
    """Service for managing workshop tiers and tier-based features."""
    
    @staticmethod
    def detect_and_update_tier(tenant):
        """
        Detect and update workshop tier based on current resource counts.
        
        Args:
            tenant: Tenant instance
            
        Returns:
            WorkshopProfile instance with updated tier
        """
        # Get or create workshop profile
        profile, created = WorkshopProfile.objects.get_or_create(
            tenant=tenant,
            defaults={
                'workshop_tier': 'small',
                'organization_type': 'simple',
            }
        )
        
        # Count active technicians
        tech_count = User.objects.filter(
            role__name='Technician',
            is_active=True
        ).count()
        
        # Count active service advisors
        advisor_count = User.objects.filter(
            role__name='Service Advisor',
            is_active=True
        ).count()
        
        # Count active bays
        bay_count = Bay.objects.filter(
            is_active=True
        ).count()
        
        # Update counts
        profile.technician_count = tech_count
        profile.advisor_count = advisor_count
        profile.bay_count = bay_count
        
        # Recalculate tier if not overridden
        if not profile.tier_override:
            old_tier = profile.workshop_tier
            new_tier = profile.recalculate_tier()
            
            if old_tier != new_tier:
                profile.workshop_tier = new_tier
                # Trigger tier change handling
                TierService.handle_tier_change(profile, old_tier, new_tier)
        
        profile.save()
        return profile
    
    @staticmethod
    def handle_tier_change(profile, old_tier, new_tier):
        """
        Handle tier upgrade or downgrade.
        
        Args:
            profile: WorkshopProfile instance
            old_tier: Previous tier
            new_tier: New tier
        """
        tier_order = ['micro', 'small', 'medium', 'large', 'enterprise']
        old_index = tier_order.index(old_tier)
        new_index = tier_order.index(new_tier)
        
        if new_index > old_index:
            # Upgrade - enable new features
            TierService.send_upgrade_notification(profile, new_tier)
            TierService.enable_tier_features(profile, new_tier)
        else:
            # Downgrade - warn about features that may be disabled
            TierService.send_downgrade_warning(profile, new_tier)
    
    @staticmethod
    def send_upgrade_notification(profile, new_tier):
        """
        Send notification about tier upgrade.
        
        Args:
            profile: WorkshopProfile instance
            new_tier: New tier name
        """
        # TODO: Implement notification sending
        # This will be implemented in Phase 6 (Notifications module)
        pass
    
    @staticmethod
    def send_downgrade_warning(profile, new_tier):
        """
        Send warning about tier downgrade.
        
        Args:
            profile: WorkshopProfile instance
            new_tier: New tier name
        """
        # TODO: Implement notification sending
        pass
    
    @staticmethod
    def enable_tier_features(profile, tier):
        """
        Enable features appropriate for the tier.
        
        Args:
            profile: WorkshopProfile instance
            tier: Tier name
        """
        feature_map = {
            'micro': {
                'enable_qc_workflow': False,
                'enable_gantt': False,
                'uses_production_objectives': False,
            },
            'small': {
                'enable_qc_workflow': True,
                'enable_gantt': False,
                'uses_production_objectives': False,
            },
            'medium': {
                'enable_qc_workflow': True,
                'enable_gantt': True,
                'uses_production_objectives': False,
            },
            'large': {
                'enable_qc_workflow': True,
                'enable_gantt': True,
                'uses_production_objectives': True,
                'uses_group_leaders': True,
            },
            'enterprise': {
                'enable_qc_workflow': True,
                'enable_gantt': True,
                'uses_production_objectives': True,
                'uses_group_leaders': True,
            },
        }
        
        features = feature_map.get(tier, {})
        for key, value in features.items():
            setattr(profile, key, value)
        
        profile.save()
    
    @staticmethod
    def get_tier_info(tier):
        """
        Get information about a specific tier.
        
        Args:
            tier: Tier name
            
        Returns:
            dict with tier information
        """
        tier_info = {
            'micro': {
                'name': 'Micro',
                'description': '1-2 technicians, owner-operator',
                'min_techs': 1,
                'max_techs': 2,
                'features': {
                    'role_based_access': False,
                    'technician_assignment': False,
                    'bay_management': False,
                    'qc_workflow': False,
                    'gantt_dashboard': False,
                    'production_objectives': False,
                    'groups': False,
                },
            },
            'small': {
                'name': 'Small',
                'description': '3-5 technicians, family workshop',
                'min_techs': 3,
                'max_techs': 5,
                'features': {
                    'role_based_access': True,
                    'technician_assignment': True,
                    'bay_management': 'basic',
                    'qc_workflow': 'simple',
                    'gantt_dashboard': False,
                    'production_objectives': False,
                    'groups': False,
                },
            },
            'medium': {
                'name': 'Medium',
                'description': '6-10 technicians, established independent',
                'min_techs': 6,
                'max_techs': 10,
                'features': {
                    'role_based_access': True,
                    'technician_assignment': True,
                    'bay_management': True,
                    'qc_workflow': True,
                    'gantt_dashboard': True,
                    'production_objectives': 'optional',
                    'groups': False,
                },
            },
            'large': {
                'name': 'Large',
                'description': '11-20 technicians, multi-service center',
                'min_techs': 11,
                'max_techs': 20,
                'features': {
                    'role_based_access': True,
                    'technician_assignment': True,
                    'bay_management': True,
                    'qc_workflow': True,
                    'gantt_dashboard': True,
                    'production_objectives': True,
                    'groups': True,
                },
            },
            'enterprise': {
                'name': 'Enterprise',
                'description': '20+ technicians, multi-location',
                'min_techs': 20,
                'max_techs': None,
                'features': {
                    'role_based_access': True,
                    'technician_assignment': True,
                    'bay_management': True,
                    'qc_workflow': True,
                    'gantt_dashboard': True,
                    'production_objectives': True,
                    'groups': True,
                    'super_groups': True,
                    'multi_location': True,
                },
            },
        }
        
        return tier_info.get(tier, {})
