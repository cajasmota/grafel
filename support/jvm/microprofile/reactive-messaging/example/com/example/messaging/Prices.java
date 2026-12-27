package com.example.messaging;

import jakarta.inject.Inject;
import org.eclipse.microprofile.reactive.messaging.Channel;
import org.eclipse.microprofile.reactive.messaging.Emitter;
import org.eclipse.microprofile.reactive.messaging.Incoming;
import org.eclipse.microprofile.reactive.messaging.Outgoing;

public class Prices {
    @Inject @Channel("audit") Emitter<String> audit;

    @Incoming("price-updates")
    public void onPrice(String price) { }

    @Outgoing("price-alerts")
    public String alert() { return "high"; }
}
