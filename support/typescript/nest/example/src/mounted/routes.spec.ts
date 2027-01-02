import { Module } from '@nestjs/common';
import { RouterModule } from '@nestjs/core';
import { DogsModule, HealthModule } from './modules';

@Module({ imports: [DogsModule, HealthModule, RouterModule.register([
  { path: 'fixture', module: DogsModule },
  { path: 'fixture', module: HealthModule },
])] })
class TestModule {}
