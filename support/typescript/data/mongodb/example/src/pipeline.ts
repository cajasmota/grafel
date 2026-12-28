const CLIENTS = 'clients';

export function devices(group: string) {
  return [{ $match: { group } }, { $lookup: { from: 'devices', localField: 'd', foreignField: '_id', as: 'device' } }];
}

export const nested = () => ({ $lookup: { from: CLIENTS, pipeline: [{ '$lookup': { from: 'users', as: 'u' } }], as: 'c' } });

export function pushStages(stages: unknown[]) {
  stages.push({ $unionWith: 'archive' });
  stages.push({ $out: 'report' });
}

export function helper(from: string) {
  return { $lookup: { from, as: 'x' } };
}

export function useHelper() {
  return helper('groups');
}

export function unknown(name: string) {
  return [{ $lookup: { from: name, as: 'u' } }];
}

export function notAStage() {
  return { from: 'notacollection' };
}

export function spreadStage(base: unknown[]) {
  return [...base, { $lookup: { from: 'spread', as: 's' } }];
}

export function objectSpread(base: object) {
  return { ...base, $lookup: { from: 'merged', as: 'm' } };
}

export function conditional(flag: boolean) {
  return flag ? { $lookup: { from: 'yes', as: 'y' } } : {};
}
