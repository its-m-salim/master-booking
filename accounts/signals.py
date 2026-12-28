from django.dispatch import receiver
from django.db.models.signals import post_save
from .models import MasterProfile, User






@receiver(post_save, sender=User)
def create_master_profile(instance, created, **kwargs):
    if created:

        if instance.role == "master":
            MasterProfile.create(
                user = instance
            )
            print(f"Master profile created")
        





