import jakarta.ws.rs.*;

@Path("/items")
public class Items {
  @GET
  @Path("/{id}")
  public String one(@PathParam("id") String id) { return id; }

  @POST
  @Consumes("application/json")
  public void add(String b) {}
}
