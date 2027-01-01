package com.example.web;

import org.springframework.web.client.RestTemplate;
import org.springframework.web.reactive.function.client.WebClient;
import org.springframework.web.util.UriComponentsBuilder;

public class StockClient {
    private final WebClient web = WebClient.builder().baseUrl("http://stock:8080").build();
    private final RestTemplate rest = new RestTemplate();

    public String level(String id) {
        return web.get().uri("/levels/all").retrieve().bodyToMono(String.class).block();
    }

    public String find() {
        String url = UriComponentsBuilder.fromHttpUrl("http://stock:8080").path("/items").queryParam("size", 5).toUriString();
        return rest.getForObject(url, String.class);
    }

    public String lookalike(PathJoiner joiner) {
        return rest.getForObject(joiner.path("/not-ours").toUriString(), String.class);
    }
}
