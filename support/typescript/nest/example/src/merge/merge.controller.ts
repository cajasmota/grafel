import { Controller, Get } from '@nestjs/common';
import { Merge, NeedMerge } from '../common';

@Controller('merge')
@NeedMerge(Merge.Many)
export class MergeController {
  @Get()
  @NeedMerge(Merge.One)
  list() {
    return [];
  }
}
