from flask import Flask, render_template, request, jsonify, send_file
from config import Config
from database import create_table, get_connection

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)

from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.units import inch

from datetime import datetime
from scraper import scrape_books
import os
import csv
import io


app = Flask(
    __name__,
    static_folder="templates/static",
    template_folder="templates"
)


print("Current folder:", os.getcwd())
print("Static exists:", os.path.exists("static"))

if os.path.exists("static"):
    print(os.listdir("static"))


app.config.from_object(Config)

create_table()
# -------------------------
# Dashboard Page
# -------------------------

@app.route("/")
def dashboard():

    return render_template("dashboard.html")


# -------------------------
# Books Page
# -------------------------

@app.route("/books")
def books():

    return render_template("books.html")


@app.route("/analytics")
def analytics():

    return render_template("analytics.html")
# -------------------------
# Fetch Books API
# Search + Filter + Pagination
# -------------------------
@app.route("/api/books")
def get_books():

    page = int(request.args.get("page", 1))
    limit = 9

    search = request.args.get("search", "")
    rating = request.args.get("rating", "")
    price = request.args.get("price", "")

    offset = (page - 1) * limit

    conn = get_connection()
    cursor = conn.cursor()

    query = """
    SELECT *
    FROM books
    WHERE title LIKE ?
    """

    params = [f"%{search}%"]

    if rating:
        query += """
        AND rating LIKE ?
        """
        params.append(f"%{rating}%")

    if price == "low":
        query += """
        ORDER BY CAST(REPLACE(price,'£','') AS FLOAT) ASC
        """
    elif price == "high":
        query += """
        ORDER BY CAST(REPLACE(price,'£','') AS FLOAT) DESC
        """
    else:
        query += """
        ORDER BY id ASC
        """

    query += """
    LIMIT ? OFFSET ?
    """

    params.extend([limit, offset])

    cursor.execute(query, params)
    books = cursor.fetchall()

    # Count total books after filters
    count_query = """
    SELECT COUNT(*)
    FROM books
    WHERE title LIKE ?
    """

    count_params = [f"%{search}%"]

    if rating:
        count_query += """
        AND rating LIKE ?
        """
        count_params.append(f"%{rating}%")

    cursor.execute(count_query, count_params)
    total = cursor.fetchone()[0]

    conn.close()

    return jsonify({
        "data": [dict(book) for book in books],
        "page": page,
        "total_pages": (total + limit - 1) // limit
    })
    
    # -------------------------
# Analytics API
# -------------------------
@app.route("/api/analytics")
def analytics_data():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT COUNT(*) FROM books"
    )
    total_books = cursor.fetchone()[0]

    cursor.execute("""
        SELECT AVG(
            CAST(REPLACE(price,'£','') AS FLOAT)
        )
        FROM books
    """)
    avg_price = cursor.fetchone()[0]

    cursor.execute("""
        SELECT MIN(
            CAST(REPLACE(price,'£','') AS FLOAT)
        )
        FROM books
    """)
    min_price = cursor.fetchone()[0]

    cursor.execute("""
        SELECT MAX(
            CAST(REPLACE(price,'£','') AS FLOAT)
        )
        FROM books
    """)
    max_price = cursor.fetchone()[0]
    cursor.execute("""
    SELECT SUM(
    CAST(REPLACE(price,'£','') AS FLOAT)
    )
    FROM books
    """)
    collection_value = cursor.fetchone()[0]

    cursor.execute("""
        SELECT rating, COUNT(*) as count
        FROM books
        GROUP BY rating
    """)
    ratings = cursor.fetchall()

    cursor.execute("""
        SELECT price
        FROM books
    """)
    prices = cursor.fetchall()

    price_ranges = {
        "£0-20": 0,
        "£20-40": 0,
        "£40-60": 0,
        "£60+": 0
    }

    for item in prices:

        value = float(item["price"].replace("£", ""))

        if value <= 20:
            price_ranges["£0-20"] += 1

        elif value <= 40:
            price_ranges["£20-40"] += 1

        elif value <= 60:
            price_ranges["£40-60"] += 1

        else:
            price_ranges["£60+"] += 1

    conn.close()



    return jsonify({


        "total_books": total_books,


        "avg_price":
        round(avg_price,2)
        if avg_price else 0,
        "min_price":
        round(min_price,2)
        if min_price else 0,

        "max_price":
        round(max_price,2)
        if max_price else 0,
        "collection_value":
        round(collection_value,2)
        if collection_value else 0,

        "price_range":
        round(max_price - min_price,2)
        if max_price and min_price else 0,



        "categories":
        [
            row["rating"]
            for row in ratings
        ],



        "counts":
        [
            row["count"]
            for row in ratings
        ],



        "price_labels":
        list(price_ranges.keys()),



        "price_counts":
        list(price_ranges.values())

    })

# CSV Export
# -------------------------

@app.route("/export")
def export_books():


    conn = get_connection()
    cursor = conn.cursor()


    cursor.execute(
        """
        SELECT *
        FROM books
        """
    )


    rows = cursor.fetchall()


    conn.close()



    output = io.StringIO()

    writer = csv.writer(output)



    writer.writerow(
        [
            column[0]
            for column in cursor.description
        ]
    )


    for row in rows:

        writer.writerow(row)



    output.seek(0)



    return send_file(

        io.BytesIO(
            output.getvalue()
            .encode()
        ),

        mimetype="text/csv",

        as_attachment=True,

        download_name=
        "smartbook_export.csv"

    )




# -------------------------
# Health Check
# -------------------------

@app.route("/status")
def status():

    return jsonify(
        {
            "status":
            "SmartBook Analytics Pro Running"
        }
    )
  # -------------------------
# Dashboard API
# -------------------------

@app.route("/api/dashboard")
def dashboard_data():

    conn = get_connection()

    cursor = conn.cursor()


    cursor.execute(
        "SELECT COUNT(*) FROM books"
    )

    total_books = cursor.fetchone()[0]



    cursor.execute(
        """
        SELECT AVG(
        CAST(REPLACE(price,'£','')
        AS FLOAT)
        )
        FROM books
        """
    )

    avg_price = cursor.fetchone()[0]



    cursor.execute(
        """
        SELECT *
        FROM books
        ORDER BY id ASC
        LIMIT 5
        """
    )

    books = cursor.fetchall()
    cursor.execute("""
    SELECT rating, COUNT(*) AS total
    FROM books
    GROUP BY rating
     """)

    rating_data = cursor.fetchall()
     

    conn.close()



    return jsonify({

        "total_books": total_books,


        "avg_price":
        round(avg_price,2)
        if avg_price else 0,


        "recent_books":
        [
            dict(book)
            for book in books
        ],
        "ratings": [
        row["rating"]
        for row in rating_data
    ],

    "rating_counts": [
        row["total"]
        for row in rating_data
    ]

    })
    # ==========================
# Export CSV
# ==========================

@app.route("/export/csv")
def export_csv():


    conn = get_connection()

    cursor = conn.cursor()


    cursor.execute(
        "SELECT * FROM books"
    )


    books = cursor.fetchall()


    conn.close()



    output = io.StringIO()


    writer = csv.writer(output)



    writer.writerow(
        [
            "ID",
            "Title",
            "Price",
            "Rating",
            "Availability"
        ]
    )



    for book in books:


        writer.writerow(

            [

            book["id"],

            book["title"],

            book["price"],

            book["rating"],

            book["availability"]

            ]

        )



    output.seek(0)



    return send_file(

        io.BytesIO(
            output.getvalue().encode()
        ),

        mimetype="text/csv",

        as_attachment=True,

        download_name="smartbook_books.csv"

    )






# ==========================
# Export Excel
# ==========================

@app.route("/export/excel")
def export_excel():


    import pandas as pd


    conn = get_connection()


    df = pd.read_sql_query(

        "SELECT * FROM books",

        conn

    )


    conn.close()



    file = io.BytesIO()


    df.to_excel(

        file,

        index=False

    )


    file.seek(0)



    return send_file(

        file,

        download_name="smartbook_books.xlsx",

        as_attachment=True

    )
    # ==========================
# Export PDF Report
# ==========================

@app.route("/export/pdf")
def export_pdf():

    file = io.BytesIO()

    doc = SimpleDocTemplate(file)

    styles = getSampleStyleSheet()

    content = []

    conn = get_connection()
    cursor = conn.cursor()

    # Dashboard Summary
    cursor.execute("SELECT COUNT(*) FROM books")
    total_books = cursor.fetchone()[0]

    cursor.execute("""
        SELECT AVG(
        CAST(REPLACE(price,'£','') AS FLOAT))
        FROM books
    """)
    avg_price = cursor.fetchone()[0]

    cursor.execute("""
        SELECT rating, COUNT(*)
        FROM books
        GROUP BY rating
        ORDER BY rating DESC
    """)
    ratings = cursor.fetchall()

    # Fetch all books
    cursor.execute("""
        SELECT id,title,price,rating,availability
        FROM books
        ORDER BY id
    """)
    books = cursor.fetchall()

    conn.close()

    # -----------------------
    # Title
    # -----------------------

    content.append(
        Paragraph(
            "SmartBook Analytics Report",
            styles["Title"]
        )
    )

    content.append(Spacer(1,20))

    content.append(
        Paragraph(
            f"Generated : {datetime.now().strftime('%d %B %Y %I:%M %p')}",
            styles["Normal"]
        )
    )

    content.append(Spacer(1,15))

    content.append(
        Paragraph(
            f"<b>Total Books :</b> {total_books}",
            styles["Normal"]
        )
    )

    content.append(
        Paragraph(
            f"<b>Average Price :</b> £{round(avg_price,2)}",
            styles["Normal"]
        )
    )

    content.append(
        Paragraph(
            "<b>Database Status :</b> Connected ✅",
            styles["Normal"]
        )
    )

    content.append(
        Paragraph(
            "<b>Scraper Status :</b> Online ✅",
            styles["Normal"]
        )
    )

    content.append(Spacer(1,20))

    content.append(
        Paragraph(
            "Rating Distribution",
            styles["Heading2"]
        )
    )

    for rating,count in ratings:

        stars = rating.replace("star-rating ","")

        content.append(
            Paragraph(
                f"{stars} : {count} books",
                styles["Normal"]
            )
        )

    content.append(Spacer(1,25))

    content.append(
        Paragraph(
            "Technology Stack",
            styles["Heading2"]
        )
    )

    tech = [
        "Python",
        "Flask",
        "SQLite",
        "Selenium",
        "HTML",
        "CSS",
        "JavaScript",
        "Chart.js"
    ]

    for t in tech:
        content.append(
            Paragraph(f"• {t}", styles["Normal"])
        )

    content.append(Spacer(1,30))

    content.append(
        Paragraph(
            "Complete Book Dataset",
            styles["Heading1"]
        )
    )

    content.append(Spacer(1,15))

    # -----------------------
    # Table
    # -----------------------

    table_data = [
        [
            "ID",
            "Title",
            "Price",
            "Rating",
            "Availability"
        ]
    ]

    for book in books:

        table_data.append([

    str(book["id"]),

    Paragraph(book["title"], styles["BodyText"]),

    book["price"],

    book["rating"].replace("star-rating ", ""),

    book["availability"]

])

    table = Table(
        table_data,
        colWidths=[35,260,55,65,85]
    )

    table.setStyle(

        TableStyle([

            ("BACKGROUND",(0,0),(-1,0),colors.darkblue),

            ("TEXTCOLOR",(0,0),(-1,0),colors.white),

            ("GRID",(0,0),(-1,-1),1,colors.grey),

            ("FONTNAME",(0,0),(-1,0),"Helvetica-Bold"),

            ("BOTTOMPADDING",(0,0),(-1,0),8),

            ("BACKGROUND",(0,1),(-1,-1),colors.beige),

            ("FONTSIZE",(0,0),(-1,-1),8),

            ("VALIGN",(0,0),(-1,-1),"MIDDLE"),

        ])

    )

    content.append(table)

    doc.build(content)

    file.seek(0)

    return send_file(
        file,
        as_attachment=True,
        download_name="SmartBook_Report.pdf",
        mimetype="application/pdf"
    )
    # ==========================
# Run Scraper From Dashboard
# ==========================

@app.route("/run-scraper")
def run_scraper():
    books = scrape_books()

    print("Returned books:", len(books))

    return jsonify({
       "status": "completed",
       "books_added": len(books),
       "time": str(datetime.now())
    })
@app.route("/api/top-expensive")
def top_expensive():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT title, price, image
        FROM books
        ORDER BY CAST(REPLACE(price,'£','') AS FLOAT) DESC
        LIMIT 10
    """)

    books = cursor.fetchall()

    conn.close()

    return jsonify([
        dict(book)
        for book in books
    ])  
    

if __name__ == "__main__":

    app.run(
        debug=True
    )
