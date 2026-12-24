from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Entry


@receiver(post_save, sender=Entry)
def record_receiver_write(sender, instance, created, using, **kwargs):
    # Only the caller's insert should trigger a second insert.
    if created and instance.source == "caller":
        Entry.objects.using(using).create(source="receiver")
