# products/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.contrib.auth.models import User
from .models import Product, Category, Advertisement, CompanyInfo, Cart, UserProfile, PaymentQR

def login_view(request):
    # Nếu đã đăng nhập
    if request.user.is_authenticated:
        # Nếu là admin/staff thì chuyển đến trang admin
        if request.user.is_staff or request.user.is_superuser:
            return redirect('/admin/')
        # Nếu là user thường thì chuyển đến trang chủ
        return redirect('index')
    
    if request.method == 'POST':
        action = request.POST.get('action')
        
        # Xử lý đăng nhập
        if action == 'login':
            username = request.POST.get('username')
            password = request.POST.get('password')
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                
                # Kiểm tra nếu là admin/staff
                if user.is_staff or user.is_superuser:
                    messages.success(request, f'Chào mừng Admin {username}!')
                    return redirect('/admin/')
                else:
                    messages.success(request, f'Chào mừng {username}!')
                    return redirect('index')
            else:
                messages.error(request, 'Tên đăng nhập hoặc mật khẩu không đúng!')
        
        # Xử lý đăng ký
        elif action == 'register':
            username = request.POST.get('reg_username')
            email = request.POST.get('reg_email')
            password = request.POST.get('reg_password')
            confirm_password = request.POST.get('reg_confirm_password')
            
            # Kiểm tra mật khẩu khớp
            if password != confirm_password:
                messages.error(request, 'Mật khẩu xác nhận không khớp!')
                return render(request, 'products/login.html')
            
            # Kiểm tra username đã tồn tại
            if User.objects.filter(username=username).exists():
                messages.error(request, 'Tên đăng nhập đã tồn tại!')
                return render(request, 'products/login.html')
            
            # Kiểm tra email đã tồn tại
            if User.objects.filter(email=email).exists():
                messages.error(request, 'Email đã được sử dụng!')
                return render(request, 'products/login.html')
            
            # Tạo user mới
            try:
                user = User.objects.create_user(username=username, email=email, password=password)
                messages.success(request, 'Đăng ký thành công! Vui lòng đăng nhập.')
                return redirect('login')
            except Exception as e:
                messages.error(request, f'Có lỗi xảy ra: {str(e)}')
    
    return render(request, 'products/login.html')

@login_required
def logout_view(request):
    logout(request)
    messages.success(request, 'Đã đăng xuất thành công!')
    return redirect('login')

@login_required
def index(request):
    products = Product.objects.all()
    categories = Category.objects.all()
    featured_products = Product.objects.filter(is_featured=True)
    advertisement = Advertisement.objects.filter(is_active=True).first()
    company_info = CompanyInfo.objects.first()
    
    # Tìm kiếm
    search_query = request.GET.get('search', '')
    if search_query:
        products = products.filter(
            Q(name__icontains=search_query) | 
            Q(description__icontains=search_query) |
            Q(cpu__icontains=search_query)
        )
    
    # Lọc theo danh mục
    category_id = request.GET.get('category')
    if category_id:
        products = products.filter(category_id=category_id)
    
    # Lọc theo giá
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    if min_price:
        products = products.filter(price__gte=min_price)
    if max_price:
        products = products.filter(price__lte=max_price)
    
    # Đếm số lượng sản phẩm trong giỏ hàng
    cart_count = Cart.objects.filter(user=request.user).count()
    
    context = {
        'products': products,
        'categories': categories,
        'featured_products': featured_products,
        'advertisement': advertisement,
        'company_info': company_info,
        'search_query': search_query,
        'cart_count': cart_count,
    }
    return render(request, 'products/index.html', context)

@login_required
def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    images = product.images.all()
    
    # Nếu không có ảnh nào, tạo list rỗng
    if not images:
        images = []
    
    context = {
        'product': product,
        'images': images,
    }
    return render(request, 'products/product_detail.html', context)

@login_required
def add_to_cart(request, pk):
    product = get_object_or_404(Product, pk=pk)
    cart_item, created = Cart.objects.get_or_create(
        user=request.user, 
        product=product,
        defaults={'quantity': 1}
    )
    
    if not created:
        cart_item.quantity += 1
        cart_item.save()
    
    messages.success(request, f'Đã thêm {product.name} vào giỏ hàng!')
    return redirect('product_detail', pk=pk)

@login_required
def cart_view(request):
    cart_items = Cart.objects.filter(user=request.user)
    total = sum(item.get_total() for item in cart_items)
    
    context = {
        'cart_items': cart_items,
        'total': total,
    }
    return render(request, 'products/cart.html', context)

@login_required
def remove_from_cart(request, pk):
    cart_item = get_object_or_404(Cart, pk=pk, user=request.user)
    product_name = cart_item.product.name
    cart_item.delete()
    messages.success(request, f'Đã xóa {product_name} khỏi giỏ hàng!')
    return redirect('cart')

@login_required
def checkout(request, pk):
    product = get_object_or_404(Product, pk=pk)
    payment_qr = PaymentQR.objects.first()
    
    if request.method == 'POST':
        password = request.POST.get('password')
        user = authenticate(username=request.user.username, password=password)
        
        if user is not None:
            # Xóa sản phẩm khỏi giỏ hàng nếu có
            Cart.objects.filter(user=request.user, product=product).delete()
            messages.success(request, 'Thanh toán thành công! Cảm ơn bạn đã mua hàng.')
            return redirect('index')
        else:
            messages.error(request, 'Mật khẩu không đúng!')
    
    context = {
        'product': product,
        'payment_qr': payment_qr,
    }
    return render(request, 'products/checkout.html', context)

@login_required
def profile_edit(request):
    # Lấy hoặc tạo profile
    try:
        profile = request.user.userprofile
    except UserProfile.DoesNotExist:
        profile = UserProfile.objects.create(user=request.user)
    
    if request.method == 'POST':
        password = request.POST.get('password')
        user = authenticate(username=request.user.username, password=password)
        
        if user is not None:
            new_username = request.POST.get('username')
            new_email = request.POST.get('email')
            avatar = request.FILES.get('avatar')
            
            # Kiểm tra username mới có bị trùng không (trừ username hiện tại)
            if new_username != request.user.username:
                if User.objects.filter(username=new_username).exists():
                    messages.error(request, 'Tên đăng nhập đã tồn tại!')
                    return redirect('profile_edit')
            
            # Kiểm tra email mới có bị trùng không (trừ email hiện tại)
            if new_email != request.user.email:
                if User.objects.filter(email=new_email).exists():
                    messages.error(request, 'Email đã được sử dụng!')
                    return redirect('profile_edit')
            
            # Cập nhật thông tin user
            request.user.username = new_username
            request.user.email = new_email
            request.user.save()
            
            # Cập nhật avatar nếu có
            if avatar:
                profile.avatar = avatar
                profile.save()
                messages.success(request, 'Cập nhật thông tin và ảnh đại diện thành công!')
            else:
                messages.success(request, 'Cập nhật thông tin thành công!')
            
            # Đăng nhập lại với username mới
            login(request, request.user)
            return redirect('profile_edit')
        else:
            messages.error(request, 'Mật khẩu không đúng!')
    
    context = {
        'profile': profile,
    }
    return render(request, 'products/profile_edit.html', context)