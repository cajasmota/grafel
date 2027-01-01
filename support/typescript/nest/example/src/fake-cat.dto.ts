import { IsString } from './lookalike';
import { IsInt } from 'another-library';

export class FakeCat {
  @IsString()
  name: string;

  @IsInt()
  age: number;
}
