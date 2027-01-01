package com.example.jaxrs;

public class KeysResourceImpl implements KeysResource {
    @Override
    public String listKeys() { return "keys"; }
}
