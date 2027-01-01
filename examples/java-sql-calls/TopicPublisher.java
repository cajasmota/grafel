import org.springframework.kafka.core.KafkaTemplate;

public class TopicPublisher {
    private final KafkaTemplate<String, String> kafkaTemplate;

    TopicPublisher(KafkaTemplate<String, String> kafkaTemplate) {
        this.kafkaTemplate = kafkaTemplate;
    }

    void publish(boolean flag, String x) {
        kafkaTemplate.send(flag ? "topicA" : "topicB", x);
    }
}
