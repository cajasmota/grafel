package com.example.app;

import android.content.Intent;

public class MainActivity {
    void open(long id) {
        Intent i = new Intent(this, DetailActivity.class);
        i.putExtra("id", id);
        startActivity(i);
    }

    void redirect(Intent i) {
        i.setClass(this, SettingsActivity.class);
    }

    void variable(Class<?> aClass) {
        Intent i = new Intent(this, aClass);
        startActivity(i);
    }

    void library() {
        Intent i = new Intent(this, com.other.Screen.class);
        startActivity(i);
    }

    void action() {
        Intent i = new Intent("com.example.ACTION");
        startActivity(i);
    }
}
