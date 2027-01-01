import { IsInt, IsOptional, IsString, Length, Min } from 'class-validator';
import { OptionalInt, OptionalText, IsUniqueEmail } from './decorators';
import { PartialType, PickType } from '@nestjs/swagger';
import { IntersectionType, OmitType } from '@nestjs/mapped-types';

export class CreateCat {
  @IsString()
  @Length(1, 40)
  name: string;

  @IsOptional()
  @IsInt()
  @Min(0)
  age?: number;

  @IsString({ each: true, message: 'tags must be text' })
  tags: string[];

  @OptionalInt()
  count: number;

  @IsUniqueEmail()
  email: string;

  @OptionalText()
  label: string;
}

export class ExtraCat {
  @IsString()
  breed: string;
}

export class UpdateCat extends PartialType(CreateCat) {}
export class PickCat extends PickType(CreateCat, ['name']) {}
export class OmitCat extends OmitType(CreateCat, ['age']) {}
export class MixCat extends IntersectionType(CreateCat, ExtraCat) {}
