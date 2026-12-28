package com.example.other;

public class Launcher {
    void launch() {
        Intent i = new Intent(this, com.example.app.DetailActivity.class);
        i.putExtra("x", 1);
    }
}
