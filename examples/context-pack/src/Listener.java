import io.awspring.cloud.sqs.annotation.SqsListener;

public class Listener {
    @SqsListener("legacy-queue")
    public void on(String message) {
    }
}
