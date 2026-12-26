package com.acme;

public interface Notifier {
    void notify(String to);
    void notify(String to, String message);
}
