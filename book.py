
class Book:

    # ==========================================
    # CLASS ATTRIBUTE
    # ==========================================

    book_count = 0

    # ==========================================
    # CONSTRUCTOR
    # ==========================================

    def __init__(self, title, author, total_pages):

        if not isinstance(title, str) or not title.strip():
            raise ValueError("Title cannot be empty.")

        if not isinstance(author, str) or not author.strip():
            raise ValueError("Author cannot be empty.")

        if (
            not isinstance(total_pages, int)
            or isinstance(total_pages, bool)
            or total_pages <= 0
        ):
            raise ValueError(
                "Total pages must be a positive integer."
            )

        # Private attributes (Encapsulation)
        self.__title = title.strip()
        self.__author = author.strip()
        self.__total_pages = total_pages
        self.__pages_read = 0

        Book.book_count += 1

    # ==========================================
    # PROPERTIES
    # ==========================================

    @property
    def title(self):
        return self.__title

    @property
    def author(self):
        return self.__author

    @property
    def total_pages(self):
        return self.__total_pages

    @property
    def pages_read(self):
        return self.__pages_read

    @pages_read.setter
    def pages_read(self, value):

        if (
            not isinstance(value, int)
            or isinstance(value, bool)
            or value < 0
            or value > self.__total_pages
        ):
            raise ValueError(
                "Pages read must be an integer between 0 and total pages."
            )

        self.__pages_read = value

    # ==========================================
    # UPDATE READING PROGRESS
    # ==========================================

    def update_progress(self, pages):

        if (
            not isinstance(pages, int)
            or isinstance(pages, bool)
            or pages <= 0
        ):
            raise ValueError(
                "Pages must be a positive integer."
            )

        if self.__pages_read + pages > self.__total_pages:
            raise ValueError(
                "Reading progress cannot exceed total pages."
            )

        self.__pages_read += pages

        print("Reading progress updated!")

    # ==========================================
    # CALCULATE PROGRESS
    # ==========================================

    def get_progress(self):

        return (
            self.__pages_read / self.__total_pages
        ) * 100

    # ==========================================
    # OPERATOR OVERLOADING
    # ==========================================

    def __lt__(self, other):

        if not isinstance(other, Book):
            return NotImplemented

        return self.get_progress() < other.get_progress()

    # ==========================================
    # STRING REPRESENTATION
    # ==========================================

    def __str__(self):

        return (
            f"{self.__title} by {self.__author}"
        )
