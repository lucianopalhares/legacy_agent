import { Controller, Get, Query, UseGuards } from '@nestjs/common';
import { ApiKeyGuard } from './api-key.guard';
import { CUSTOMERS } from './data';
import { fail, ok } from './envelope';

@Controller('api/v1/cliente')
@UseGuards(ApiKeyGuard)
export class ClientesController {
  @Get('obter')
  obter(@Query('cd_cli') cdCli?: string) {
    const customer = CUSTOMERS.find((c) => c.cdCliente === cdCli);
    return customer ? ok(customer) : fail('04', 'CLIENTE NAO ENCONTRADO');
  }
}
