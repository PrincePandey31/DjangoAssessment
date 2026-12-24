from django.db import models


class Entry(models.Model):
    source = models.CharField(max_length=20)
