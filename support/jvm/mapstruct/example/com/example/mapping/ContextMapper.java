package com.example.mapping;

import org.mapstruct.Context;
import org.mapstruct.Mapper;

// The customer is passed along, it is no source; `both` needs two things, so it is no helper for an address alone.
@Mapper(uses = PairHelper.class)
public interface ContextMapper {
    OrderDto withContext(Order o, @Context Customer customer);
}
