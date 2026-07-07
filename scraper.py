from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from urllib.parse import urljoin
import time
from database import get_connection




def save_books(books):

    conn = get_connection()
    cursor = conn.cursor()

    # Delete old data
    cursor.execute("DELETE FROM books")

    for book in books:

        cursor.execute(
            """
            INSERT INTO books
            (
                title,
                price,
                rating,
                availability,
                image
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                book["title"],
                book["price"],
                book["rating"],
                book["availability"],
                book["image"]
            )
        )

    conn.commit()
    conn.close()

    print(f"{len(books)} books saved into database.")





def scrape_books():


    options = webdriver.ChromeOptions()

    options.add_argument("--headless=new")



    driver = webdriver.Chrome(

        service=Service(
            ChromeDriverManager().install()
        ),

        options=options

    )



    base_url = "https://books.toscrape.com/"


    current_url = base_url


    all_books = []


    page = 1




    while True:


        print(f"Scraping Page {page}...")


        driver.get(current_url)
        print("Current URL:", driver.current_url)
        print("Page title:", driver.title)


        time.sleep(1)



        books = driver.find_elements(By.CLASS_NAME, "product_pod")
        print("Books found on this page:", len(books))

        for book in books:

            title = (
                book.find_element(By.TAG_NAME, "h3")
                .find_element(By.TAG_NAME, "a")
                .get_attribute("title")
            )

            price = book.find_element(
                By.CLASS_NAME,
                "price_color"
            ).text

            rating = book.find_element(
                By.CLASS_NAME,
                "star-rating"
            ).get_attribute("class")

            availability = "In Stock"
            image = book.find_element(
    By.TAG_NAME,
    "img"
).get_attribute("src")

            all_books.append({

    "title": title,

    "price": price,

    "rating": rating,

    "availability": availability,

    "image": image

})

        next_buttons = driver.find_elements(
            By.CLASS_NAME,
            "next"
        )

        if not next_buttons:
            break

        next_link = next_buttons[0].find_element(
            By.TAG_NAME,
            "a"
        ).get_attribute("href")

        current_url = urljoin(
            current_url,
            next_link
        )

        page += 1

        
    driver.quit()

    print("Books scraped:", len(all_books))

    save_books(all_books)

    print("Books saved successfully")

    return all_books