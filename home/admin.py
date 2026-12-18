
from django.contrib import admin
from django.http import JsonResponse
from django.urls import path, reverse
from django.contrib.auth import get_user_model

from .models import (
    Product,
    Order,
    OrderItem,
    CustomRequest,
    OrderNotification
)
from .models import ProductCareGuide
from .models import Product360Image
from .models import SparePartRequest
from .models import DigitalWarranty
from .models import RawMaterial, MaterialRequirement
from .models import ManufacturingBatch, QualityInspection
from .models import Product, Order, ManufacturingBatch, QualityInspection
from .models import ReturnReplacement
from .models import SupportChat, ChatMessage

# ==================================
# CUSTOMER ADMIN
# ==================================

class CustomerAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'username',
        'email',
        'first_name',
        'last_name',
        'is_active'
    )

    search_fields = (
        'username',
        'email',
        'first_name',
        'last_name'
    )

    list_filter = ('is_active', 'is_staff')


User = get_user_model()

try:
    admin.site.unregister(User)
except admin.sites.NotRegistered:
    pass

admin.site.register(User, CustomerAdmin)


# ==================================
# PRODUCT ADMIN + BULK ORM
# ==================================

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'name',
        'image',
        'description',
        'price',
        'stock',
        'category'
    )

    search_fields = ('name', 'description')

    list_filter = ('category', 'price', 'stock')

    list_editable = ('price', 'stock')
    
    actions_on_top = True
    actions_on_bottom = True

    actions = [
        'increase_stock',
        'decrease_stock',
        'reset_stock'
    ]

    # BULK STOCK INCREASE
    @admin.action(description="Increase stock by 10")
    def increase_stock(self, request, queryset):

        for product in queryset:
            product.stock += 10

        Product.objects.bulk_update(
            queryset,
            ['stock']
        )

        self.message_user(
            request,
            "Stock increased by 10 for selected products."
        )

    # BULK STOCK DECREASE
    @admin.action(description="Decrease stock by 5")
    def decrease_stock(self, request, queryset):

        for product in queryset:
            product.stock = max(0, product.stock - 5)

        Product.objects.bulk_update(
            queryset,
            ['stock']
        )

        self.message_user(
            request,
            "Stock decreased by 5 for selected products."
        )

    # BULK STOCK RESET
    @admin.action(description="Reset stock to zero")
    def reset_stock(self, request, queryset):

        queryset.update(stock=0)

        self.message_user(
            request,
            "Selected product stocks reset to zero."
        )
           
# ==================================
# ORDER ITEMS INLINE
# ==================================

class OrderItemInline(admin.TabularInline):

    model = OrderItem

    extra = 0

    can_delete = False

    readonly_fields = (
        'product',
        'quantity',
        'price',
    )

    def has_add_permission(self, request, obj=None):
        return False


# ==================================
# CUSTOM REQUEST INLINE
# ==================================

class CustomRequestInline(admin.TabularInline):

    model = CustomRequest

    extra = 0

    can_delete = False

    fields = (
        'product',
        'required_size',
        'design_details',
        'reference_image',
        'quantity',
        'status',
        'request_date',
    )

    readonly_fields = fields

    def has_add_permission(self, request, obj=None):
        return False


# ==================================
# ORDER ADMIN
# ==================================


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'customer_name',
        'phone',
        'total_amount',
        'payment_method',
        'status',
        'order_date',
    )

    list_filter = ('status', 'order_date')

    search_fields = ('=id', 'customer_name', 'phone')

    ordering = ('-order_date',)

    list_per_page = 20

    inlines = [
        OrderItemInline,
        CustomRequestInline
    ]

    class Media:
        js = ('home/js/order_notifications.js',)

    def has_add_permission(self, request):
        return False

    def get_readonly_fields(self, request, obj=None):

        if obj:
            return [
                field.name
                for field in self.model._meta.fields
                if field.name != 'status'
            ]

        return []

    # AUTOMATIC WARRANTY GENERATION
    def save_model(self, request, obj, form, change):

        super().save_model(request, obj, form, change)

        if obj.status == 'Delivered':

            for item in obj.items.all():

                DigitalWarranty.objects.get_or_create(
                    order_item=item,
                    defaults={
                        'purchase_date': obj.order_date.date(),
                        'warranty_months': 12,
                    }
                )

    # ORDER NOTIFICATION URL
    def get_urls(self):

        urls = super().get_urls()

        custom_urls = [
            path(
                'order-notifications/',
                self.admin_site.admin_view(
                    self.order_notifications
                ),
                name='order_notifications'
            ),
        ]

        return custom_urls + urls

    # ORDER NOTIFICATIONS
    def order_notifications(self, request):

        new_orders = list(
            Order.objects.filter(
                is_notified=False
            ).order_by('order_date')[:10]
        )

        notifications = []

        for order in new_orders:

            notifications.append({
                'id': order.id,
                'customer_name': order.customer_name,
                'status': order.status,
                'total_amount': order.total_amount,
                'url': reverse(
                    'admin:home_order_change',
                    args=[order.id]
                )
            })

        order_ids = [
            order.id for order in new_orders
        ]

        if order_ids:

            Order.objects.filter(
                id__in=order_ids,
                is_notified=False
            ).update(is_notified=True)

        return JsonResponse({
            'notifications': notifications
        })
@admin.register(ProductCareGuide)
class ProductCareGuideAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'product',
        'updated_at'
    )

    search_fields = (
        'product__name',
        'cleaning_tips',
        'maintenance_tips'
    )

    list_filter = ('updated_at',)

    fields = (
        'product',
        'cleaning_tips',
        'maintenance_tips',
        'safety_instructions',
        'storage_tips'
    )
@admin.register(Product360Image)
class Product360ImageAdmin(admin.ModelAdmin):
    list_display = ('id', 'product', 'order')
    list_filter = ('product',)
    search_fields = ('product__name',)
    ordering = ('product', 'order')

@admin.register(SparePartRequest)
class SparePartRequestAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'user',
        'product',
        'part_name',
        'quantity',
        'status',
        'created_at',
    )

    list_filter = ('status', 'created_at')

    search_fields = (
        'user__username',
        'product__name',
        'part_name',
    )

    list_editable = ('status',)

    ordering = ('-created_at',)
# DIGITAL WARRANTY ADMIN

@admin.register(DigitalWarranty)
class DigitalWarrantyAdmin(admin.ModelAdmin):

    list_display = (
        'warranty_id',
        'order_item',
        'purchase_date',
        'warranty_months',
        'expiry_date',
        'warranty_status',
    )

    search_fields = (
        'warranty_id',
        'order_item__product__name',
        'order_item__order__customer_name',
    )

    list_filter = (
        'purchase_date',
        'warranty_months',
    )

    readonly_fields = (
        'warranty_id',
        'expiry_date',
        'created_at',
    )
@admin.register(OrderNotification)
class OrderNotificationAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'user',
        'title',
        'order',
        'is_read',
        'created_at',
    )

    list_filter = ('is_read', 'created_at')

    search_fields = (
        'user__username',
        'title',
        'message',
    )

    readonly_fields = ('created_at',)
# RAW MATERIAL ADMIN

@admin.register(RawMaterial)
class RawMaterialAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'name',
        'unit',
        'available_quantity',
        'cost_per_unit',
        'updated_at',
    )

    search_fields = ('name',)
    list_filter = ('unit',)


# MATERIAL REQUIREMENT ADMIN

@admin.register(MaterialRequirement)
class MaterialRequirementAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'product',
        'material',
        'quantity_per_product',
    )

    search_fields = (
        'product__name',
        'material__name',
    )

    list_filter = ('material',)
# MANUFACTURING BATCH ADMIN

@admin.register(ManufacturingBatch)
class ManufacturingBatchAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'batch_number',
        'product',
        'production_quantity',
        'production_date',
        'status',
    )

    search_fields = (
        'batch_number',
        'product__name',
    )

    list_filter = (
        'status',
        'production_date',
    )


# QUALITY INSPECTION ADMIN

@admin.register(QualityInspection)
class QualityInspectionAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'batch',
        'inspected_quantity',
        'defective_quantity',
        'result',
        'inspection_date',
    )

    search_fields = (
        'batch__batch_number',
        'batch__product__name',
    )

    list_filter = (
        'result',
        'inspection_date',
    )

@admin.register(SupportChat)
class SupportChatAdmin(admin.ModelAdmin):
    list_display = ('id', 'customer', 'subject', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('customer__username', 'subject')
    list_editable = ('status',)


@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ('id', 'chat', 'sender', 'sent_at')
    search_fields = ('message', 'sender__username')
    list_filter = ('sent_at',)
