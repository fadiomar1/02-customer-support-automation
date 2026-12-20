# دليل التشغيل السريع

هذا المشروع يستخدم واجهة إنجليزية ويعالج الرسائل الإنجليزية والعربية. لا يحتاج مفتاح API مدفوعًا. نموذج Qwen محلي.

فك الضغط داخل مجلد 02-customer-support-automation حتى تندمج الملفات داخل SupportFlow-AI. احتفظ بمجلد .git وبيئة .venv وقاعدة البيانات الموجودة. افتح PowerShell في SupportFlow-AI وشغّل:

```powershell
powershell -ExecutionPolicy Bypass -File .\setup.ps1
```

ثم في طرفيتين منفصلتين من جذر المشروع:

```powershell
powershell -ExecutionPolicy Bypass -File .\start-backend.ps1
```

```powershell
powershell -ExecutionPolicy Bypass -File .\start-frontend.ps1
```

افتح http://127.0.0.1:3001. استعمل Inbox ثم اختر Sales أو Arabic inquiry واضغط Receive & process. الرد لا يرسل إلى عميل حقيقي؛ يتطلب مراجعة وتأكيدًا بشريًا، ويحفظ إرسالًا تجريبيًا فقط. قاعدة البيانات تُنشأ تلقائيًا.

الاختبارات: من جذر المشروع شغّل test.ps1 بنفس طريقة setup.ps1. قياس دقة النموذج الفعلية بعد تشغيل Ollama:

```powershell
cd backend
.\.venv\Scripts\python.exe evaluate.py --live --output ../docs/evaluation-live.json
```

قد يستغرق تقييم عشرين رسالة دقائق عديدة حسب الجهاز. النتائج المرفقة للاختبار المحاكى ليست دقة النموذج الحقيقية.
