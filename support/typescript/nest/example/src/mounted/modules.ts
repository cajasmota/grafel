import { Controller, Get, Module, Post } from '@nestjs/common';

@Controller('health')
export class HealthController {
  @Get() check() {}
}

@Module({ controllers: [HealthController] })
export class HealthModule {}

@Controller('dogs')
class DogsController {
  @Post() add() {}
}

@Module({ controllers: [DogsController], imports: [HealthModule] })
export class DogsModule {}

@Controller('pups')
class PupsController {
  @Get() list() {}
}

@Module({ controllers: [PupsController] })
export class PupsModule {}

@Controller('tools')
class ToolsController {
  @Get() list() {}
}

@Module({ controllers: [ToolsController] })
export class ToolsModule {}

@Controller('hidden')
class HiddenController {
  @Get() list() {}
}

@Module({ controllers: [HiddenController] })
export class HiddenModule {}

@Controller('shelters')
class SheltersController {
  @Get() list() {}
}

@Module({ controllers: [SheltersController] })
export class SheltersModule {}

@Controller('clinics')
class ClinicsController {
  @Get() list() {}
}

@Module({ controllers: [ClinicsController] })
export class ClinicsModule {}
