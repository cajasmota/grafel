package svc;
import jakarta.ws.rs.GET;
import jakarta.ws.rs.Path;

@Path("/catalog")
public interface PublicCatalog {
  @GET @Path("/{id}") String item();
}
