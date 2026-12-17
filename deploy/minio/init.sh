#!/bin/sh
set -eu

mc alias set storage http://minio:9000 "$MINIO_ROOT_USER" "$MINIO_ROOT_PASSWORD"

create_bucket_user() {
  bucket="$1"
  user="$2"
  mc mb --ignore-existing "storage/$bucket"
  cat > /tmp/policy.json <<EOF
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": ["s3:GetBucketLocation", "s3:ListBucket", "s3:ListBucketMultipartUploads"],
      "Resource": ["arn:aws:s3:::$bucket"]
    },
    {
      "Effect": "Allow",
      "Action": ["s3:GetObject", "s3:PutObject", "s3:DeleteObject", "s3:AbortMultipartUpload", "s3:ListMultipartUploadParts"],
      "Resource": ["arn:aws:s3:::$bucket/*"]
    }
  ]
}
EOF
  mc admin policy create storage "$bucket" /tmp/policy.json
  mc admin user add storage "$user" "$3"
  mc admin policy attach storage "$bucket" --user "$user"
}

test "$APP_ACCESS_KEY" != "$MILVUS_ACCESS_KEY"
create_bucket_user rag-documents "$APP_ACCESS_KEY" "$APP_SECRET_KEY"
create_bucket_user rag-vectors "$MILVUS_ACCESS_KEY" "$MILVUS_SECRET_KEY"
