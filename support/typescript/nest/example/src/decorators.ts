import { applyDecorators } from '@nestjs/common';
import { IsInt, IsOptional, IsString, registerDecorator, ValidationOptions } from 'class-validator';

export function OptionalInt(): any {
  return applyDecorators(IsOptional(), IsInt());
}

export const OptionalText = () => applyDecorators(IsOptional(), IsString());

export function IsUniqueEmail(options?: ValidationOptions): any {
  return function (object: object, propertyName: string) {
    registerDecorator({
      name: 'isUniqueEmail',
      target: object.constructor,
      propertyName,
      options,
    });
  };
}
