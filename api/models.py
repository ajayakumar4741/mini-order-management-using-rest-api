from django.db import models
from django.contrib.auth.models import User
# Create your models here.

class UserModel(models.Model):
    username = models.ForeignKey(User, on_delete=models.CASCADE)
    email = models.EmailField(null=True,blank=True)
    password  = models.CharField(max_length=8)
    
    def __str__(self):
        return self.username
    
class Product(models.Model):
    product = models.CharField(max_length=255)
    price = models.FloatField(null=True,blank=True)
    stock = models.IntegerField(null=True,blank=True)
    
    def __str__(self):
        return f'{self.product} -> {self.price}'
    
class Order(models.Model):
    user = models.ForeignKey(User,on_delete=models.CASCADE,null=True,blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    total_price = models.DecimalField(max_digits=10,decimal_places=2)
    
    def __str__(self):
        return f'{self.id} - {self.user}'
    
class OrderItem(models.Model):
    order = models.ForeignKey(Order,on_delete=models.CASCADE, related_name='items')
    ordered_product = models.ForeignKey(Product,on_delete=models.CASCADE)
    quantity = models.IntegerField(default=1)
    
    def __str__(self):
        return f'{self.order} x {self.quantity}'
    
