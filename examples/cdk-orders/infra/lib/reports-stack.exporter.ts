import { DynamoDBClient, ScanCommand } from '@aws-sdk/client-dynamodb';
import { ListObjectsV2Command, S3Client } from '@aws-sdk/client-s3';

const s3 = new S3Client({});
const dynamo = new DynamoDBClient({});

export async function handler(): Promise<{ files: number; archived: number }> {
  const bucket = process.env.REPORTS_BUCKET!;
  const listed = await s3.send(new ListObjectsV2Command({ Bucket: bucket }));
  const table = process.env.ARCHIVE_TABLE!;
  const archive = await dynamo.send(new ScanCommand({ TableName: table, Limit: 50 }));
  return { files: listed.KeyCount ?? 0, archived: archive.Count ?? 0 };
}
