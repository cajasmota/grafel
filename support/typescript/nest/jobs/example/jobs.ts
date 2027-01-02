import { Cron, CronExpression, Interval } from '@nestjs/schedule';
import * as schedule from '@nestjs/schedule';
import { CronTimes } from './names';

const DELAY = 10000;

export class Jobs {
  @Cron('0 3 * * *')
  nightly() {}

  @Cron('30 3 * * *', { name: 'orders' })
  namedCron() {}

  @Cron(CronExpression.EVERY_HOUR)
  hourly() {}

  @Cron(CronTimes.AtNoon)
  noon() {}

  @Interval(5000)
  poll() {}

  @Interval('named-poll', 7500)
  namedPoll() {}

  @schedule.Timeout(100)
  warmup() {}

  @Interval(DELAY)
  delayedPoll() {}
}
