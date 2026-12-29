import { client } from './client.gen';

export class ItemsService {
  public static readItems(options?: any) {
    return (options?.client ?? client).get({
      url: '/api/v1/items/',
      ...options,
    });
  }

  public static createItem(options: any) {
    return (options.client ?? client).post({
      url: '/api/v1/items/',
      ...options,
    });
  }

  public static updateItem(options: any) {
    return (options.client ?? client).request({
      method: 'PUT',
      url: '/api/v1/items/{id}',
      ...options,
    });
  }
}
