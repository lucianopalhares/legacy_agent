// Fictional data in the shape a 15-year-old billing system would return.
// Deliberate "legacy smells": mixed snake_case/camelCase, money as string in cents,
// numeric status codes, three different date formats, upper-case names.

export interface RawInvoice {
  nr_fat: string;
  cdCliente: string;
  ref_mes: string; // "YYYYMM"
  dt_venc: string; // "DD/MM/YYYY"
  dt_emis: string; // ISO with +hhmm offset
  vl_total: string; // cents as string
  st: number; // 1 open, 2 paid, 3 overdue, 9 canceled
}

export interface RawCustomer {
  cdCliente: string;
  nm_cli: string;
  doc: string;
  ds_email: string;
  tel: string | null;
  sit_cad: string; // "A" active, "I" inactive
  dt_adm: string; // ISO with +hhmm offset
}

export interface RawPayment {
  id_pgto: string;
  nr_fat: string;
  vl_pago: string; // cents as string
  dt_pgto: string; // "DD/MM/YYYY HH:mm:ss"
  forma: string; // PIX | BOL | CC
}

export const CUSTOMERS: RawCustomer[] = [
  {
    cdCliente: 'C001',
    nm_cli: 'MARIA DA SILVA SANTOS',
    doc: '00000000191',
    ds_email: 'maria.santos@example.com',
    tel: '11999990001',
    sit_cad: 'A',
    dt_adm: '2021-03-04T00:00:00-0300',
  },
  {
    cdCliente: 'C002',
    nm_cli: 'JOAO PEREIRA LIMA',
    doc: '00000000272',
    ds_email: 'joao.lima@example.com',
    tel: null,
    sit_cad: 'A',
    dt_adm: '2023-09-18T00:00:00-0300',
  },
];

export const INVOICES: RawInvoice[] = [
  { nr_fat: 'F-2026-08-001', cdCliente: 'C001', ref_mes: '202608', dt_venc: '10/08/2026', dt_emis: '2026-08-01T00:00:00-0300', vl_total: '12990', st: 2 },
  { nr_fat: 'F-2026-09-001', cdCliente: 'C001', ref_mes: '202609', dt_venc: '10/09/2026', dt_emis: '2026-09-01T00:00:00-0300', vl_total: '12990', st: 2 },
  { nr_fat: 'F-2026-10-001', cdCliente: 'C001', ref_mes: '202610', dt_venc: '10/10/2026', dt_emis: '2026-10-01T00:00:00-0300', vl_total: '15990', st: 3 },
  { nr_fat: 'F-2026-09-002', cdCliente: 'C002', ref_mes: '202609', dt_venc: '15/09/2026', dt_emis: '2026-09-05T00:00:00-0300', vl_total: '8950', st: 2 },
  { nr_fat: 'F-2026-10-002', cdCliente: 'C002', ref_mes: '202610', dt_venc: '15/10/2026', dt_emis: '2026-10-05T00:00:00-0300', vl_total: '8950', st: 1 },
];

export const PAYMENTS: RawPayment[] = [
  { id_pgto: 'P-0001', nr_fat: 'F-2026-08-001', vl_pago: '12990', dt_pgto: '08/08/2026 14:32:10', forma: 'PIX' },
  { id_pgto: 'P-0002', nr_fat: 'F-2026-09-001', vl_pago: '12990', dt_pgto: '10/09/2026 09:05:44', forma: 'BOL' },
  { id_pgto: 'P-0003', nr_fat: 'F-2026-09-002', vl_pago: '8950', dt_pgto: '14/09/2026 18:20:01', forma: 'CC' },
];
