from django.contrib.auth.models import User
from django.db import models
from django.utils import timezone
from django.utils import timezone
class Medicine(models.Model):
    name = models.CharField(max_length=100)
    company = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    quantity = models.IntegerField()
    image = models.ImageField(upload_to='medicine_images/', blank=True, null=True)

    def __str__(self):
        return self.name

class Cart(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    medicine = models.ForeignKey(Medicine, on_delete=models.CASCADE)
    quantity = models.IntegerField(default=1)

    def __str__(self):
        return f"{self.user.username} - {self.medicine.name}"






from django.contrib.auth.models import User

class Payment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)  
    items = models.TextField()
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_date = models.DateTimeField(default=timezone.now)
    method = models.CharField(max_length=20, default='QR')
    status = models.CharField(max_length=20, default='Paid')
    timestamp = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"Payment of ₹{self.total_amount} on {self.payment_date.strftime('%d-%m-%Y')}"
