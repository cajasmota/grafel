import software.amazon.awssdk.services.sqs.SqsClient;
import software.amazon.awssdk.services.sqs.model.SendMessageRequest;

public class CfnHandler {
    private final SqsClient sqs = SqsClient.create();

    public String handleRequest(String input) {
        sqs.sendMessage(SendMessageRequest.builder()
            .queueUrl(System.getenv("CFN_QUEUE_URL"))
            .messageBody(input)
            .build());
        return input;
    }
}
