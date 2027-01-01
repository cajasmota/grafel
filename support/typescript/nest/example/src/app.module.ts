import { Module } from '@nestjs/common';
import { APP_GUARD } from '@nestjs/core';
import { PageGuard } from './common/guards';
import { CatsController } from './cats/cats.controller';
import { MergeController } from './merge/merge.controller';
import { ClassController, GuardController } from './guard/guard.controller';

@Module({
  controllers: [CatsController, MergeController, GuardController, ClassController],
  providers: [{ provide: APP_GUARD, useClass: PageGuard }],
})
export class AppModule {}
