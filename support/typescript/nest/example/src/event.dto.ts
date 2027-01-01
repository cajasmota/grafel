import { IsObject, IsString as Str } from 'class-validator';
import { PartialType } from '@nestjs/swagger';
import { CreateCat } from './create-cat.dto';

export class EventDto {
  @IsObject()
  'event-data': Record<string, unknown>;

  @Str()
  source: string;
}

// The fields stand in another file: no line here.
export class EventCat extends PartialType(CreateCat) {}
