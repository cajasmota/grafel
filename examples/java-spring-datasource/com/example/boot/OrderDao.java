package com.example.boot;

import javax.sql.DataSource;
import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.beans.factory.annotation.Value;

public class OrderDao {
    @Qualifier("primaryDb")
    private DataSource datasource;

    @Qualifier("secondaryDb")
    public void setDatasource(DataSource datasource) { this.datasource = datasource; }

    @Qualifier("missingDb")
    private DataSource missingDatasource;

    @Value("${appconf.db.alpha.url}")
    private String url;

    @Value("${appconf.db.alpha.password}")
    private String hiddenValue;

    private static final String POOL_KEY = "appconf.db.alpha.pool";
}
