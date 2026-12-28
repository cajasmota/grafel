import { NestFactory } from '@nestjs/core';
import { VersioningType } from '@nestjs/common';

async function main() {
  const app = await NestFactory.create({});
  app.setGlobalPrefix('api');
  app.enableVersioning({ type: VersioningType.HEADER, defaultVersion: '1' });
}
main();
