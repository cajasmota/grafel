import { CreateCatDto } from './cats.dto';

export function PartialType(base: any) {
  return base;
}

export class LocalCatDto extends PartialType(CreateCatDto) {}
