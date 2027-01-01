import { Body, Controller, Get, HttpStatus as HS, Param, Post, Query, Res } from '@nestjs/common';
import { ApiCreatedResponse, ApiOkResponse, ApiResponse } from '@nestjs/swagger';
import { Response } from 'express';
import { Observable } from 'rxjs';
import { Cat, CatView, CreateCatDto, Envelope, ErrorDto, IdParam, ListCats, PagedResponse, UpdateCatDto } from './cats.dto';

@Controller('cats')
export class CatsController {
  @Post()
  create(@Body() dto: CreateCatDto): Promise<Cat> {
    return null as any;
  }

  @Get()
  list(@Query() q: ListCats): Promise<CatView> {
    return null as any;
  }

  @Post('named')
  named(@Body('name') name: string): void {}

  @Post('ok')
  @ApiOkResponse({ type: Cat })
  createOk(@Body() dto: CreateCatDto): void {}

  @Get('ok-array')
  @ApiOkResponse({ type: [Cat] })
  listOk(): Promise<void> {
    return null as any;
  }

  @Get('response')
  @ApiResponse({ status: HS.OK, type: Cat })
  response() {}

  @Post('update')
  update(@Body() dto: UpdateCatDto): Promise<Cat> {
    return null as any;
  }

  @Get(':id')
  one(@Param() p: IdParam, @Res() res: Response): void {}

  @Post('none')
  none(@Body() data: any, @Query() q: object, @Body() m: Map<string, Cat>): void {}

  @Get('observable')
  observable(): Observable<Cat> {
    return null as any;
  }

  @Get('array')
  array(): Array<Cat> {
    return null as any;
  }

  @Get('list')
  listArray(): Cat[] {
    return null as any;
  }

  @Post('created')
  @ApiCreatedResponse({ type: Cat })
  created(): void {}

  @Get('bad-only')
  @ApiResponse({ status: 400, type: ErrorDto })
  badOnly(): void {}

  @Get('bad-then-ok')
  @ApiResponse({ status: 400, type: ErrorDto })
  @ApiResponse({ status: HS.OK, type: Cat })
  badThenOk(): void {}

  @Get('created-status')
  @ApiResponse({ status: 201, type: Cat })
  createdStatus(): void {}

  @Get('page')
  page(): Promise<PagedResponse<CatView>> {
    return null as any;
  }

  @Post('page-body')
  pageBody(@Body() body: Envelope<Cat>): Promise<PagedResponse<CatView>> {
    return null as any;
  }
}
