// Every response of the legacy system is wrapped in this envelope.
// Business errors come back with HTTP 200 and a cod_ret different from "00".
export function ok<T>(dados: T) {
  return { cod_ret: '00', msg: 'OK', dados };
}

export function fail(cod_ret: string, msg: string) {
  return { cod_ret, msg, dados: null };
}
