import { UserController } from './user.controller';
import { UserService } from './user.service';
describe('c', () => {
  it('creates', () => {
    const c = new UserController(new UserService());
    c.create();
  });
});
export function helper() {
  const c = new UserController(new UserService());
  c.create();
}
