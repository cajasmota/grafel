package com.acme.map;

import java.util.List;

public interface OrderMapper {
    List<Object> selectOpen(Long x);

    int close(Long id);

    List<Object> findAll();
}
