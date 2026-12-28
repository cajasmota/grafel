package com.example.calendar;

import com.amazonaws.services.dynamodbv2.datamodeling.DynamoDBTable;

@DynamoDBTable(tableName = "Calendars")
public class CalendarEntity {
    private String id;
}
