package com.example.guards;

import org.springframework.scheduling.annotation.Async;
import org.springframework.security.access.annotation.Secured;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Propagation;
import org.springframework.transaction.annotation.Transactional;

@Service
@PreAuthorize("isAuthenticated()")
public class OrderService {
    public String find(String id) {
        return id;
    }

    @Transactional(readOnly = true)
    public String all() {
        return "all";
    }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    @PreAuthorize("hasRole('CLERK')")
    public void save(String id) {
    }

    @Async
    public void notify(String id) {
    }

    @Secured({"ADMIN", "CLERK"})
    public void archive() {}
}
