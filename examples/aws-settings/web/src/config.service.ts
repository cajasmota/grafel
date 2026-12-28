import { Injectable } from '@nestjs/common';
import { ConfigService } from '@nestjs/config';
import { GetObjectCommand, S3Client } from '@aws-sdk/client-s3';
import { SendMessageCommand, SQSClient } from '@aws-sdk/client-sqs';

@Injectable()
export class ConfigFilesService {
  private readonly s3 = new S3Client({});
  private readonly sqs = new SQSClient({});
  private readonly bucket: string;
  private readonly queue: string;

  constructor(private readonly config: ConfigService) {
    this.bucket = this.config.get<string>('AWS_BUCKET_NAME', '');
    this.queue = this.config.get<string>('QUEUE', 'orders');
  }

  load(key: string) {
    const command = new GetObjectCommand({ Bucket: this.bucket, Key: key });
    return this.s3.send(command);
  }

  send(body: string) {
    return this.sqs.send(new SendMessageCommand({ QueueUrl: this.queue, MessageBody: body }));
  }
}
