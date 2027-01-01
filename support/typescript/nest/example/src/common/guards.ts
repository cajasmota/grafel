import { CanActivate, ExecutionContext, Injectable, NestInterceptor } from '@nestjs/common';
import { Reflector } from '@nestjs/core';
import { AUDIT_KEY, MERGE_KEY, PAGE_KEY, ROLES_KEY } from '../keys';

@Injectable()
export class PageGuard implements CanActivate {
  constructor(private reflector: Reflector) {}
  canActivate(context: ExecutionContext): boolean {
    const page = this.reflector.getAllAndOverride(PAGE_KEY, [context.getHandler(), context.getClass()]);
    return page !== undefined;
  }
}

@Injectable()
export class MergeGuard implements CanActivate {
  constructor(private reflector: Reflector) {}
  canActivate(context: ExecutionContext): boolean {
    const pages = this.reflector.getAllAndMerge(MERGE_KEY, [context.getHandler(), context.getClass()]);
    return pages.length > 0;
  }
}

@Injectable()
export class AuditInterceptor implements NestInterceptor {
  constructor(private reflector: Reflector) {}
  intercept(context: ExecutionContext, next: any) {
    this.reflector.getAllAndOverride(AUDIT_KEY, [context.getHandler()]);
    return next.handle();
  }
}

@Injectable()
export class AlphaGuard implements CanActivate {
  canActivate(context: ExecutionContext): boolean { return true; }
}

@Injectable()
export class BetaGuard implements CanActivate {
  canActivate(context: ExecutionContext): boolean { return true; }
}

@Injectable()
export class ClassGuard implements CanActivate {
  canActivate(context: ExecutionContext): boolean { return true; }
}

@Injectable()
export class ApiGuard implements CanActivate {
  canActivate(context: ExecutionContext): boolean { return true; }
}

@Injectable()
export class BaseGuard {
  constructor(protected reflector: Reflector) {}
  roles(context: ExecutionContext) {
    return this.reflector.getAllAndOverride(ROLES_KEY, [context.getHandler(), context.getClass()]);
  }
}

@Injectable()
export class RolesGuard extends BaseGuard implements CanActivate {
  canActivate(context: ExecutionContext): boolean { return true; }
}

@Injectable()
export class AuditGuard implements CanActivate {
  canActivate(context: ExecutionContext): boolean { return true; }
}
