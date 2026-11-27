from django.conf import settings
from django.db import models
from django.urls import reverse


class StudentProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='profile',
    )
    student_id = models.CharField(max_length=30, unique=True)
    contact = models.CharField(max_length=120)

    def __str__(self):
        return f'{self.user.get_full_name() or self.user.username} ({self.student_id})'


class Item(models.Model):
    class ItemType(models.TextChoices):
        LOST = 'LOST', 'Lost'
        FOUND = 'FOUND', 'Found'

    class Status(models.TextChoices):
        OPEN = 'OPEN', 'Open'
        CLAIMED = 'CLAIMED', 'Claimed'

    class Category(models.TextChoices):
        ID_WALLET = 'ID_WALLET', 'ID / Wallet'
        ELECTRONICS = 'ELECTRONICS', 'Electronics'
        BOOKS_NOTES = 'BOOKS_NOTES', 'Books & Notes'
        KEYS = 'KEYS', 'Keys'
        BAGS = 'BAGS', 'Bags & Pouches'
        CLOTHING = 'CLOTHING', 'Clothing & Accessories'
        OTHER = 'OTHER', 'Other'

    posted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='posted_items',
    )
    item_type = models.CharField(max_length=10, choices=ItemType.choices, default=ItemType.LOST)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.OPEN)
    title = models.CharField(max_length=120)
    category = models.CharField(max_length=20, choices=Category.choices, default=Category.OTHER)
    location = models.CharField(max_length=120)
    date_occurred = models.DateField()
    description = models.TextField()
    image = models.ImageField(upload_to='items/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    @property
    def is_open(self):
        return self.status == self.Status.OPEN

    def get_absolute_url(self):
        return reverse('item_detail', kwargs={'pk': self.pk})

    def __str__(self):
        return f'[{self.get_item_type_display()}] {self.title}'


class ClaimRequest(models.Model):
    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Pending'
        APPROVED = 'APPROVED', 'Approved'
        REJECTED = 'REJECTED', 'Rejected'

    item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name='claims')
    claimant = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='claim_requests',
    )
    verification_answer = models.TextField()
    message = models.TextField(blank=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-submitted_at']
        constraints = [
            models.UniqueConstraint(fields=['item', 'claimant'], name='unique_claim_per_user_item'),
        ]

    def __str__(self):
        return f'{self.claimant.username} -> {self.item.title} ({self.status})'