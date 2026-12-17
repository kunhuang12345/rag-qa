#!/bin/sh
set -eu
umask 077

if [ "$APP_ACCESS_KEY" = "$MILVUS_ACCESS_KEY" ] ||
   [ "$RUSTFS_ROOT_ACCESS_KEY" = "$APP_ACCESS_KEY" ] ||
   [ "$RUSTFS_ROOT_ACCESS_KEY" = "$MILVUS_ACCESS_KEY" ]; then
  echo "RustFS requires three distinct access keys." >&2
  exit 1
fi

rc alias set storage http://rustfs:9000 \
  "$RUSTFS_ROOT_ACCESS_KEY" "$RUSTFS_ROOT_SECRET_KEY" \
  --region us-east-1 --bucket-lookup path

create_bucket_user() {
  bucket="$1"
  user="$2"
  secret="$3"

  rc bucket create "storage/$bucket" --ignore-existing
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
  # Inspect before creating. A failed admin request must stop initialization.
  policies=$(rc admin policy list storage --json)
  policy_count=$(printf '%s' "$policies" | jq -er --arg name "$bucket" '[.policies[] | select(. == $name)] | length')
  if [ "$policy_count" -eq 0 ]; then
    rc admin policy create storage "$bucket" /tmp/policy.json
  fi

  users=$(rc admin user list storage --json)
  user_count=$(printf '%s' "$users" | jq -er --arg name "$user" '[.users[] | select(.accessKey == $name)] | length')
  if [ "$user_count" -eq 0 ]; then
    rc admin user add storage "$user" "$secret"
  fi

  info=$(rc admin user info storage "$user" --json)
  attached=$(printf '%s' "$info" | jq -er --arg name "$bucket" '[.policies[] | select(. == $name)] | length')
  if [ "$attached" -eq 0 ]; then
    rc admin policy attach storage "$bucket" --user "$user"
  fi

  # Check the configured credentials without changing an existing password.
  rc alias set "$bucket" http://rustfs:9000 "$user" "$secret" \
    --region us-east-1 --bucket-lookup path
  rc ls "$bucket/$bucket/.rag-init-check/" >/dev/null
}

create_bucket_user rag-documents "$APP_ACCESS_KEY" "$APP_SECRET_KEY"
create_bucket_user rag-vectors "$MILVUS_ACCESS_KEY" "$MILVUS_SECRET_KEY"
