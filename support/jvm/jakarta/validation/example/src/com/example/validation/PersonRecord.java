package com.example.validation;

import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;

public record PersonRecord(@NotBlank String name, @Min(1) int age, String note) {}
