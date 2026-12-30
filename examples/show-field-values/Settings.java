class Settings {
    public static final String PREFIX = "shop-";
    @Column
    public static final String ANNOTATED = "annotated";
    public static final int LIMIT = 20;
    public static final String PATTERN = buildPattern();
    public static final boolean ENABLED = true;
    public static final char SEP = ';';
    public static final String MULTI =
        "line";
    public static String NONE;
    public static final String CONCAT = PREFIX + "-x";
    public static final String ALIAS = PREFIX;
    public static String NO_VALUE; // NO_VALUE = "fake";
    // public static final String COMMENT_FAKE = "fake";
    public static String getFake() {
        String lookalike = "STRING_FAKE = \"fake\"";
        return lookalike;
    }
    static String buildPattern() { return "x"; }
}
