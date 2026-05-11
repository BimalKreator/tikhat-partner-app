# Cloudflare R2 Storage - Quick Start Guide

## ✅ Configuration Status

Your Cloudflare R2 Storage is **fully configured and working**!

### Configuration Details:
- **Account ID**: 0e7c51cce8a4dc6da8db6d71a460ca12
- **Bucket Name**: tikhat-foods
- **Public URL**: https://0e7c51cce8a4dc6da8db6d71a460ca12.r2.cloudflarestorage.com/tikhat-foods
- **Presigned URL Expiry**: 3600 seconds (1 hour)

## 📋 Test Results

All tests passed successfully:
- ✅ R2 configuration variables loaded
- ✅ R2 client created successfully
- ✅ Bucket access verified
- ✅ Presigned URL generation working

## 🚀 How to Use

### For Users (KYC Submission):

1. **Navigate to KYC Page**: Go to `/kyc` in your app
2. **Fill in Details**: Enter Aadhaar and PAN numbers
3. **Upload Documents**: Select 4 required documents:
   - Aadhaar Front
   - Aadhaar Back
   - PAN Card
   - Selfie
4. **Submit**: Click "Submit KYC"

**What happens behind the scenes:**
- Frontend requests presigned PUT URLs from backend
- Files are uploaded directly to Cloudflare R2
- Public URLs are saved with KYC submission
- Documents are stored in: `kyc/{user_id}/{document_name}-{uuid}.{ext}`

### For Admins (KYC Review):

1. **Navigate to Admin KYC**: Go to `/admin/kyc`
2. **View Pending KYCs**: See list of pending KYC submissions
3. **Click to Review**: Click on any KYC to view details
4. **View Documents**: All 4 documents are displayed with presigned GET URLs
5. **Approve/Reject**: Add remarks and approve or reject

**What happens behind the scenes:**
- Backend generates temporary presigned GET URLs (valid for 1 hour)
- Admin can view/download documents securely
- URLs expire after 1 hour for security

## 🔧 Testing

To test the R2 configuration manually:

```bash
cd backend
python test_r2_config.py
```

This will verify:
- Configuration variables
- R2 client creation
- Bucket access
- Presigned URL generation

## 📁 File Organization in R2

```
tikhat-foods/
└── kyc/
    ├── user-id-1/
    │   ├── aadhaar_front-{uuid}.jpg
    │   ├── aadhaar_back-{uuid}.jpg
    │   ├── pan_card-{uuid}.jpg
    │   └── selfie-{uuid}.jpg
    ├── user-id-2/
    │   └── ...
    └── ...
```

## 🔐 Security Features

1. **Presigned URLs**: Temporary URLs that expire after 1 hour
2. **User Isolation**: Each user's files are in separate folders
3. **Content Type Validation**: Only specific file types allowed
4. **File Size Limits**: 10MB maximum per file
5. **Document Validation**: All 4 documents required
6. **ID Validation**: Aadhaar and PAN format validation

## 📊 API Endpoints

### 1. Request Presigned URLs
```
POST /api/kyc/presign
```

### 2. Submit KYC
```
POST /api/kyc/submit
```

### 3. Get KYC Status (User)
```
GET /api/kyc/status
```

### 4. List KYCs (Admin)
```
GET /api/admin/kyc?status=Pending
```

### 5. Approve/Reject KYC (Admin)
```
POST /api/admin/kyc/{kyc_id}/approve
```

## 🎯 Next Steps

1. **Test Upload**: Try uploading a KYC document from the frontend
2. **Test Admin View**: Check if documents are visible in admin panel
3. **Monitor Usage**: Check R2 dashboard for storage usage
4. **Set up CORS** (if needed): Configure CORS in R2 bucket settings

## 💡 Tips

- **Presigned URLs expire**: GET URLs are valid for 1 hour
- **No egress fees**: R2 has no egress fees, making it cost-effective
- **S3 Compatible**: R2 is fully S3-compatible, so boto3 works seamlessly
- **Direct Upload**: Files are uploaded directly from browser to R2 (not through backend)

## 🐛 Troubleshooting

### Issue: "Failed to generate presigned URL"
**Solution**: Check R2 credentials in `.env` file

### Issue: "Upload failed 403 Forbidden"
**Solution**: Verify R2 access key has write permissions

### Issue: "Images not displaying"
**Solution**: Check if presigned GET URLs are being generated correctly

## 📞 Support

For more details, see:
- `R2_INTEGRATION_SUMMARY.md` - Complete implementation details
- `test_r2_config.py` - Test script for R2 configuration
- Backend logs - Check for any R2-related errors

---

**Status**: ✅ Ready to use!
**Last Updated**: 2026-01-24
