package com.acme.web;

import java.net.URI;
import org.springframework.http.HttpMethod;
import org.springframework.web.client.RestTemplate;
import org.springframework.web.util.UriComponentsBuilder;
import com.fasterxml.jackson.databind.node.ObjectNode;

public class VisitClient {
    private static final String BASE_URL = "https://visits.example.com";
    private final RestTemplate restTemplate;
    private final VisitConfig config;
    private final String host;
    private final String base;

    public VisitClient(RestTemplate restTemplate, VisitConfig config, String host, String base) {
        this.restTemplate = restTemplate;
        this.config = config;
        this.host = host;
        this.base = base;
    }

    public void search() {
        StringBuilder url = new StringBuilder(BASE_URL.trim() + "/company/search");
        url.append("?size=10");
        restTemplate.exchange(url.toString(), HttpMethod.POST, null, String.class);
    }

    public void complete(String id) {
        URI uri = URI.create(String.format("%s/assessment/%d/complete", config.getVisitUrl(), id));
        restTemplate.exchange(uri, HttpMethod.PUT, null, Void.class);
    }

    public void report(ObjectNode body) {
        call(body, "/reports/visit");
    }

    private byte[] call(ObjectNode body, String uri) {
        return restTemplate.exchange(host + uri, HttpMethod.POST, null, byte[].class).getBody();
    }

    public void types() {
        UriComponentsBuilder b = UriComponentsBuilder.fromHttpUrl(base + "/types").queryParam("a", 1);
        restTemplate.exchange(b.toUriString(), HttpMethod.GET, null, String.class);
    }

    public void appendIf(boolean flag) {
        StringBuilder url = new StringBuilder(BASE_URL + "/items");
        if (flag) {
            url.append("/a");
        } else {
            url.append("/longer/path");
        }
        url.append("?next=1");
        restTemplate.exchange(url.toString(), HttpMethod.GET, null, String.class);
    }

    public void formatMiddle(String id) {
        String path = String.format("/x/%s/y", id);
        restTemplate.exchange(BASE_URL + path, HttpMethod.GET, null, String.class);
    }

    public void open(String whole) {
        restTemplate.exchange(whole, HttpMethod.GET, null, String.class);
    }

    public void reportMethod(ObjectNode body) {
        callMethod(body, "/reports/visit", HttpMethod.POST);
    }

    public void reportPut(ObjectNode body) {
        callMethod(body, "/reports/visit", HttpMethod.PUT);
    }

    private byte[] callMethod(ObjectNode body, String uri, HttpMethod method) {
        return restTemplate.exchange(host + uri, method, null, byte[].class).getBody();
    }

    // Forty conditions that add nothing: one text all the same.
    void manyConditions(int id) {
        StringBuilder url = new StringBuilder(host + "/many");
        if (id > 0) { log(id); }
        if (id > 1) { log(id); }
        if (id > 2) { log(id); }
        if (id > 3) { log(id); }
        if (id > 4) { log(id); }
        if (id > 5) { log(id); }
        if (id > 6) { log(id); }
        if (id > 7) { log(id); }
        if (id > 8) { log(id); }
        if (id > 9) { log(id); }
        if (id > 10) { log(id); }
        if (id > 11) { log(id); }
        if (id > 12) { log(id); }
        if (id > 13) { log(id); }
        if (id > 14) { log(id); }
        if (id > 15) { log(id); }
        if (id > 16) { log(id); }
        if (id > 17) { log(id); }
        if (id > 18) { log(id); }
        if (id > 19) { log(id); }
        if (id > 20) { log(id); }
        if (id > 21) { log(id); }
        if (id > 22) { log(id); }
        if (id > 23) { log(id); }
        if (id > 24) { log(id); }
        if (id > 25) { log(id); }
        if (id > 26) { log(id); }
        if (id > 27) { log(id); }
        if (id > 28) { log(id); }
        if (id > 29) { log(id); }
        if (id > 30) { log(id); }
        if (id > 31) { log(id); }
        if (id > 32) { log(id); }
        if (id > 33) { log(id); }
        if (id > 34) { log(id); }
        if (id > 35) { log(id); }
        if (id > 36) { log(id); }
        if (id > 37) { log(id); }
        if (id > 38) { log(id); }
        if (id > 39) { log(id); }
        url.append("/conditions");
        restTemplate.exchange(url.toString(), HttpMethod.GET, null, String.class);
    }

    void log(int id) {}
}
