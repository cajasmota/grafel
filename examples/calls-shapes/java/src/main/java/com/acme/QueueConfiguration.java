package com.acme;

import lombok.Data;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Configuration;

@Data
@Configuration
public class QueueConfiguration {
    @Value("${app.orders}")
    private String queue;

    @Value("${app.report}")
    private String report;

    @Value("${app.partial}")
    private String partial;
}
