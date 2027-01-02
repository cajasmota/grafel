using System.Collections.Generic;
using System.ComponentModel.DataAnnotations.Schema;
using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;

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

public class Buyer {
    private readonly List<Payment> _payments;
}

public class Payment { public int Id { get; set; } }

public class BuyerConfiguration : IEntityTypeConfiguration<Buyer> {
    public void Configure(EntityTypeBuilder<Buyer> builder) {
        builder.HasMany<Payment>("_payments").WithOne();
        builder.HasMany("_payments");
        builder.HasMany("Shop.Data.Payment", "_payments");
        builder.HasMany("missing");
        builder.HasMany("Other.Payment", "_payments");
        builder.HasMany<Payment>("missing");
        new PlainThing().HasMany<Payment>("_payments");
    }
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
    public void HasMany<T>(string name) { }
    public Author NotAnEntityRelation { get; set; }
}

public class LibraryContext : DbContext {
    public DbSet<Book> Books { get; set; }
    public DbSet<Author> Authors { get; set; }
    public DbSet<Chapter> Chapters { get; set; }
    public DbSet<Note> Notes { get; set; }
    public DbSet<Reviewer> Reviewers { get; set; }
    public DbSet<Buyer> Buyers { get; set; }
    public DbSet<Payment> Payments { get; set; }
    protected override void OnModelCreating(ModelBuilder modelBuilder) {
        modelBuilder.Entity<Buyer>().HasMany<Payment>("_payments").WithOne();
        modelBuilder.Entity<Payment>().HasOne<Buyer>().WithMany();
        modelBuilder.Entity<Payment>().HasOne<Book>(nameof(Payment.Id)).WithMany();
    }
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
