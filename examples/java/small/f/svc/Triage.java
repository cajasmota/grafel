package svc;
import client.CustomerApiClient;
import jakarta.inject.Inject;
import org.eclipse.microprofile.rest.client.inject.RestClient;

public class Triage {
  @Inject @RestClient CustomerApiClient customers;
  public void run() { customers.get("1"); }
}
