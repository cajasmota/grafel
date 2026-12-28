package com.example.calendar;

import com.amazonaws.services.dynamodbv2.datamodeling.DynamoDBMapper;
import com.amazonaws.services.dynamodbv2.datamodeling.DynamoDBQueryExpression;
import com.amazonaws.services.dynamodbv2.datamodeling.DynamoDBScanExpression;
import java.util.List;

public class CalendarDao {
    private final DynamoDBMapper dbMapper;

    public CalendarDao(DynamoDBMapper dbMapper) {
        this.dbMapper = dbMapper;
    }

    public CalendarEntity find(String key) {
        return dbMapper.load(CalendarEntity.class, key);
    }

    public List<CalendarEntity> all(DynamoDBScanExpression expr) {
        return dbMapper.scan(CalendarEntity.class, expr);
    }

    public void pageQuery(DynamoDBQueryExpression<CalendarEntity> query) {
        dbMapper.queryPage(CalendarEntity.class, query);
    }

    public void pageScan(DynamoDBScanExpression scan) {
        dbMapper.scanPage(CalendarEntity.class, scan);
    }

    public int countAll(DynamoDBScanExpression scan) {
        return dbMapper.count(CalendarEntity.class, scan);
    }

    public void store(CalendarEntity entity) {
        dbMapper.save(entity);
    }

    public void remove(CalendarEntity entity) {
        dbMapper.delete(entity);
    }

    public void storeAll(List<CalendarEntity> entities) {
        dbMapper.batchSave(entities);
    }

    public void inherited(SpecialCalendarEntity special) {
        dbMapper.save(special);
    }

    public void plain(PlainEntity plain) {
        dbMapper.save(plain);
    }

    public void bean(BeanEntity bean) {
        dbMapper.save(bean);
    }
}
