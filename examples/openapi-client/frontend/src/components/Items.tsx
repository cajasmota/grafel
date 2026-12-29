import { ItemsService } from '../client';

export function addItem(data: any) {
  return ItemsService.createItem({ body: data });
}

export function loadItems() {
  return ItemsService.readItems({ query: { skip: 0, limit: 100 } });
}

export function renameItem(id: number, data: any) {
  return ItemsService.updateItem({ path: { id }, body: data });
}
