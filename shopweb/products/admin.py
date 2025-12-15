# products/admin.py
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from .models import Category, Product, ProductImage, Advertisement, CompanyInfo, UserProfile, Cart, PaymentQR

# ==================================
# QUẢN LÝ NGƯỜI DÙNG
# ==================================
class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'Hồ sơ người dùng'
    fk_name = 'user'

class CustomUserAdmin(BaseUserAdmin):
    inlines = (UserProfileInline,)
    list_display = ['username', 'email', 'first_name', 'last_name', 'is_staff', 'is_active', 'date_joined']
    list_filter = ['is_staff', 'is_superuser', 'is_active', 'date_joined']
    search_fields = ['username', 'email', 'first_name', 'last_name']
    ordering = ['-date_joined']
    
    fieldsets = (
        ('Thông tin đăng nhập', {
            'fields': ('username', 'password')
        }),
        ('Thông tin cá nhân', {
            'fields': ('first_name', 'last_name', 'email')
        }),
        ('Quyền hạn', {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')
        }),
        ('Thời gian', {
            'fields': ('last_login', 'date_joined')
        }),
    )

# Gỡ đăng ký User mặc định và đăng ký lại với custom admin
admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)

# ==================================
# QUẢN LÝ DANH MỤC
# ==================================
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'description', 'product_count']
    search_fields = ['name', 'description']
    list_per_page = 20
    
    def product_count(self, obj):
        return obj.product_set.count()
    product_count.short_description = 'Số sản phẩm'
    
    # Cho phép thêm/sửa/xóa
    def has_add_permission(self, request):
        return True
    
    def has_change_permission(self, request, obj=None):
        return True
    
    def has_delete_permission(self, request, obj=None):
        return True

# ==================================
# QUẢN LÝ SẢN PHẨM
# ==================================
class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 3
    fields = ['image', 'is_primary']
    verbose_name = 'Hình ảnh'
    verbose_name_plural = 'Hình ảnh sản phẩm'

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'price', 'category', 'cpu', 'ram', 'storage', 'is_featured', 'image_count', 'created_at']
    list_filter = ['category', 'is_featured', 'created_at']
    search_fields = ['name', 'description', 'cpu', 'ram']
    inlines = [ProductImageInline]
    list_per_page = 20
    list_editable = ['is_featured', 'price']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Thông tin cơ bản', {
            'fields': ('name', 'category', 'price', 'is_featured')
        }),
        ('Thông số kỹ thuật', {
            'fields': ('cpu', 'ram', 'storage')
        }),
        ('Mô tả', {
            'fields': ('description',)
        }),
    )
    
    def image_count(self, obj):
        return obj.images.count()
    image_count.short_description = 'Số ảnh'
    
    # Cho phép thêm/sửa/xóa
    def has_add_permission(self, request):
        return True
    
    def has_change_permission(self, request, obj=None):
        return True
    
    def has_delete_permission(self, request, obj=None):
        return True
    
    # Action để đánh dấu sản phẩm nổi bật
    actions = ['mark_as_featured', 'unmark_as_featured', 'delete_selected']
    
    def mark_as_featured(self, request, queryset):
        updated = queryset.update(is_featured=True)
        self.message_user(request, f'{updated} sản phẩm đã được đánh dấu nổi bật.')
    mark_as_featured.short_description = 'Đánh dấu là sản phẩm nổi bật'
    
    def unmark_as_featured(self, request, queryset):
        updated = queryset.update(is_featured=False)
        self.message_user(request, f'{updated} sản phẩm đã bỏ đánh dấu nổi bật.')
    unmark_as_featured.short_description = 'Bỏ đánh dấu sản phẩm nổi bật'

# ==================================
# QUẢN LÝ HÌNH ẢNH SẢN PHẨM
# ==================================
@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):
    list_display = ['product', 'image', 'is_primary']
    list_filter = ['is_primary', 'product']
    search_fields = ['product__name']
    list_editable = ['is_primary']

# ==================================
# QUẢN LÝ QUẢNG CÁO
# ==================================
@admin.register(Advertisement)
class AdvertisementAdmin(admin.ModelAdmin):
    list_display = ['title', 'link', 'is_active']
    list_filter = ['is_active']
    list_editable = ['is_active']
    search_fields = ['title']
    
    actions = ['activate_ads', 'deactivate_ads']
    
    def activate_ads(self, request, queryset):
        updated = queryset.update(is_active=True)
        self.message_user(request, f'{updated} quảng cáo đã được kích hoạt.')
    activate_ads.short_description = 'Kích hoạt quảng cáo'
    
    def deactivate_ads(self, request, queryset):
        updated = queryset.update(is_active=False)
        self.message_user(request, f'{updated} quảng cáo đã được vô hiệu hóa.')
    deactivate_ads.short_description = 'Vô hiệu hóa quảng cáo'

# ==================================
# QUẢN LÝ THÔNG TIN CÔNG TY
# ==================================
@admin.register(CompanyInfo)
class CompanyInfoAdmin(admin.ModelAdmin):
    list_display = ['name', 'phone', 'address']
    fieldsets = (
        ('Thông tin cơ bản', {
            'fields': ('name', 'logo', 'address', 'phone')
        }),
        ('Mạng xã hội', {
            'fields': ('facebook_url', 'instagram_url')
        }),
        ('Bản đồ', {
            'fields': ('google_maps_embed',)
        }),
    )

# ==================================
# QUẢN LÝ HỒ SƠ NGƯỜI DÙNG
# ==================================
@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'user_email', 'user_date_joined', 'avatar']
    search_fields = ['user__username', 'user__email']
    list_filter = ['user__date_joined', 'user__is_active']
    
    def user_email(self, obj):
        return obj.user.email
    user_email.short_description = 'Email'
    
    def user_date_joined(self, obj):
        return obj.user.date_joined
    user_date_joined.short_description = 'Ngày tham gia'

# ==================================
# QUẢN LÝ GIỎ HÀNG
# ==================================
@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ['user', 'product', 'quantity', 'get_total', 'added_at']
    list_filter = ['added_at', 'user']
    search_fields = ['user__username', 'product__name']
    date_hierarchy = 'added_at'
    readonly_fields = ['added_at']
    
    def get_total(self, obj):
        return f"{obj.get_total():,.0f}đ"
    get_total.short_description = 'Tổng tiền'

# ==================================
# QUẢN LÝ MÃ QR THANH TOÁN
# ==================================
@admin.register(PaymentQR)
class PaymentQRAdmin(admin.ModelAdmin):
    list_display = ['bank_name', 'account_number', 'account_name']
    fieldsets = (
        ('Thông tin ngân hàng', {
            'fields': ('bank_name', 'account_number', 'account_name')
        }),
        ('Mã QR', {
            'fields': ('qr_image',)
        }),
    )

# ==================================
# TỐI ƯU HÓA GIAO DIỆN ADMIN
# ==================================
# Tùy chỉnh tiêu đề trang admin
admin.site.site_header = "🖥️ Quản trị Cửa hàng Máy tính"
admin.site.site_title = "Admin - Cửa hàng máy tính"
admin.site.index_title = "Bảng điều khiển quản trị"

# Thêm mô tả cho từng section
admin.site.site_url = '/'  # Link về trang chủ website