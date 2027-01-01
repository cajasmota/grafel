package com.example.codec;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.google.gson.Gson;

public class Codec {
    private final ObjectMapper mapper = new ObjectMapper();
    private final Gson gson = new Gson();

    public String writeJackson(OrderEvent event) throws Exception {
        return mapper.writeValueAsString(event);
    }

    public OrderEvent readJackson(String body) throws Exception {
        return mapper.readValue(body, OrderEvent.class);
    }

    public String writeGson(OrderEvent event) {
        return gson.toJson(event);
    }

    public OrderEvent readGson(String body) {
        return gson.fromJson(body, OrderEvent.class);
    }
}
