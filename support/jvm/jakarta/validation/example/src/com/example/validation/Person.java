package com.example.validation;

import jakarta.validation.Valid;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;

public class Person {
    @NotBlank
    @Size(max = 30)
    private String firstName;

    @NotNull(groups = Create.class)
    private String lastName;

    @Pattern(regexp = "\\d{10}", message = "token must be ten digits")
    private String telephone;

    private String nickname;

    @Size(max = 10)
    public String getNickname() { return nickname; }

    @Valid
    private Address address;
}
