package com.example.mapping;

import org.mapstruct.Mapper;

@Mapper
public interface AmbiguousMapper {
    AddressDto toDto(Address a);

    AddressDto convert(Address a);
}
