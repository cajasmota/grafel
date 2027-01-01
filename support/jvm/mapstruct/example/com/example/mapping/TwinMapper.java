package com.example.mapping;

import org.mapstruct.Mapper;

@Mapper(uses = TwinHelper.class)
public interface TwinMapper {
    OrderDto convert(Order o);
}
