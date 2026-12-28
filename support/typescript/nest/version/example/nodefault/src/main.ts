import { NestFactory } from '@nestjs/core';
import { VersioningType } from '@nestjs/common';

async function main() {
  const app = await NestFactory.create({});
  app.enableVersioning({ type: VersioningType.URI });
}
main();
