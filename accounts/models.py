from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        CLIENT = "CLIENT", "Client"
        AGENT = "AGENT", "Agent de terrain"
        ADMIN = "ADMIN", "Administrateur"

    role = models.CharField(max_length=10, choices=Role.choices, default=Role.CLIENT)
    phone = models.CharField(max_length=20, unique=True)
    region = models.CharField(max_length=100, blank=True)
    address = models.TextField(blank=True)
    birth_date = models.DateField(null=True, blank=True)
    is_online = models.BooleanField(default=False)

    REQUIRED_FIELDS = ["phone"]

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.get_role_display()})"
