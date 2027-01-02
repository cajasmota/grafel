package com.example.sns;

public class Envelope<T> {
    private final T value;

    public Envelope(T value) {
        this.value = value;
    }

    public T value() {
        return value;
    }
}
