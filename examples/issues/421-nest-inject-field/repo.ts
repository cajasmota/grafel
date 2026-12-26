export interface Repo { save(): void }
export class SqlRepo implements Repo { save() {} }
