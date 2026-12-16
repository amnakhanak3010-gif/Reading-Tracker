
import csv
import os
import json

from book import Book


class BookStorage:

    def __init__(self):
        self.file_path = "data/books.csv"
        self.goals_path = "data/goals.json"

    def save_books(self, books):
        try:
            os.makedirs("data", exist_ok=True)

            with open(self.file_path, "w", newline="", encoding="utf-8") as file:
                writer = csv.writer(file)

                writer.writerow([
                    "Title",
                    "Author",
                    "Total Pages",
                    "Pages Read"
                ])

                for book in books:
                    writer.writerow([
                        book.title,
                        book.author,
                        book.total_pages,
                        book.pages_read
                    ])

            print("Books saved successfully!")

        except (OSError, ValueError, TypeError) as error:
            print("Error saving books:", error)

    def load_books(self):
        books = []

        try:
            with open(self.file_path, "r", newline="", encoding="utf-8") as file:
                reader = csv.DictReader(file)

                required_columns = {
                    "Title", "Author", "Total Pages", "Pages Read"
                }

                if not required_columns.issubset(reader.fieldnames or []):
                    raise ValueError("Invalid CSV file format.")

                for row_number, row in enumerate(reader, start=2):
                    try:
                        book = Book(
                            row["Title"],
                            row["Author"],
                            int(row["Total Pages"])
                        )

                        book.pages_read = int(row["Pages Read"])
                        books.append(book)

                    except (ValueError, TypeError, KeyError) as error:
                        print(f"Skipping invalid row {row_number}: {error}")

            print("Books loaded successfully!")

        except FileNotFoundError:
            print("No saved file found yet.")

        except (OSError, ValueError, csv.Error) as error:
            print("Error loading books:", error)

        return books

    def save_goals(self, book_target, page_target):
        try:
            os.makedirs("data", exist_ok=True)

            goals = {
                "book_target": book_target,
                "page_target": page_target
            }

            with open(self.goals_path, "w", encoding="utf-8") as file:
                json.dump(goals, file, indent=4)

            print("Goals saved successfully!")

        except (OSError, TypeError, ValueError) as error:
            print("Error saving goals:", error)

    def load_goals(self):
        try:
            with open(self.goals_path, "r", encoding="utf-8") as file:
                goals = json.load(file)

            if not isinstance(goals, dict):
                raise ValueError("Invalid goals file format.")

            book_target = goals.get("book_target")
            page_target = goals.get("page_target")

            for target in (book_target, page_target):
                if target is not None:
                    if isinstance(target, bool) or not isinstance(target, int) or target <= 0:
                        raise ValueError("Invalid goal target in saved file.")

            return book_target, page_target

        except FileNotFoundError:
            print("No saved goals found.")
            return None, None

        except (OSError, json.JSONDecodeError, ValueError) as error:
            print("Error loading goals:", error)
            return None, None
