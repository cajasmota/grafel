package shop;

public class RowAdapter {
    View getView(Context c, ViewGroup parent) {
        View v = LayoutInflater.from(c).inflate(android.R.layout.simple_list_item_1, parent, false);
        return LayoutInflater.from(c).inflate(R.layout.row_item, parent, false);
    }
}
