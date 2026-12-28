from django.dispatch import receiver
from .models import Category
from django.db.models.signals import pre_save



@receiver(pre_save, sender=Category)
def capitalize_category(sender, instance, **kwargs):
    instance.name = instance.name.capitalize()