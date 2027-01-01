package com.example.mapping;

import org.mapstruct.Mapper;

@Mapper(uses = PlainHelper.class)
public interface PlainMapper {
    OrderDto convert(Order o);
}
