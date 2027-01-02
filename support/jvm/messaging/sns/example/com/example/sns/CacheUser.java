package com.example.sns;

import com.fasterxml.jackson.databind.ObjectMapper;

public class CacheUser {
    public void remember(Cache cache, OrderEvent event) {
        cache.keep(new Envelope<OrderEvent>(event));
    }

    public Runnable deferred(Cache cache, OrderEvent event) {
        return new Runnable() {
            public void run() {
                cache.keep(new Envelope<OrderEvent>(event));
            }
        };
    }

    public String display(ObjectMapper mapper, OrderEvent event) throws Exception {
        return mapper.writeValueAsString(event);
    }
}
