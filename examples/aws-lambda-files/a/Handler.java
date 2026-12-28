import software.amazon.awssdk.services.sqs.SqsClient;
import software.amazon.awssdk.services.sqs.model.SendMessageRequest;

public class Handler {
    private final SqsClient sqs = SqsClient.create();

    public String handleRequest(String input) {
        sqs.sendMessage(SendMessageRequest.builder()
            .queueUrl(System.getenv("JAVA_QUEUE"))
            .messageBody(input)
            .build());
        return input;
    }
}
