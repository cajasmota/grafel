import { NestFactory } from '@nestjs/core';
import { AppModule } from './app.module';
import { PageGuard } from './common/guards';

async function bootstrap() {
  const app = await NestFactory.create(AppModule);
  app.useGlobalGuards(new PageGuard());
  await app.listen(3000);
}
bootstrap();
