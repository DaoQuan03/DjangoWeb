# products/models.py
from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

class Category(models.Model):
    name = models.CharField(max_length=200, verbose_name="Tên danh mục")
    description = models.TextField(blank=True, verbose_name="Mô tả")
    
    class Meta:
        verbose_name = "Danh mục"
        verbose_name_plural = "Danh mục"
    
    def __str__(self):
        return self.name

class Product(models.Model):
    name = models.CharField(max_length=200, verbose_name="Tên sản phẩm")
    price = models.DecimalField(max_digits=10, decimal_places=0, verbose_name="Giá")
    category = models.ForeignKey(Category, on_delete=models.CASCADE, verbose_name="Danh mục")
    cpu = models.CharField(max_length=100, verbose_name="CPU")
    ram = models.CharField(max_length=50, verbose_name="RAM")
    storage = models.CharField(max_length=50, verbose_name="Bộ nhớ trong")
    description = models.TextField(verbose_name="Mô tả")
    is_featured = models.BooleanField(default=False, verbose_name="Sản phẩm nổi bật")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Ngày tạo")
    
    class Meta:
        verbose_name = "Sản phẩm"
        verbose_name_plural = "Sản phẩm"
        ordering = ['-created_at']
    
    def __str__(self):
        return self.name

class ProductImage(models.Model):
    product = models.ForeignKey(Product, related_name='images', on_delete=models.CASCADE, verbose_name="Sản phẩm")
    image = models.ImageField(upload_to='products/', verbose_name="Hình ảnh")
    is_primary = models.BooleanField(default=False, verbose_name="Ảnh chính")
    
    class Meta:
        verbose_name = "Hình ảnh sản phẩm"
        verbose_name_plural = "Hình ảnh sản phẩm"
    
    def __str__(self):
        return f"{self.product.name} - Image"

class Advertisement(models.Model):
    title = models.CharField(max_length=200, verbose_name="Tiêu đề")
    image = models.ImageField(upload_to='ads/', verbose_name="Hình ảnh")
    link = models.URLField(verbose_name="Đường dẫn")
    is_active = models.BooleanField(default=True, verbose_name="Kích hoạt")
    
    class Meta:
        verbose_name = "Quảng cáo"
        verbose_name_plural = "Quảng cáo"
    
    def __str__(self):
        return self.title

class CompanyInfo(models.Model):
    name = models.CharField(max_length=200, verbose_name="Tên công ty")
    logo = models.ImageField(upload_to='company/', verbose_name="Logo")
    address = models.TextField(verbose_name="Địa chỉ")
    phone = models.CharField(max_length=20, verbose_name="Số điện thoại")
    facebook_url = models.URLField(verbose_name="Facebook URL")
    instagram_url = models.URLField(verbose_name="Instagram URL")
    google_maps_embed = models.TextField(verbose_name="Mã nhúng Google Maps")
    
    class Meta:
        verbose_name = "Thông tin công ty"
        verbose_name_plural = "Thông tin công ty"
    
    def __str__(self):
        return self.name

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, verbose_name="Người dùng")
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True, verbose_name="Ảnh đại diện")
    
    class Meta:
        verbose_name = "Hồ sơ người dùng"
        verbose_name_plural = "Hồ sơ người dùng"
    
    def __str__(self):
        return self.user.username

# Tự động tạo UserProfile khi tạo User mới
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    instance.userprofile.save()

class Cart(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Người dùng")
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name="Sản phẩm")
    quantity = models.IntegerField(default=1, verbose_name="Số lượng")
    added_at = models.DateTimeField(auto_now_add=True, verbose_name="Ngày thêm")
    
    class Meta:
        verbose_name = "Giỏ hàng"
        verbose_name_plural = "Giỏ hàng"
        unique_together = ('user', 'product')
    
    def __str__(self):
        return f"{self.user.username} - {self.product.name}"
    
    def get_total(self):
        return self.product.price * self.quantity

class PaymentQR(models.Model):
    qr_image = models.ImageField(upload_to='payment/', verbose_name="Mã QR")
    bank_name = models.CharField(max_length=100, verbose_name="Tên ngân hàng")
    account_number = models.CharField(max_length=50, verbose_name="Số tài khoản")
    account_name = models.CharField(max_length=100, verbose_name="Tên chủ tài khoản")
    
    class Meta:
        verbose_name = "Mã QR thanh toán"
        verbose_name_plural = "Mã QR thanh toán"
    
    def __str__(self):
        return f"QR - {self.bank_name}"