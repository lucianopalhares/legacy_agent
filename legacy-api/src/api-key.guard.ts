import { CanActivate, ExecutionContext, Injectable, UnauthorizedException } from '@nestjs/common';
import { fail } from './envelope';

@Injectable()
export class ApiKeyGuard implements CanActivate {
  canActivate(context: ExecutionContext): boolean {
    const req = context.switchToHttp().getRequest();
    const expected = process.env.API_KEY ?? 'dev-legacy-key';
    if (req.headers['x-api-key'] !== expected) {
      throw new UnauthorizedException(fail('99', 'CHAVE INVALIDA'));
    }
    return true;
  }
}
