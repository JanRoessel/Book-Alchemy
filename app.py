import os
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from data_models import db, Author, Book

app = Flask(__name__)

basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{os.path.join(basedir, 'data/library.sqlite')}"
app.config['SECRET_KEY'] = 'your-secret-key-here'

db.init_app(app)

# with app.app_context():
#     db.create_all()


@app.route('/add_author', methods=['GET', 'POST'])
def add_author():
    message = None
    if request.method == 'POST':
        name = request.form['name']
        birth_date = request.form['birth_date'] or None
        date_of_death = request.form['date_of_death'] or None

        new_author = Author(name=name, birth_date=birth_date, date_of_death=date_of_death)
        db.session.add(new_author)
        db.session.commit()
        message = f"Author '{name}' added successfully!"

    return render_template('add_author.html', message=message)


@app.route('/add_book', methods=['GET', 'POST'])
def add_book():
    message = None
    authors = Author.query.order_by(Author.name).all()

    if request.method == 'POST':
        title = request.form['title']
        isbn = request.form['isbn']
        publication_year = request.form['publication_year'] or None
        author_id = request.form['author_id']

        new_book = Book(title=title, isbn=isbn,
                        publication_year=publication_year, author_id=author_id)
        db.session.add(new_book)
        db.session.commit()
        message = f"Book '{title}' added successfully!"

    return render_template('add_book.html', authors=authors, message=message)


@app.route('/')
def home():
    sort = request.args.get('sort', 'title')
    search = request.args.get('search', '').strip()

    query = Book.query.join(Author)

    if search:
        query = query.filter(Book.title.ilike(f'%{search}%'))

    if sort == 'author':
        books = query.order_by(Author.name).all()
    else:
        books = query.order_by(Book.title).all()

    return render_template('home.html', books=books, sort=sort, search=search)


@app.route('/book/<int:book_id>/delete', methods=['POST'])
def delete_book(book_id):
    book = Book.query.get_or_404(book_id)
    author = book.author
    title = book.title

    db.session.delete(book)
    db.session.commit()

    # Delete the author too if they have no remaining books
    if len(author.books) == 0:
        db.session.delete(author)
        db.session.commit()
        flash(f"'{title}' and its author ({author.name}) were deleted from the library.", "success")
    else:
        flash(f"'{title}' was successfully deleted from the library.", "success")

    return redirect(url_for('home'))


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)