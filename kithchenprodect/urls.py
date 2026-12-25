"""
URL configuration for kithchenprodect project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.urls import path
from home import views
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth import views as auth_views

urlpatterns = [
    # ADMIN
    path('admin/', admin.site.urls),
    path('settings/', views.settings_page, name='settings'),

    # MAIN PAGES
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('product/', views.product, name='product'),
    path('gallery/', views.gallery, name='gallery'),
    path('image-search/', views.image_search, name='image_search'),
    # PRODUCT DETAILS
    path('product-details/<int:id>/', views.product_details, name='product_details'),

    # CART
    path('add-to-cart/<int:id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/', views.cart, name='cart'),
    path('update-cart/<int:id>/', views.update_cart, name='update_cart'),
    path('remove-cart/<int:id>/', views.remove_from_cart, name='remove_cart'),

    # WISHLIST
    path('add-wishlist/<int:id>/', views.add_wishlist, name='add_wishlist'),
    path('wishlist/', views.wishlist, name='wishlist'),
    path('remove-wishlist/<int:id>/', views.remove_wishlist, name='remove_wishlist'),

    # CHECKOUT AND ORDER
    path('checkout/', views.checkout, name='checkout'),
    path('place-order/', views.place_order, name='place_order'),

    # USER ACCOUNT
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),

    # ORDER HISTORY AND TRACKING
    path('my-orders/', views.my_orders, name='my_orders'),
    path('order-details/<int:id>/', views.order_details, name='order_details'),
    path('order-tracking/<int:id>/', views.order_tracking, name='order_tracking'),

    path('add-review/<int:id>/', views.add_review, name='add_review'),
    path('custom-request/<int:id>/', views.custom_request, name='custom_request'),

    path('cancel-order/<int:id>/', views.cancel_order, name='cancel_order'),
    path('spare-parts-request/<int:id>/', views.spare_parts_request, name='spare_parts_request'),
    path('my-warranties/', views.my_warranties, name='my_warranties'),

    path('notifications/', views.order_notifications_api, name='order_notifications_api'),
    path('notifications/mark-read/', views.mark_order_notifications_read, name='mark_order_notifications_read'),
    path('return-replacement/<int:item_id>/', views.return_replacement, name='return_replacement'),

    path('support-chat/', views.support_chat, name='support_chat'),
    path('send-message/<int:chat_id>/', views.send_message, name='send_message'),
    path(
    'password_change/',
    auth_views.PasswordChangeView.as_view(
        template_name='home/password_change.html',
        success_url='/password_change/done/'
    ),
    name='password_change'
),

path(
    'password_change/done/',
    auth_views.PasswordChangeDoneView.as_view(
        template_name='home/password_change_done.html'
    ),
    name='password_change_done'
),
]


if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )
