package com.example.mapping;

import org.mapstruct.Mapper;

@Mapper(uses = {AmbiguousMapper.class})
public interface AmbiguousOrderMapper {
    OrderDto toDto(Order o);
}
