import { Entity, ManyToOne } from 'typeorm';
import { Author } from 'some-library';

// The Author of the library, not the class of this project with the same name.
@Entity()
export class Quote {
  @ManyToOne(() => Author)
  author: Author;
}
