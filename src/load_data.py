import csv
import json
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = PROJECT_DIR / "data" / "source.csv"
OUTPUT_FILE = PROJECT_DIR / "data" / "movies_analysis.csv"


def get_main_genre(genres_text):
    """Returns the first movie genre."""
    try:
        genres = json.loads(genres_text)
        if genres:
            return genres[0]["name"]
    except (json.JSONDecodeError, TypeError):
        pass

    return "Unknown"


def get_release_parts(date_text):
    """Returns release year and month."""
    try:
        year, month, day = date_text.split("-")
        return int(year), int(month)
    except (ValueError, AttributeError):
        return 0, 0


def load_movies():
    """Reads and prepares movie data."""
    movies = []

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for row in reader:
            year, month = get_release_parts(row["release_date"])

            try:
                runtime = float(row["runtime"] or 0)
                rating = float(row["vote_average"] or 0)
                vote_count = int(float(row["vote_count"] or 0))
                popularity = float(row["popularity"] or 0)
                budget = float(row["budget"] or 0)
                revenue = float(row["revenue"] or 0)
            except (ValueError, TypeError):
                continue

            if year == 0 or runtime <= 0 or rating <= 0:
                continue

            estimated_profit = 0
            if budget > 0 and revenue > 0:
                estimated_profit = revenue - budget

            movie = {
                "title": row["title"],
                "main_genre": get_main_genre(row["genres"]),
                "release_year": year,
                "release_month": month,
                "runtime": runtime,
                "vote_average": rating,
                "vote_count": vote_count,
                "popularity": popularity,
                "budget": budget,
                "revenue": revenue,
                "estimated_profit": estimated_profit
            }

            movies.append(movie)

    return movies


def save_movies(movies):
    """Saves prepared data to a new CSV."""
    fieldnames = [
        "title", "main_genre", "release_year", "release_month",
        "runtime", "vote_average", "vote_count", "popularity",
        "budget", "revenue", "estimated_profit"
    ]

    with open(OUTPUT_FILE, "w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(movies)


if __name__ == "__main__":
    movies = load_movies()
    save_movies(movies)

    print("Data loading completed!")
    print("Number of films:", len(movies))
    print("Saved file:", OUTPUT_FILE)
