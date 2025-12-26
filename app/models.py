from django.db import models

# Create your models here.
class Document(models.Model):
    # patient_name = models.CharField(max_length=255, blank=True)
    title = models.CharField(max_length=255, blank=True)
    collection_name = models.CharField(max_length=255, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title or self.collection_name