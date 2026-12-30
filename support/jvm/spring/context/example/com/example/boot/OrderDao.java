package com.example.boot;

import javax.sql.DataSource;
import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.beans.factory.annotation.Value;

public class OrderDao {
    @Qualifier("primaryDb")
    private DataSource datasource;

    @Qualifier("secondaryDb")
    public void setDatasource(DataSource datasource) { this.datasource = datasource; }

    @Qualifier("${runtime.db}")
    private DataSource dynamicDatasource;

    @Qualifier("dupDb")
    private DataSource ambiguousDatasource;

    @Qualifier("missingDb")
    private DataSource missingDatasource;

    @Value("${appconf.db.primary.url}")
    private String url;

    @Value("${appconf.db.primary.password}")
    private String hiddenValue;

    private static final String POOL_KEY = "appconf.db.primary.pool";
    private static final String MONKEY_KEY = "appconf.db.monkey";
}
