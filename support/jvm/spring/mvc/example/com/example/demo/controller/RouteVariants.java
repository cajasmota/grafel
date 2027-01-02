package com.example.demo.controller;

import com.example.demo.Api;
import com.example.demo.BaseExport;
import org.springframework.cloud.openfeign.FeignClient;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/local")
class LocalController implements Api<String> {
    @Override public String iface() { return "iface"; }
    @Override @PostMapping("/own") public String lookup(String id) { return id; }
}

@RestController
@RequestMapping("/custom-export")
class CustomExportController extends BaseExport {
    @Override public Object rows(String kind) { return kind; }
}

class PlainImplementation implements Api<String> {
    @Override public String iface() { return "iface"; }
    @Override public String lookup(String id) { return id; }
}

@FeignClient(name = "remote", path = "/client", url = "https://client.example")
interface RemoteApi {
    @GetMapping("/remote-only") String remote();
}

@RestController
class RemoteImplementation implements RemoteApi {
    @Override public String remote() { return "remote"; }
}

@RequestMapping("/unused")
interface UnusedApi {
    @GetMapping("/unused-only") String unused();
}

interface ParentDefault {
    @GetMapping("/default") default String message() { return "parent"; }
    @GetMapping("/interface-static") static String staticRoute() { return "static"; }
    @GetMapping("/interface-private") private String privateRoute() { return "private"; }
}

interface ChildDefault extends ParentDefault {
    @Override default String message() { return "child"; }
}

@RestController
class DefaultController implements ParentDefault, ChildDefault {
    public String privateRoute() { return "unmapped"; }
}

interface GenericApi {
    @GetMapping("/generic") <T> T echo(T value);
}

@RestController
class GenericController implements GenericApi {
    @Override public <U> U echo(U value) { return value; }
    public String echo(String value) { return value; }
}
