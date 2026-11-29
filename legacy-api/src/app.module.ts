import { MiddlewareConsumer, Module, NestModule } from '@nestjs/common';
import { ChaosMiddleware } from './chaos.middleware';
import { ClientesController } from './clientes.controller';
import { FaturasController } from './faturas.controller';
import { HealthController } from './health.controller';
import { PagamentosController } from './pagamentos.controller';

@Module({
  controllers: [HealthController, FaturasController, ClientesController, PagamentosController],
})
export class AppModule implements NestModule {
  configure(consumer: MiddlewareConsumer) {
    consumer.apply(ChaosMiddleware).forRoutes('api');
  }
}
