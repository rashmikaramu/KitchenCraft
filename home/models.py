
from django.db import models
from django.conf import settings
from django.utils import timezone
from datetime import date
import uuid
import calendar

# PRODUCT MODEL
class Product(models.Model):
    name = models.CharField(max_length=100)
    image = models.ImageField(upload_to="products/")
    description = models.TextField()
    price = models.FloatField()
    stock = models.PositiveIntegerField(default=10)
    category = models.CharField(max_length=100, default="General")

    def __str__(self):
        return self.name


# ORDER MODEL
class Order(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Confirmed', 'Confirmed'),
        ('Processing', 'Processing'),
        ('Shipped', 'Shipped'),
        ('Delivered', 'Delivered'),
        ('Cancelled', 'Cancelled'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    customer_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=15)
    address = models.TextField()
    payment_method = models.CharField(max_length=50, blank=True, default="")
    city = models.CharField(max_length=100, default="")
    pincode = models.CharField(max_length=10, default="")
    total_amount = models.FloatField(default=0)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='Pending'
    )

    order_date = models.DateTimeField(auto_now_add=True)
    is_notified = models.BooleanField(default=False)

    def __str__(self):
        return f"Order {self.id} - {self.customer_name}"


# ORDER ITEM MODEL
class OrderItem(models.Model):
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='items'
    )

    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT
    )

    quantity = models.PositiveIntegerField(default=1)
    price = models.FloatField(default=0)

    def __str__(self):
        return f"{self.product.name} - {self.quantity}"


# WISHLIST MODEL
class Wishlist(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        username = self.user.username if self.user else "Deleted Customer"
        return f"{username} - {self.product.name}"


# CUSTOM REQUEST MODEL
class CustomRequest(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='custom_requests',
        null=True,
        blank=True
    )

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE
    )

    required_size = models.CharField(max_length=100)
    design_details = models.TextField()

    reference_image = models.ImageField(
        upload_to="custom_designs/",
        blank=True,
        null=True
    )

    quantity = models.PositiveIntegerField(default=1)
    status = models.CharField(max_length=20, default="Pending")
    request_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        username = self.user.username if self.user else "Deleted Customer"
        return f"Custom Request - {username}"


# PRODUCT REVIEW MODEL
class ProductReview(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='reviews'
    )

    rating = models.PositiveIntegerField(default=5)
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.product.name} - {self.rating}"


# PRODUCT CARE GUIDE MODEL
class ProductCareGuide(models.Model):

    product = models.OneToOneField(
        Product,
        on_delete=models.CASCADE,
        related_name='care_guide'
    )

    cleaning_tips = models.TextField()
    maintenance_tips = models.TextField()
    safety_instructions = models.TextField()
    storage_tips = models.TextField()

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Care Guide - {self.product.name}"
# PRODUCT 360 DEGREE VIEW MODEL
class Product360Image(models.Model):

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='product_360_images'
    )

    image = models.ImageField(
        upload_to='products/360/'
    )

    order = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"{self.product.name} - 360 View {self.order}"

class SparePartRequest(models.Model):

    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Approved', 'Approved'),
        ('Processing', 'Processing'),
        ('Completed', 'Completed'),
        ('Rejected', 'Rejected'),
    ]

    user = models.ForeignKey(
        'auth.User',
        on_delete=models.CASCADE
    )

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE
    )

    part_name = models.CharField(max_length=150)

    description = models.TextField()

    quantity = models.PositiveIntegerField(default=1)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='Pending'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.part_name} - {self.user.username}"
# DIGITAL WARRANTY CARD MODEL

def add_months(start_date, months):
    month = start_date.month - 1 + months
    year = start_date.year + month // 12
    month = month % 12 + 1

    day = min(
        start_date.day,
        calendar.monthrange(year, month)[1]
    )

    return date(year, month, day)


class DigitalWarranty(models.Model):

    warranty_id = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False
    )

    order_item = models.OneToOneField(
        OrderItem,
        on_delete=models.CASCADE,
        related_name='warranty'
    )

    purchase_date = models.DateField(
        default=timezone.localdate
    )

    warranty_months = models.PositiveIntegerField(
        default=12
    )

    expiry_date = models.DateField(
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def save(self, *args, **kwargs):
        self.expiry_date = add_months(
            self.purchase_date,
            self.warranty_months
        )
        super().save(*args, **kwargs)

    @property
    def warranty_status(self):
        if self.expiry_date and timezone.localdate() <= self.expiry_date:
            return "Active"
        return "Expired"

    def __str__(self):
        return f"Warranty - {self.order_item.product.name}"
# ORDER NOTIFICATION MODEL

class OrderNotification(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='order_notifications'
    )

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='notifications'
    )

    title = models.CharField(max_length=150)

    message = models.TextField()

    is_read = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} - {self.user.username}"
# RAW MATERIAL MODEL

class RawMaterial(models.Model):

    UNIT_CHOICES = [
        ('kg', 'Kilogram'),
        ('g', 'Gram'),
        ('litre', 'Litre'),
        ('metre', 'Metre'),
        ('piece', 'Piece'),
    ]

    name = models.CharField(max_length=100, unique=True)

    unit = models.CharField(
        max_length=20,
        choices=UNIT_CHOICES,
        default='kg'
    )

    available_quantity = models.DecimalField(
        max_digits=12,
        decimal_places=3,
        default=0
    )

    cost_per_unit = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name


# PRODUCT MATERIAL REQUIREMENT MODEL

class MaterialRequirement(models.Model):

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='material_requirements'
    )

    material = models.ForeignKey(
        RawMaterial,
        on_delete=models.PROTECT
    )

    quantity_per_product = models.DecimalField(
        max_digits=10,
        decimal_places=3
    )

    class Meta:
        unique_together = ('product', 'material')

    def __str__(self):
        return f"{self.product.name} - {self.material.name}"
# MANUFACTURING BATCH MODEL

class ManufacturingBatch(models.Model):

    STATUS_CHOICES = [
        ('In Progress', 'In Progress'),
        ('Completed', 'Completed'),
        ('On Hold', 'On Hold'),
    ]

    batch_number = models.CharField(
        max_length=50,
        unique=True
    )

    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name='manufacturing_batches'
    )

    production_quantity = models.PositiveIntegerField()

    production_date = models.DateField()

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='In Progress'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.batch_number


# QUALITY INSPECTION MODEL

class QualityInspection(models.Model):

    RESULT_CHOICES = [
        ('Passed', 'Passed'),
        ('Failed', 'Failed'),
        ('Needs Rework', 'Needs Rework'),
    ]

    batch = models.ForeignKey(
        ManufacturingBatch,
        on_delete=models.CASCADE,
        related_name='inspections'
    )

    inspected_quantity = models.PositiveIntegerField()

    defective_quantity = models.PositiveIntegerField(default=0)

    result = models.CharField(
        max_length=20,
        choices=RESULT_CHOICES,
        default='Passed'
    )

    remarks = models.TextField(blank=True)

    inspection_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.batch.batch_number} - {self.result}"

class ReturnReplacement(models.Model):

    REQUEST_CHOICES = [
        ('Return', 'Return'),
        ('Replacement', 'Replacement'),
    ]

    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Approved', 'Approved'),
        ('Rejected', 'Rejected'),
        ('Completed', 'Completed'),
    ]

    order = models.ForeignKey(Order, on_delete=models.CASCADE)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)

    request_type = models.CharField(max_length=20, choices=REQUEST_CHOICES)
    reason = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.product.name} - {self.request_type}"


# CUSTOMER SUPPORT CHAT MODEL

class SupportChat(models.Model):
    STATUS_CHOICES = [
        ('Open', 'Open'),
        ('Replied', 'Replied'),
        ('Closed', 'Closed'),
    ]

    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='support_chats'
    )
    subject = models.CharField(max_length=200)
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='Open'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.subject

    product = models.ForeignKey(
    Product,
    on_delete=models.SET_NULL,
    null=True,
    blank=True,
    related_name='support_chats'
)

class ChatMessage(models.Model):
    chat = models.ForeignKey(
        SupportChat,
        on_delete=models.CASCADE,
        related_name='messages'
    )
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )
    message = models.TextField()
    sent_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.sender} - {self.chat.subject}"
