import { Controller, Get } from '@nestjs/common';

@Controller({ path: 'buildings', version: '1' })
export class BuildingsController {
  @Get(':id')
  one() {}
}
