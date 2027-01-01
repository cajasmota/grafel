import { CanActivate, ExecutionContext, Injectable } from '@nestjs/common';

@Injectable()
export class NewGuard implements CanActivate {
  canActivate(context: ExecutionContext): boolean {
    return true;
  }
}
