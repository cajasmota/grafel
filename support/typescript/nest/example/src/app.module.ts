import { Module } from '@nestjs/common';
import { APP_GUARD, RouterModule as Mounts } from '@nestjs/core';
import { RouterModule } from '@angular/router';
import { PageGuard } from './common/guards';
import { CatsController } from './cats/cats.controller';
import { MergeController } from './merge/merge.controller';
import { ClassController, GuardController } from './guard/guard.controller';
import { DogsModule, PupsModule, ToolsModule, HealthModule, HiddenModule, HealthController, SheltersModule, ClinicsModule } from './mounted/modules';
import { routes, optionalRoutes } from './mounted/routes';

const angularRoutes = [{ path: 'angular', component: HealthController, module: HealthModule }];

@Module({
  imports: [DogsModule, PupsModule, ToolsModule, HiddenModule, SheltersModule, ClinicsModule,
    Mounts.register([...routes, ...optionalRoutes]), RouterModule.forRoot(angularRoutes)],
  controllers: [CatsController, MergeController, GuardController, ClassController],
  providers: [{ provide: APP_GUARD, useClass: PageGuard }],
})
export class AppModule {}
