package com.example.messaging;

import io.smallrye.mutiny.*;
import io.smallrye.reactive.messaging.MutinyEmitter;
import jakarta.inject.Inject;
import org.eclipse.microprofile.reactive.messaging.Channel;
import org.eclipse.microprofile.reactive.messaging.Emitter;
import org.eclipse.microprofile.reactive.messaging.Incoming;
import org.eclipse.microprofile.reactive.messaging.Outgoing;

public class Prices {
    @Inject @Channel("audit") Emitter<String> audit;

    @Inject
    @Channel("prices") Multi<Double> prices;

    @Channel("orders") MutinyEmitter<String> orders;

    @Channel("ignored") String raw;

    @Channel("own") Publisher own;

    public Prices(@Channel("events") Multi<String> events) { }

    @Incoming("price-updates")
    public void onPrice(String price) { }

    @Outgoing("price-alerts")
    public String alert() { return "high"; }

    public void local() {
        @Channel("local") Multi<String> local;
    }
}
