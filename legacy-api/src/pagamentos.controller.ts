import { Controller, Get, Query, UseGuards } from '@nestjs/common';
import { ApiKeyGuard } from './api-key.guard';
import { INVOICES, PAYMENTS } from './data';
import { fail, ok } from './envelope';

@Controller('api/v1/pagto')
@UseGuards(ApiKeyGuard)
export class PagamentosController {
  @Get('consultar')
  consultar(@Query('nr_fat') nrFat?: string) {
    if (!nrFat || !INVOICES.some((i) => i.nr_fat === nrFat)) {
      return fail('05', 'FATURA NAO ENCONTRADA');
    }
    return ok({ lista: PAYMENTS.filter((p) => p.nr_fat === nrFat) });
  }
}
