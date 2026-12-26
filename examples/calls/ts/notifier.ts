import { SNSClient, PublishCommand } from '@aws-sdk/client-sns';

export class Notifier {
  private client = new SNSClient({});
  constructor(private readonly topic: string) {}

  // case 9: a wrapper class, with a message attribute.
  async notify(body: string) {
    await this.client.send(new PublishCommand({ TopicArn: this.topic, Message: body, MessageAttributes: { kind: { DataType: 'String', StringValue: 'order' } } }));
  }
}
