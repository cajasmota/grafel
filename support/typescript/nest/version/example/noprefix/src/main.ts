import { NestFactory } from '@nestjs/core';

async function main() {
  const app = await NestFactory.create({});
  app.enableVersioning({ prefix: false, defaultVersion: '1' });
}
main();
