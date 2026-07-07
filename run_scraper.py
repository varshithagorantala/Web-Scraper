
from scraper import scrape_books


books = scrape_books()


print(
    f"{len(books)} books saved successfully"
)