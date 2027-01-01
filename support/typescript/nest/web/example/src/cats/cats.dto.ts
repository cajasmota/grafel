import { PartialType } from '@nestjs/swagger';

export class CreateCatDto {
  name: string;
  age: number;
}

export class Cat {
  id: number;
  name: string;
}

export interface CatView {
  id: number;
  name: string;
}

export class ListCats {
  limit: number;
  page: number;
}

export class IdParam {
  id: string;
}

export class UpdateCatDto extends PartialType(CreateCatDto) {}

export class ErrorDto {
  message: string;
}

export class PagedResponse<T> {
  items: T[];
  total: number;
}

export class Envelope<T> {
  value: T;
}
