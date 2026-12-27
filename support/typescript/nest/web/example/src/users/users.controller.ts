import { Controller, Get, Param, Post } from '@nestjs/common';
import { Public, RequirePage } from '../common';
import { UsersService } from './users.service';
const BASE = 'users';
@Controller(BASE)
export class UsersController {
  constructor(private readonly users: UsersService) {}
  @Get(':id')
  @RequirePage('users')
  async one(@Param('id') id: number) { return (await this.users.find(id))?.fullName(); }
  @Public()
  @Post()
  create = async () => this.users.names();
  @Get() list() { return this.users.names(); }
}
