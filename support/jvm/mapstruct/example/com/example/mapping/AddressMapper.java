package com.example.mapping;

import org.mapstruct.Mapper;

@Mapper
public interface AddressMapper {
    AddressDto toDto(Address a);
}
