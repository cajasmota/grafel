import { UserService } from './user.service';
export class UserController {
  constructor(private readonly users: UserService) {}
  create() { this.users.save(); }
}
