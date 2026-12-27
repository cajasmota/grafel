package com.example.billing;

import org.springframework.transaction.annotation.Propagation;
import org.springframework.transaction.annotation.Transactional;

public class Ledger {
    @Transactional(readOnly = true)
    public long total() { return 0; }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void post() { }
}
