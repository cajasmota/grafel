import { CanActivate, ExecutionContext, Injectable } from '@nestjs/common';

@Injectable()
export class OldGuard implements CanActivate {
  canActivate(context: ExecutionContext): boolean {
    return true;
  }
}
