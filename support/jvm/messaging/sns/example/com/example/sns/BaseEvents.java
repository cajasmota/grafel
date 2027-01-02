package com.example.sns;

public class BaseEvents {
    private final Sender sender;

    protected BaseEvents(Sender sender) {
        this.sender = sender;
    }

    protected <T> void publish(Envelope<T> message) {
        sender.send(message);
    }

    protected <T> void publishOther(Envelope<T> message) {
        sender.send(new Envelope<PdfMessage>(new PdfMessage("report")));
    }
}
