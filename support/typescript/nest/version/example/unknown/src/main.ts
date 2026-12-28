import { NestFactory } from '@nestjs/core';

async function main() {
  const app = await NestFactory.create({});
  app.setGlobalPrefix(process.env.PREFIX);
  app.enableVersioning({ defaultVersion: '1' });
}
main();
