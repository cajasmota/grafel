package com.example.api;

import retrofit2.http.Body;
import retrofit2.http.GET;
import retrofit2.http.HTTP;
import retrofit2.http.Path;
import retrofit2.http.PUT;
import retrofit2.http.Url;
import java.util.List;

public interface Api {
    String API = "api";
    String V2 = "/v2";

    @GET(API + V2 + "/checklists") Call<List<Checklist>> checklists();
    @PUT(API + V2 + "/inspections/{id}") Call<Inspection> save(@Path("id") int id, @Body Inspection i);
    @GET("items") Call<List<Item>> items();
    @GET Call<String> byUrl(@Url String url);
    @HTTP(method = "DELETE", path = "/x", hasBody = true) Call<Void> drop();
}
