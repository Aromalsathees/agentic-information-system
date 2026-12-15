import hashlib
import json
from django.db import models

class Conversation(models.Model):

    user = models.ForeignKey(User, ondelete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    
class Message(models.Model):

    ROLE_CHOICES = [
        ("user", "User"),
        ('agent', 'Agent')
    ]

    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE)
    role = models.charField(max_length=20, choices=ROLE_CHOICES)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)



class Job(models.Model):
    SOURCE_CHOICES = [
        ("chat", "Website Chat"),
        ("n8n", "n8n Scheduled Search"),
        ("both", "Chat and n8n"),
    ]

    fingerprint = models.CharField(max_length=64, unique=True, db_index=True)
    serpapi_job_id = models.CharField(max_length=255, blank=True, db_index=True)
    title = models.CharField(max_length=500)
    company = models.CharField(max_length=300, blank=True)
    location = models.CharField(max_length=300, blank=True)
    experience = models.CharField(max_length=150, blank=True)
    posted_date = models.CharField(max_length=100, blank=True)
    deadline = models.CharField(max_length=100, blank=True)
    deadline_status = models.CharField(max_length=80, blank=True)
    job_status = models.CharField(max_length=100, blank=True)
    description = models.TextField(blank=True)
    apply_link = models.URLField(max_length=2000, blank=True)
    apply_source = models.CharField(max_length=300, blank=True)
    source_name = models.CharField(max_length=300, blank=True)
    collection_source = models.CharField(max_length=20, choices=SOURCE_CHOICES, default="chat")
    raw_data = models.JSONField(default=dict, blank=True)
    telegram_notified = models.BooleanField(default=False)
    whatsapp_notified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["company", "title"]),
            models.Index(fields=["location", "created_at"]),
        ]

    def __str__(self):
        return f"{self.title} - {self.company}"


def make_job_fingerprint(job):
    stable_id = str(job.get("job_id") or job.get("job_id_from_provider") or "").strip()
    if stable_id:
        raw = "serpapi:" + stable_id
    else:
        raw = "|".join([
            str(job.get("title", "")).strip().lower(),
            str(job.get("company", "")).strip().lower(),
            str(job.get("location", "")).strip().lower(),
            str(job.get("apply_link", "")).strip().lower(),
        ])
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()
