package com.example.client;

import org.eclipse.microprofile.rest.client.RestClientBuilder;

public class Factory {
    public static RestClientBuilder builder() {
        return RestClientBuilder.newBuilder();
    }
}
