from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('register/customer/', views.customer_register, name='customer_register'),
    path('register/farmer/', views.farmer_register, name='farmer_register'),
    path('login/', auth_views.LoginView.as_view(template_name='store/login.html'), name='login'),
    path('login-success/', views.login_success, name='login_success'),
    path('logout/', views.logout_view, name='logout'),
    path('farmer/dashboard/', views.farmer_dashboard, name='farmer_dashboard'),
    path('farmer/product/add/', views.add_product, name='add_product'),
    path('cart/', views.cart_detail, name='cart_detail'),
    path('cart/add/<int:product_id>/', views.cart_add, name='cart_add'),
    path('cart/remove/<int:product_id>/', views.cart_remove, name='cart_remove'),
    path('checkout/', views.checkout, name='checkout'),
    path('orders/', views.order_history, name='order_history'),
    path('order-item/<int:item_id>/status/<str:status>/', views.update_order_item_status, name='update_order_item_status'),
]
