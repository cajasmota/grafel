package shop;

import android.os.Bundle;
import android.view.View;

public class LoginActivity extends AppCompatActivity {
    protected void onCreate(Bundle b) {
        super.onCreate(b);
        setContentView(R.layout.activity_login);
    }

    public void onLoginClick(View v) {
        login();
    }

    @OnClick(R.id.forgot)
    void forgot() {
    }
}
