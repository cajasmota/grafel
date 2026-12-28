import { NestFactory } from '@nestjs/core';

async function testMain() {
  const app = await NestFactory.create(null);
  app.setGlobalPrefix('wrong');
}
testMain();
