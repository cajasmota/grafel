import { DeleteObjectCommand, S3Client } from '@aws-sdk/client-s3';

const s3 = new S3Client({});

export async function remove(key: string) {
  const bucket = process.env.AWS_BUCKET_NAME;
  return s3.send(new DeleteObjectCommand({ Bucket: bucket, Key: key }));
}

export async function known(key: string) {
  const bucket = 'known-bucket';
  return s3.send(new DeleteObjectCommand({ Bucket: bucket, Key: key }));
}
