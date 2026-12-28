import { Injectable } from '@nestjs/common';
import { InjectRepository } from '@nestjs/typeorm';
import { EntityManager, Repository } from 'typeorm';
import { Role } from './role.entity';

function built(repo: Repository<Role>, dto: object) { return repo.create(dto); }

@Injectable()
export class RolesService {
  constructor(
    @InjectRepository(Role) private readonly roles: Repository<Role>,
    private readonly manager: EntityManager,
  ) {}

  async createAndSave(dto: object) { const role = this.roles.create(dto); return this.roles.save(role); }
  async mergeOne(dto: object) { const role = new Role(); this.roles.merge(role, dto); return role; }
  async decrementOne() { return this.roles.decrement({ id: 1 }, 'count', 1); }
  async viaHelper(dto: object) { return built(this.roles, dto); }
  async managerCreate(dto: object) { return this.manager.create(Role, dto); }
  async managerSave(dto: object) { return this.manager.save(Role, dto); }
}
