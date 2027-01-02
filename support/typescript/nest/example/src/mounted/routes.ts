import { DogsModule, PupsModule, ToolsModule, HiddenModule, SheltersModule, ClinicsModule } from './modules';

export const routes = [
  { path: 'old', module: DogsModule },
  { path: 'admin', module: DogsModule, children: [{ path: 'young', module: PupsModule }, ToolsModule] },
  { path: process.env.HIDDEN_PATH as string, module: HiddenModule },
];

export const optionalRoutes = process.env.NODE_ENV === 'production'
  ? [{ path: 'public', module: SheltersModule }]
  : [{ path: 'staff', module: ClinicsModule }];
