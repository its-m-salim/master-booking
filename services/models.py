from django.db import models
from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator




# Create your models here.
class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    def str(self):
        return self.name






class Service(models.Model):
    master = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='services',)
    category = models.ForeignKey(Category,on_delete=models.PROTECT,related_name='services',)
    name = models.CharField(max_length=100)
    price = models.DecimalField( max_digits=8, decimal_places=2, validators=[MinValueValidator(0)],)
    duration_minutes = models.PositiveSmallIntegerField(validators=[MinValueValidator(5)],)
    description = models.TextField(blank=True)

    def str(self):
        return self.name