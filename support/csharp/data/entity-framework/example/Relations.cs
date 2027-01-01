using System.Collections.Generic;
using System.ComponentModel.DataAnnotations.Schema;
using Microsoft.EntityFrameworkCore;

namespace Shop.Data;

public class Book {
    public int Id { get; set; }
    public Author Author { get; set; }
    public Author Editor { get; set; }
    public Book Parent { get; set; }
    [NotMapped]
    public Author DraftAuthor { get; set; }
    public Author HiddenAuthor { get; set; }
    public List<Chapter> Chapters { get; set; }
    private readonly List<Note> _notes;
    public IReadOnlyCollection<Note> Notes => _notes.AsReadOnly();
    public Address Address { get; set; }
}

public class Author {
    public int Id { get; set; }
    public Author Mentor { get; set; }
}

public class Chapter {
    public int Id { get; set; }
}

public class Note {
    public int Id { get; set; }
}

public class Address {
    public string Street { get; set; }
}

public class Reviewer {
    public int Id { get; set; }
}

public class PlainThing {
    public Author NotAnEntityRelation { get; set; }
}

public class LibraryContext : DbContext {
    public DbSet<Book> Books { get; set; }
    public DbSet<Author> Authors { get; set; }
    public DbSet<Chapter> Chapters { get; set; }
    public DbSet<Note> Notes { get; set; }
    public DbSet<Reviewer> Reviewers { get; set; }
}

public class BookConfiguration : IEntityTypeConfiguration<Book> {
    public void Configure(EntityTypeBuilder<Book> builder) {
        builder.ToTable("books");
        builder.Ignore(x => x.HiddenAuthor);
        builder.OwnsOne(o => o.Address);
        builder.HasMany(b => b.Notes).WithOne();
        builder.HasOne<Reviewer>().WithMany();
    }
}
