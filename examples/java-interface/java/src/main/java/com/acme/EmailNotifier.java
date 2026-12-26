package com.acme;

public class EmailNotifier implements Notifier {
    public void notify(String to) {
        notify(to, "email");
    }

    public void notify(String to, String message) {
    }
}
