import { Controller, Get, Query, UseGuards } from '@nestjs/common';
import { ApiKeyGuard } from './api-key.guard';
import { CUSTOMERS, INVOICES } from './data';
import { fail, ok } from './envelope';

const DEFAULT_PAGE_SIZE = 2;

@Controller('api/v1/fatura')
@UseGuards(ApiKeyGuard)
export class FaturasController {
  @Get('listar')
  listar(@Query('cd_cli') cdCli?: string, @Query('pg') pg?: string, @Query('qtd') qtd?: string) {
    if (!cdCli || !CUSTOMERS.some((c) => c.cdCliente === cdCli)) {
      return fail('04', 'CLIENTE NAO ENCONTRADO');
    }
    const size = Number(qtd ?? DEFAULT_PAGE_SIZE);
    const page = Number(pg ?? 1);
    const all = INVOICES.filter((i) => i.cdCliente === cdCli);
    const totalPages = Math.max(1, Math.ceil(all.length / size));
    const itens = all.slice((page - 1) * size, page * size);
    // pagination numbers come back as strings, like in the old system
    return ok({ pg: String(page), tot_pg: String(totalPages), itens });
  }
}
