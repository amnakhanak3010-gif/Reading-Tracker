
from functools import wraps

from book import Book
from goals import MonthlyBookGoal, PageReadingGoal


# ==========================================
# CUSTOM DECORATOR
# ==========================================

def log_action(func):

    @wraps(func)
    def wrapper(*args, **kwargs):

        print(f"\nPerforming action: {func.__name__}")

        return func(*args, **kwargs)

    return wrapper


# ==========================================
# SEARCH MIXIN
# ==========================================

class SearchMixin:

    def find_book(self, title=None, author=None):

        for book in self.books:

            title_match = (
                title is None
                or book.title.strip().lower() == title.strip().lower()
            )

            author_match = (
                author is None
                or book.author.strip().lower() == author.strip().lower()
            )

            if title_match and author_match:
                return book

        return None


# ==========================================
# STATISTICS MIXIN
# ==========================================

class StatisticsMixin:

    def count_books(self):
        return len(self.books)

    def total_pages_read(self):
        return sum(book.pages_read for book in self.books)

    def get_book_titles(self):
        return [book.title for book in self.books]

    def get_all_progress(self):

        return list(
            map(lambda book: book.get_progress(), self.books)
        )

    def get_completed_books(self):

        return list(
            filter(
                lambda book: book.get_progress() >= 100,
                self.books
            )
        )

    def sort_books(self):

        return sorted(
            self.books,
            key=lambda book: book.title.lower()
        )

    def get_book_summary(self):

        return tuple(
            (
                book.title,
                book.author,
                book.pages_read,
                book.total_pages,
                book.get_progress()
            )
            for book in self.books
        )

    def get_author_summary(self):

        author_books = {}

        for book in self.books:

            if book.author not in author_books:
                author_books[book.author] = []

            author_books[book.author].append(book.title)

        unique_authors = {
            book.author for book in self.books
        }

        return author_books, unique_authors

    def get_book_report(self):

        titles = [book.title for book in self.books]

        progress = [
            book.get_progress() for book in self.books
        ]

        return list(zip(titles, progress))


# ==========================================
# READING TRACKER
# MULTIPLE INHERITANCE
# ==========================================

class ReadingTracker(SearchMixin, StatisticsMixin):

    def __init__(self):

        self.books = []

        self.book_goal = None
        self.page_goal = None

    # ======================================
    # ADD BOOK
    # ======================================

    @log_action
    def add_book(self, title, author, total_pages):

        if not isinstance(title, str) or not isinstance(author, str):
            raise ValueError("Title and author must be text.")

        title = title.strip()
        author = author.strip()

        if not title or not author:
            raise ValueError(
                "Book title and author cannot be empty."
            )

        if (
            not isinstance(total_pages, int)
            or isinstance(total_pages, bool)
            or total_pages <= 0
        ):
            raise ValueError(
                "Total pages must be a positive integer."
            )

        # Duplicate means same title AND same author
        if self.find_book(title=title, author=author):
            raise ValueError(
                "This book by this author already exists."
            )

        new_book = Book(
            title,
            author,
            total_pages
        )

        self.books.append(new_book)

        print("Book added successfully!")

        return new_book

    # ======================================
    # DISPLAY BOOKS
    # ======================================

    def show_books(self):

        if not self.books:

            print("No books added yet.")

            return

        print("\n========== READING LIBRARY ==========")

        for book in self.books:

            print(book)

            print(
                f"Progress: {book.get_progress():.1f}%"
            )

            print("-" * 40)

    # ======================================
    # UPDATE READING PROGRESS
    # ======================================

    @log_action
    def update_book_progress(self, title, pages):

        book = self.find_book(title=title)

        if book is None:
            raise ValueError("Book not found.")

        if (
            not isinstance(pages, int)
            or isinstance(pages, bool)
            or pages <= 0
        ):
            raise ValueError(
                "Pages must be a positive integer."
            )

        if book.pages_read + pages > book.total_pages:

            raise ValueError(
                "Reading progress cannot exceed total pages."
            )

        book.update_progress(pages)

        print(
            f"Progress updated for '{book.title}'."
        )

        print(
            f"Current progress: {book.get_progress():.1f}%"
        )

        return book

    # ======================================
    # SET READING GOALS
    # ======================================

    def set_reading_goals(self, book_target, page_target):

        if (
            not isinstance(book_target, int)
            or isinstance(book_target, bool)
            or book_target <= 0
        ):
            raise ValueError(
                "Book target must be a positive integer."
            )

        if (
            not isinstance(page_target, int)
            or isinstance(page_target, bool)
            or page_target <= 0
        ):
            raise ValueError(
                "Page target must be a positive integer."
            )

        self.book_goal = MonthlyBookGoal(book_target)

        self.page_goal = PageReadingGoal(page_target)

        print("Reading goals set successfully!")

    # ======================================
    # SHOW GOAL PROGRESS
    # ======================================

    def show_goal_progress(self):

        completed_books = len(
            self.get_completed_books()
        )

        total_pages = self.total_pages_read()

        if self.book_goal:

            print("\nMONTHLY BOOK GOAL")

            print(
                "Progress:",
                self.book_goal.calculate_progress(completed_books),
                "%"
            )

            print(
                "Achieved:",
                self.book_goal.is_achieved(completed_books)
            )

        if self.page_goal:

            print("\nPAGE READING GOAL")

            print(
                "Progress:",
                self.page_goal.calculate_progress(total_pages),
                "%"
            )

            print(
                "Achieved:",
                self.page_goal.is_achieved(total_pages)
            )

    # ======================================
    # MRO INFORMATION
    # ======================================

    def show_mro(self):

        return [
            cls.__name__
            for cls in ReadingTracker.__mro__
        ]
