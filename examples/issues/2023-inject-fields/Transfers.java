import jakarta.inject.Inject;
import jakarta.enterprise.context.RequestScoped;
import jakarta.ws.rs.*;

@Path("/transfers")
@RequestScoped
public class Transfers {
  @Inject Users users;
  @Inject
  Roles roles;
  @Inject private Tokens tokens;

  @POST
  public void go() { users.find(); roles.check(); tokens.issue(); }
}
