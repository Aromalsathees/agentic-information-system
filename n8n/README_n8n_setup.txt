N8N DAILY JOB COLLECTION + TELEGRAM / WHATSAPP

1. Import n8n_daily_job_collection.json into n8n.
2. Open the "Daily Schedule" node and set your preferred daily time.
3. Open "Collect jobs from Django".
   - URL: https://YOUR-DOMAIN/api/n8n/collect-jobs/
   - Header Authorization: Bearer YOUR_N8N_API_TOKEN
   - Header Content-Type: application/json
   - Body JSON: {"query":"fresher IT jobs Kerala"}
4. Add a Telegram node after the HTTP Request:
   - Use Telegram Bot credentials.
   - Chat ID: your Telegram chat/group ID.
   - Message text expression:
     {{$json.new_jobs.map(j => `Job: ${j.title}\nCompany: ${j.company}\nLocation: ${j.location}\nExperience: ${j.experience}\nApply: ${j.apply_link}`).join('\n\n---\n\n')}}
   - Add an IF node before Telegram: new_jobs_count > 0.
5. To use WhatsApp Cloud API, add an HTTP Request node:
   - Method: POST
   - URL: https://graph.facebook.com/vXX.X/YOUR_PHONE_NUMBER_ID/messages
   - Headers:
       Authorization: Bearer YOUR_META_PERMANENT_ACCESS_TOKEN
       Content-Type: application/json
   - Body must use WhatsApp Cloud API template messages for business-initiated
     messages outside the customer-service window. Create and approve a template
     in Meta WhatsApp Manager first. Map each job's fields into template parameters.
6. After each successful notification, call Django's mark endpoint:
   POST https://YOUR-DOMAIN/api/n8n/jobs/JOB_ID/notification-sent/telegram/
   or
   POST https://YOUR-DOMAIN/api/n8n/jobs/JOB_ID/notification-sent/whatsapp/
   Header Authorization: Bearer YOUR_N8N_API_TOKEN
   Header Content-Type: application/json
   Body: {}

IMPORTANT:
- This Django endpoint returns only newly created jobs. Repeated searches do not
  return old jobs as new jobs.
- Telegram and WhatsApp credentials must be stored in n8n Credentials, not in
  frontend code or this Django repository.
- For production, use HTTPS and a long random N8N_API_TOKEN.
- If using both channels, create separate delivery branches and mark each channel
  only after that channel's send succeeds.
