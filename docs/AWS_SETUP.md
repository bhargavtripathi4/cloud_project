# AWS Setup Guide - Cloud Storage Manager

## Prerequisites
- AWS Account (with free tier access preferred)
- AWS CLI installed locally
- Python 3.8+
- Git

## Step 1: Create AWS IAM User

1. Go to [AWS IAM Console](https://console.aws.amazon.com/iam/)
2. Click **Users** → **Create user**
3. Enter username: `cloud-storage-user`
4. Check **Programmatic access**
5. Click **Next: Permissions**
6. Click **Attach existing policies directly**
7. Search and select:
   - `AmazonS3FullAccess`
   - `AmazonS3ObjectLambdaExecutionRolePolicy`
8. Click **Next: Tags** (optional)
9. Click **Create user**
10. **Save the Access Key ID and Secret Access Key** (you'll need these)

## Step 2: Create Two S3 Buckets

### Primary Bucket (us-east-1)

1. Go to [S3 Console](https://s3.console.aws.amazon.com/)
2. Click **Create bucket**
3. Enter bucket name: `cloud-storage-bucket-prod` (must be globally unique)
4. Select region: **US East (N. Virginia)**
5. Uncheck **Block all public access** (for development only)
6. Click **Create bucket**

### Backup Bucket (us-west-2) - Optional for Development

For replication between regions (optional but recommended):

1. Click **Create bucket**
2. Enter bucket name: `cloud-storage-bucket-backup` (must be globally unique)
3. Select region: **US West (N. California)**
4. Same settings as above
5. Click **Create bucket**

## Step 3: Enable Versioning on S3 Buckets

For each bucket:

1. Go to S3 Console → Select the bucket
2. Click **Properties** tab
3. Scroll to **Versioning**
4. Click **Edit**
5. Select **Enable**
6. Click **Save changes**

This enables automatic version tracking of file uploads.

## Step 4: Configure S3 Lifecycle Policies

To manage backups automatically:

1. Go to your primary bucket → **Management** tab
2. Click **Create lifecycle rule**
3. Name: `backup-archive-policy`
4. Check **Apply to all objects in the bucket**
5. Under **Transitions**:
   - Current version → Transition to **Standard-IA** after **30 days**
   - Previous versions → Transition to **Glacier** after **90 days**
6. Click **Create rule**

## Step 5: Configure Cross-Region Replication (Optional)

For automatic replication to backup region:

1. Go to primary bucket → **Management** tab
2. Click **Replication rules** → **Create replication rule**
3. Name: `replicate-to-backup`
4. Set scope to **Entire bucket**
5. Destination bucket: Select your backup bucket
6. IAM role: Create new role
7. Click **Save**

## Step 6: Update Backend Configuration

1. Navigate to `backend/` directory
2. Edit `.env` file with your AWS credentials:

```bash
AWS_ACCESS_KEY_ID=your_access_key_id_here
AWS_SECRET_ACCESS_KEY=your_secret_access_key_here
AWS_REGION=us-east-1
AWS_S3_BUCKET=cloud-storage-bucket-prod
AWS_S3_PRIMARY_REGION=us-east-1
AWS_S3_BACKUP_REGION=us-west-2
```

## Step 7: Setup AWS CLI (Optional)

For testing S3 access locally:

```bash
# Configure AWS CLI with your credentials
aws configure

# Test S3 access
aws s3 ls
```

## Step 8: Verify Setup

Test the connection by running:

```bash
cd backend
python app.py
```

Then test user registration and file upload through the web interface.

## Security Best Practices

1. **Never commit .env file** - Add to `.gitignore`
2. **Use IAM Roles** - Instead of root credentials
3. **Enable MFA** - For AWS account access
4. **Rotate Keys** - Every 90 days
5. **Use HTTPS** - In production
6. **Set Bucket Policies** - Restrict public access
7. **Enable Logging** - For audit trails

## Cost Management

- **S3 Storage**: ~$0.023 per GB/month (varies by region)
- **Data Transfer**: First 1GB free per month
- **Requests**: $0.0004 per PUT, $0.0002 per GET
- **Use S3 Free Tier**: 5GB storage + 20K GET requests free for 12 months

Monitor usage in [AWS Billing Console](https://console.aws.amazon.com/billing/)

## Troubleshooting

### "Access Denied" Error
- Verify IAM user has S3FullAccess policy
- Check AWS credentials in `.env` are correct
- Ensure bucket name in `.env` matches created bucket

### "NoSuchBucket" Error
- Verify bucket exists in correct region
- Check spelling matches `.env`
- Bucket names are case-sensitive

### "InvalidBucketName" Error
- Bucket names must be globally unique
- Use lowercase letters, numbers, hyphens only
- Must be 3-63 characters long

### Replication Not Working
- Verify both buckets have versioning enabled
- Check IAM role has `s3:GetReplicationConfiguration`
- Wait up to 5 minutes for initial sync

## Additional Resources

- [AWS S3 Documentation](https://docs.aws.amazon.com/s3/)
- [AWS IAM Best Practices](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html)
- [S3 Versioning Guide](https://docs.aws.amazon.com/AmazonS3/latest/userguide/Versioning.html)
- [S3 Lifecycle Policies](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lifecycle-mgmt.html)
