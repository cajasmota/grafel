package com.example.calendar;

import software.amazon.awssdk.enhanced.dynamodb.mapper.annotations.DynamoDbBean;

@DynamoDbBean
public class BeanEntity {
    private String id;
}
