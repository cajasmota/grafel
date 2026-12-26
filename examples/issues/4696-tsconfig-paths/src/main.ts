import { UsersService } from 'src/modules/users/users.service';
import { log } from '@lib/log';
export function main(s: UsersService) { s.find(); log(); }
