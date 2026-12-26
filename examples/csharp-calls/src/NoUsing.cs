namespace Shop.Library;

public class NoUsing {
    public void Check() {
        Assert.Equal(1, 1);                                        // CALLS outside ext:Assert.Equal
    }
}
