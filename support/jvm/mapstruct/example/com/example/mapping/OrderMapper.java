package com.example.mapping;

import java.util.List;

import org.mapstruct.Mapper;
import org.mapstruct.Mapping;
import org.mapstruct.MappingTarget;

@Mapper(uses = {AddressMapper.class})
public interface OrderMapper {
    @Mapping(target = "customerName", source = "customer.name")
    OrderDto toDto(Order o);

    List<OrderDto> toDtos(List<Order> o);

    void update(OrderDto d, @MappingTarget Order o);

    default OrderDto fallback(Order o) {
        return toDto(o);
    }
}
