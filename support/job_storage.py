# from django.db import IntegrityError, transaction
# from .models import Job, make_job_fingerprint


# def save_jobs(jobs, source="chat"):
#     """Save jobs once. Returns (saved_or_existing_records, newly_created_records)."""
#     records = []
#     new_records = []

#     for item in jobs or []:
#         job = dict(item)
#         fingerprint = make_job_fingerprint(job)

#         defaults = {
#             "serpapi_job_id": str(job.get("job_id") or ""),
#             "title": str(job.get("title") or "Not specified")[:500],
#             "company": str(job.get("company") or "")[:300],
#             "location": str(job.get("location") or "")[:300],
#             "experience": str(job.get("experience") or "Not specified")[:150],
#             "posted_date": str(job.get("posted_date") or "")[:100],
#             "deadline": str(job.get("deadline") or "")[:100],
#             "deadline_status": str(job.get("deadline_status") or "")[:80],
#             "job_status": str(job.get("job_status") or "")[:100],
#             "description": str(job.get("description") or ""),
#             "apply_link": str(job.get("apply_link") or "")[:2000],
#             "apply_source": str(job.get("apply_source") or "")[:300],
#             "source_name": str(job.get("source") or "")[:300],
#             "raw_data": job,
#         }

#         try:
#             with transaction.atomic():
#                 record, created = Job.objects.get_or_create(
#                     fingerprint=fingerprint,
#                     defaults={**defaults, "collection_source": source},
#                 )
#             if not created and record.collection_source != source and record.collection_source != "both":
#                 record.collection_source = "both"
#                 record.save(update_fields=["collection_source", "updated_at"])
#             records.append(record)
#             if created:
#                 new_records.append(record)
#         except IntegrityError:
#             record = Job.objects.filter(fingerprint=fingerprint).first()
#             if record:
#                 records.append(record)

#     return records, new_records


# def serialize_job(job):
#     return {
#         "id": job.id,
#         "title": job.title,
#         "company": job.company,
#         "location": job.location,
#         "experience": job.experience or "Not specified",
#         "posted_date": job.posted_date or "Not specified",
#         "deadline": job.deadline or "Not specified",
#         "deadline_status": job.deadline_status,
#         "job_status": job.job_status,
#         "description": job.description,
#         "apply_link": job.apply_link,
#         "apply_source": job.apply_source,
#         "source": job.source_name,
#         "collection_source": job.collection_source,
#         "created_at": job.created_at.isoformat(),
#     }
