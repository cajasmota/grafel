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

    @Bean("dupDb")
    public DataSource dupOne() { return null; }

    @Bean("dupDb")
    public DataSource dupTwo() { return null; }

    @Bean("${runtime.bean.name}")
    public DataSource dynamicBean() { return null; }

    @Bean("password")
    public DataSource hiddenBean() { return null; }
}
