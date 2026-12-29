export enum QUEUES {
  ORDERS = 'orders-queue',
  MAIL = 'mail',
}

export enum E {
  A,
}

export enum DYN {
  QUEUE = `queue-${QUEUES.ORDERS}`,
}
