import { Column, Entity, ManyToMany, ManyToOne, OneToMany, OneToOne } from 'typeorm';

@Entity('author')
export class Author {
  @Column() id: number;
}

@Entity('book')
export class Book {
  @ManyToOne(() => Author, a => a.books) author: Author;
  @ManyToOne('Author') writer: Author;
  @OneToMany(() => Author, a => a.books) coauthors: Author[];
  @OneToOne(() => Author) editor: Author;
  @ManyToMany(() => Author) contributors: Author[];
}
