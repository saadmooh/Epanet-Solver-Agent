# /publish_system

## Description
يقوم هذا الأمر بتوثيق التغييرات ورفع نسخة جديدة من النظام إلى GitHub.

## Parameters
- `commit_message`: (string, اختياري) رسالة الالتزام (commit message) لوصف التغييرات. إذا لم يتم توفيرها، سيتم استخدام رسالة افتراضية.

## Backend Function
```bash
git add .
if [ -z "${commit_message}" ]; then
  git commit -m "Automated system update"
else
  git commit -m "${commit_message}"
fi
git push
```

## Usage Example
```claude
/publish_system commit_message:"تحديث النظام: إضافة أمر سلاش جديد لنشر النظام"
```