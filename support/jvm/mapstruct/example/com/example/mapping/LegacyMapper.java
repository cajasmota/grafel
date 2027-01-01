package com.example.mapping;

import org.apache.ibatis.annotations.Mapper;

@Mapper
public interface LegacyMapper {
    OrderDto toDto(Order o);
}
