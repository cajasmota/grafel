import { UseGuards } from '@nestjs/common';
import { AlphaGuard } from './guards';

export const IMPORTED_PARTS = [UseGuards(AlphaGuard)];
