import { Inject } from '@nestjs/common';
import { UserService } from './u.service';
import { Repo } from './repo';
export class A {
  @Inject() userService: UserService;
  constructor(@Inject('REPO') private readonly repo: Repo) {}
  run() { this.userService.findOne(); this.repo.save(); }
}
