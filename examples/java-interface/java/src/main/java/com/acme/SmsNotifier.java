package com.acme;

public class SmsNotifier implements Notifier {
    public void notify(String to) {
        notify(to, "sms");
    }

    public void notify(String to, String message) {
    }
}
