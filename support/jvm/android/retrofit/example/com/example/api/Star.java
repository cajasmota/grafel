package com.example.api;

import retrofit2.http.*;

public interface Star {
    @POST("/orders") Call<Order> order(@Body Order o);
}
