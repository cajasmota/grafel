package com.example.boot;

import javax.sql.DataSource;
import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.PropertySource;

@PropertySource("classpath:shop-db.yml")
public class OrderDao {
    @Qualifier("primaryDb")
    private DataSource datasource;

    @Qualifier("secondaryDb")
    public void setDatasource(DataSource datasource) { this.datasource = datasource; }

    @Qualifier("missingDb")
    private DataSource missingDatasource;

    @Value("${shop.db.alpha.url}")
    private String url;

    @Value("${shop.db.alpha.password}")
    private String hiddenValue;

    @Value("${shop.db.replicas[0]}")
    private String firstReplica;

    private static final String PLAIN_TEXT = "orders";

    private static final String HOST = "db.example.com";

    private static final String SIZE_KEY = "dbpool";

    private static final String POOL_KEY = "shop.db.alpha.pool";
}
