import requests
from bs4 import BeautifulSoup
import pandas as pd
import matplotlib.pyplot as plt
import sqlite3
import re

# Step 1: Ambil halaman utama
url = "https://books.toscrape.com/"
response = requests.get(url)
soup = BeautifulSoup(response.text, "html.parser")

# Step 2: Ambil semua blok buku
books = soup.find_all("article", class_="product_pod")

# Step 3: Siapkan list untuk data
titles, prices, availability, ratings = [], [], [], []

# Konversi rating dari teks ke angka
rating_map = {
    "One": 1,
    "Two": 2,
    "Three": 3,
    "Four": 4,
    "Five": 5
}

# Step 4: Loop data buku
for book in books:
    try:
        title = book.h3.a["title"]
        price_raw = book.find("p", class_="price_color").text.strip()
        price = re.sub(r"[^\d.]", "", price_raw)  # Hapus karakter non-angka
        stock = book.find("p", class_="instock availability").text.strip()
        rating_class = book.find("p", class_="star-rating")["class"][1]
        rating = rating_map.get(rating_class, 0)

        titles.append(title)
        prices.append(price)
        availability.append(stock)
        ratings.append(rating)
    except:
        continue  # Lewati jika ada kesalahan parsing

# Step 5: Buat DataFrame
df = pd.DataFrame({
    "Title": titles,
    "Price (GBP)": prices,
    "Availability": availability,
    "Rating": ratings
})

# Step 6: Konversi tipe data dengan try/except
try:
    df["Price (GBP)"] = df["Price (GBP)"].astype(float)
except ValueError:
    print("⚠️ Beberapa harga gagal dikonversi ke float.")

# Step 7: Simpan ke Excel
df.to_excel("books_scraped.xlsx", index=False)
print("✅ Excel berhasil dibuat: books_scraped.xlsx")

# Step 8: Simpan ke SQLite
conn = sqlite3.connect("books_data.db")
df.to_sql("books", conn, if_exists="replace", index=False)
print("✅ Data disimpan di database: books_data.db")

# Step 9: Visualisasi rating
if not df.empty:
    plt.figure(figsize=(8,5))
    df["Rating"].value_counts().sort_index().plot(
        kind="bar", color="mediumseagreen", edgecolor="black"
    )
    plt.title("Distribusi Rating Buku")
    plt.xlabel("Jumlah Bintang")
    plt.ylabel("Jumlah Buku")
    plt.tight_layout()
    plt.savefig("chart_books_rating.png")
    plt.show()
else:
    print("ℹ️ Data kosong, tidak bisa buat grafik.")
