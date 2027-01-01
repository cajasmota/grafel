package client;
import org.eclipse.microprofile.rest.client.inject.RegisterRestClient;
import jakarta.ws.rs.*;

@RegisterRestClient
@Path("/customers")
public interface CustomerApiClient {
  @GET @Path("/{id}") String get(@PathParam("id") String id);
}
