import { NestFactory } from '@nestjs/core';
import { VersioningType } from '@nestjs/common';

async function main() {
  const app = await NestFactory.create({});
  app.setGlobalPrefix('api');
  app.enableVersioning({ type: VersioningType.URI, defaultVersion: '1', prefix: 'ver-' });
}
main();
