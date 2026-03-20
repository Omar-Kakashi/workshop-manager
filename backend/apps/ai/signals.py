"""AI App Signals."""
from django.db.models.signals import post_save
from django.dispatch import receiver
from apps.ai.models import AIInsight


@receiver(post_save, sender=AIInsight)
def insight_created(sender, instance, created, **kwargs):
    """
    Handle AI insight creation.
    Could trigger notifications here.
    """
    if created and instance.severity == 'critical':
        # TODO: Send notification to managers
        pass
