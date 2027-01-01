public class ExistingResource {
    void close(AutoCloseable existing) throws Exception {
        try (existing) {
        }
    }
}
