package com.example.web;

import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/items")
class ItemController extends Base<Item> {
}

@RestController
@RequestMapping("/vets")
class VetController extends Base<Vet> {
}
