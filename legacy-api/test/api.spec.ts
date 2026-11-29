import { Test } from '@nestjs/testing';
import { INestApplication } from '@nestjs/common';
import request from 'supertest';
import { AppModule } from '../src/app.module';

const KEY = { 'x-api-key': 'dev-legacy-key' };

describe('legacy API', () => {
  let app: INestApplication;

  beforeAll(async () => {
    const moduleRef = await Test.createTestingModule({ imports: [AppModule] }).compile();
    app = moduleRef.createNestApplication();
    await app.init();
  });

  afterAll(async () => {
    await app.close();
  });

  it('health is open', async () => {
    const res = await request(app.getHttpServer()).get('/health');
    expect(res.status).toBe(200);
    expect(res.body).toEqual({ status: 'ok' });
  });

  it('lists invoices wrapped in the legacy envelope, paginated', async () => {
    const res = await request(app.getHttpServer()).get('/api/v1/fatura/listar?cd_cli=C001').set(KEY);
    expect(res.body.cod_ret).toBe('00');
    expect(res.body.dados.tot_pg).toBe('2');
    expect(res.body.dados.itens).toHaveLength(2);
    expect(res.body.dados.itens[0]).toMatchObject({ nr_fat: 'F-2026-08-001', vl_total: '12990', st: 2 });
  });

  it('returns business errors with HTTP 200', async () => {
    const res = await request(app.getHttpServer()).get('/api/v1/cliente/obter?cd_cli=NOPE').set(KEY);
    expect(res.status).toBe(200);
    expect(res.body.cod_ret).toBe('04');
  });

  it('lists payments of an invoice', async () => {
    const res = await request(app.getHttpServer()).get('/api/v1/pagto/consultar?nr_fat=F-2026-08-001').set(KEY);
    expect(res.body.dados.lista).toHaveLength(1);
    expect(res.body.dados.lista[0].forma).toBe('PIX');
  });

  it('rejects calls without the API key', async () => {
    const res = await request(app.getHttpServer()).get('/api/v1/fatura/listar?cd_cli=C001');
    expect(res.status).toBe(401);
    expect(res.body.cod_ret).toBe('99');
  });

  it('answers customer C500 with an HTML 500 page', async () => {
    const res = await request(app.getHttpServer()).get('/api/v1/fatura/listar?cd_cli=C500').set(KEY);
    expect(res.status).toBe(500);
    expect(res.type).toBe('text/html');
  });
});
