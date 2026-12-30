package com.example.boot;

import javax.sql.DataSource;
import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.context.annotation.Bean;

public class DataSourceConfig {
    @Bean
    @Qualifier("primaryDb")
    public DataSource primaryDataSource() { return null; }

    @Bean
    public DataSource secondaryDb() { return null; }

    @Bean
    public Setup setup() { return new Setup(); }

    @Bean("password")
    public DataSource hiddenBean() { return null; }
}
