package a.b;

public class Util { static double twice(double d) { return d * 2; } static class Builder { Builder with(int x) { return this; } Util build() { return new Util(); } } static Builder builder() { return new Builder(); } void go() { Util.builder().with(1).with(2).build().go(); } }
