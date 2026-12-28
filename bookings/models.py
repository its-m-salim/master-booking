from django.db import models
from django.conf import settings
from services.models import *



class Slot(models.Model):
    start_at = models.DateTimeField()
    master = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.master.username} - {self.start_at}"







class Booking(models.Model):

    STATUSES = [
        ('active', "Active"),
        ('done', 'Finished'),
        ('cancelled', 'Cancelled')
    ]

    client = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    slot = models.ForeignKey(Slot, on_delete=models.CASCADE)
    service = models.ForeignKey(Service, on_delete=models.PROTECT)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    status = models.CharField(choices=STATUSES, default='active')
    comment = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)


    def __str__(self):
        return f"{self.client.username} - {self.service.name} - {self.status}"