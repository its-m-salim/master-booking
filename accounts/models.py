from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings
from django.core.validators import RegexValidator, MaxValueValidator
from django.core.validators import MinValueValidator



class User(AbstractUser):
    CHOICES = [
        ('client', 'Client'), 
        ('master', 'Master')
    ]

    role = models.CharField( max_length=6, choices = CHOICES, default='client')
    phone = models.CharField(max_length=13,unique=True,null=True,blank=True)






class MasterProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='master_profile')
    bio = models.TextField(blank=True, null = True)
    experience_years = models.PositiveSmallIntegerField(default=0,validators=[MaxValueValidator(60)], null = True)
    address = models.CharField(max_length=255, blank=True, null = True)








class Favorite(models.Model):
    client = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='favorites')
    master = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='favorited_by')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint (fields=['client', 'master'],name='unique_favorite')]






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