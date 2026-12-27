import { SNSClient, PublishCommand } from '@aws-sdk/client-sns';
export class Bus {
  private client = new SNSClient({});
  constructor(private arn: string) {}
  emit(msg: string) { return this.client.send(new PublishCommand({ TopicArn: this.arn, Message: msg })); }
}
