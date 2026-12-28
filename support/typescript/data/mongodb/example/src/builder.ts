interface Stage {
  $lookup?: unknown;
  from?: unknown;
  as?: unknown;
}

interface Lookup {
  from: string;
  localField: string;
  as: string;
}

interface PipelineLookup {
  from: string;
  let?: unknown;
  pipeline?: (sub: Builder) => unknown;
  as?: string;
}

const CLIENTS = 'clients';

export class Builder {
  private stages: Stage[] = [];

  add(stage: Stage) { this.stages.push(stage); return this; }

  lookup(args: Lookup) { return this.add({ $lookup: { from: args.from, localField: args.localField, as: args.as } }); }

  lookupPipeline(args: PipelineLookup) { const lookup: Stage = { from: args.from, as: args.as }; return this.add({ $lookup: lookup }); }

  lookupOne(args: Lookup) { return this.lookup(args); }

  lookupPipelineOne(args: PipelineLookup) { return this.lookupPipeline(args); }

  lookupDestructured(args: Lookup) {
    const { from } = args;
    return this.add({ $lookup: { from, as: args.as } });
  }
}

export class Other {
  lookup(args: Lookup) { return args; }
}

export function byId(from: string, key: string): PipelineLookup {
  return { from, let: { id: key }, as: from };
}

export function usersFor(key: string): PipelineLookup {
  return { from: 'accounts', let: { id: key }, as: 'account' };
}

export function itemsPipeline() {
  return new Builder()
    .lookup({ from: 'devices', localField: 'd', as: 'device' })
    .lookupOne({ from: CLIENTS, localField: 'c', as: 'client' })
    .lookupPipeline({ from: 'users', pipeline: sub => sub.lookup({ from: 'groups', localField: 'g', as: 'g' }) })
    .lookupPipelineOne(byId('jurisdictions', '$jid'));
}

const LOOKUP = { from: 'regions', localField: 'r', as: 'region' };

export function constantLookup() {
  return new Builder().lookupOne(LOOKUP);
}

export function textReturn() {
  return new Builder().lookupPipelineOne(usersFor('a'));
}

export function destructuredLookup() {
  return new Builder().lookupDestructured({ from: 'owners', localField: 'o', as: 'owner' });
}

export function spreadLookup(base: object) {
  return new Builder().lookup({ ...base, from: 'spreadargs', localField: 'd', as: 'device' });
}

export function onlySpread(base: object) {
  return new Builder().lookup({ ...base } as Lookup);
}

export function unknownBuilder(name: string) {
  return new Builder().lookup({ from: name, localField: 'd', as: 'device' });
}

export function otherLookup() {
  return new Other().lookup({ from: 'notabuilder', localField: 'n', as: 'n' });
}

export function mapLookup(items: string[]) {
  return items.map(item => item.trim());
}
