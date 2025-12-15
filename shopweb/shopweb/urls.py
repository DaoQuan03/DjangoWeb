# computer_shop/urls.py (hoặc shopweb/urls.py)
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import RedirectView

# Tùy chỉnh trang admin
admin.site.site_header = "🖥️ Quản trị Cửa hàng Máy tính"
admin.site.site_title = "Admin"
admin.site.index_title = "Bảng điều khiển"

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('products.urls')),
]

# Phục vụ media files trong development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)