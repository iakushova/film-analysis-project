
import csv
from collections import defaultdict
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt


PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = PROJECT_DIR / "data" / "movies_analysis.csv"
RESULTS_FILE = PROJECT_DIR / "results" / "answers.txt"
CHARTS_DIR = PROJECT_DIR / "charts"


def load_data():
    """Загружает подготовленные данные о фильмах."""
    movies = []

    with open(DATA_FILE, "r", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)

        print("CSV columns:", reader.fieldnames)

        for row in reader:
            for column in [
                "release_year", "runtime", "vote_average",
                "vote_count", "popularity", "budget",
                "revenue", "estimated_profit"
            ]:
                row[column] = float(row[column] or 0)

            movies.append(row)

    return movies


def average(values):
    """Вычисляет среднее значение списка."""
    if not values:
        return 0

    return sum(values) / len(values)


def group_values(movies, group_column, value_column):
    """Собирает числовые значения по группам."""
    groups = defaultdict(list)

    for movie in movies:
        groups[movie[group_column]].append(
            float(movie[value_column])
        )

    return groups


def calculate_averages(groups):
    """Вычисляет среднее значение для каждой группы."""
    result = {}

    for group, values in groups.items():
        result[group] = average(values)

    return result


def compare_two_genres(movies, genre1, genre2):
    """Сравнивает средние рейтинги двух жанров."""
    result = {}

    for genre in [genre1, genre2]:
        ratings = [
            float(movie["vote_average"])
            for movie in movies
            if movie["main_genre"] == genre
        ]

        result[genre] = average(ratings)

    return result


def find_top_group(groups, minimum_count=20):
    """Находит группу с самым высоким средним значением."""
    averages = {}

    for group, values in groups.items():
        if len(values) >= minimum_count:
            averages[group] = average(values)

    if not averages:
        return "Нет данных", 0

    top_group = max(averages, key=averages.get)

    return top_group, averages[top_group]


def numpy_part(movies):
    """Выполняет вычисления с помощью NumPy."""
    ratings = np.array([
        float(movie["vote_average"]) for movie in movies
    ])

    runtime_rating = np.array([
        [float(movie["runtime"]), float(movie["vote_average"])]
        for movie in movies
    ])

    print("\nNUMPY ANALYSIS")
    print("Ratings array shape:", ratings.shape)
    print("Average rating:", np.mean(ratings))
    print("Maximum rating:", np.max(ratings))

    above_average = ratings[ratings > np.mean(ratings)]

    print("Films above average rating:", len(above_average))

    print("\nTwo-dimensional array shape:", runtime_rating.shape)
    print("First 3 rows:")
    print(runtime_rating[:3, :2])


def create_charts(movies, yearly_ratings, genre_ratings):
    """Создаёт четыре графика."""
    CHARTS_DIR.mkdir(exist_ok=True)

    # 1. Линейный график рейтинга по годам
    years = sorted(yearly_ratings)
    ratings = [yearly_ratings[year] for year in years]

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(years, ratings, marker="o")
    ax.set_title("Average movie rating by year")
    ax.set_xlabel("Release year")
    ax.set_ylabel("Average rating")
    ax.grid(True)
    fig.savefig(CHARTS_DIR / "rating_by_year.png")
    plt.close(fig)

    # 2. Столбчатая диаграмма рейтинга по жанрам
    genres = sorted(genre_ratings)
    values = [genre_ratings[genre] for genre in genres]

    fig, ax = plt.subplots(figsize=(12, 6))
    ax.bar(genres, values)
    ax.set_title("Average rating by genre")
    ax.set_xlabel("Genre")
    ax.set_ylabel("Average rating")
    ax.set_ylim(bottom=0)
    ax.tick_params(axis="x", rotation=45)
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "rating_by_genre.png")
    plt.close(fig)

    # 3. Гистограмма рейтингов
    all_ratings = [
        float(movie["vote_average"]) for movie in movies
    ]

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.hist(all_ratings, bins=20, edgecolor="black")
    ax.set_title("Distribution of movie ratings")
    ax.set_xlabel("Rating")
    ax.set_ylabel("Number of films")
    fig.savefig(CHARTS_DIR / "rating_distribution.png")
    plt.close(fig)

    # 4. Диаграмма рассеяния
    runtimes = [
        float(movie["runtime"]) for movie in movies
    ]

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.scatter(runtimes, all_ratings, alpha=0.4)
    ax.set_title("Runtime and movie rating")
    ax.set_xlabel("Runtime (minutes)")
    ax.set_ylabel("Average rating")
    fig.savefig(CHARTS_DIR / "runtime_vs_rating.png")
    plt.close(fig)


def write_answers(movies, yearly_ratings, genre_ratings):
    """Записывает результаты исследования."""
    RESULTS_FILE.parent.mkdir(exist_ok=True)

    ratings = [
        float(movie["vote_average"]) for movie in movies
    ]

    runtimes = [
        float(movie["runtime"]) for movie in movies
    ]

    popularity_groups = group_values(
        movies, "main_genre", "popularity"
    )

    top_popular_genre, top_popularity = find_top_group(
        popularity_groups
    )

    top_rating_genre, top_rating = find_top_group(
        group_values(movies, "main_genre", "vote_average")
    )

    # Определяем название столбца с фильмами
    possible_title_columns = [
        "title", "original_title", "movie_title"
    ]

    title_column = next(
        (
            column for column in possible_title_columns
            if column in movies[0]
        ),
        None
    )

    if title_column is None:
        raise ValueError(
            "Не найден столбец с названием фильма. "
            "Проверь CSV columns в консоли."
        )

    top_movie = max(
        movies,
        key=lambda movie: float(movie["popularity"])
    )

    comedy_drama = compare_two_genres(
        movies, "Comedy", "Drama"
    )

    yearly_counts = defaultdict(int)

    for movie in movies:
        yearly_counts[int(movie["release_year"])] += 1

    valid_years = [
        year for year in yearly_ratings
        if yearly_counts[int(year)] >= 10
    ]

    best_year = max(
        valid_years,
        key=lambda year: yearly_ratings[year]
    ) if valid_years else None

    known_profits = [
        float(movie["estimated_profit"])
        for movie in movies
        if float(movie["budget"]) > 0
        and float(movie["revenue"]) > 0
    ]

    with open(RESULTS_FILE, "w", encoding="utf-8") as file:
        file.write("MOVIE DATA ANALYSIS\n")
        file.write("=" * 40 + "\n\n")

        file.write(f"Number of films: {len(movies)}\n")
        file.write(f"Average rating: {average(ratings):.2f}\n")
        file.write(
            f"Average runtime: {average(runtimes):.2f} minutes\n"
        )

        file.write(
            f"Top-rated genre: {top_rating_genre} "
            f"({top_rating:.2f})\n"
        )

        file.write(
            f"Genre with highest average popularity: "
            f"{top_popular_genre} ({top_popularity:.2f})\n"
        )

        file.write(
            f"Most popular movie: {top_movie[title_column]}\n"
        )

        if best_year is not None:
            file.write(
                f"Year with highest average rating "
                f"(at least 10 films): {best_year}\n"
            )

        file.write("\nComedy and Drama comparison:\n")
        file.write(f"Comedy: {comedy_drama['Comedy']:.2f}\n")
        file.write(f"Drama: {comedy_drama['Drama']:.2f}\n")

        if known_profits:
            file.write(
                f"\nAverage estimated profit: "
                f"{average(known_profits):.2f}\n"
            )

        file.write(
            "\nNote: Estimated profit is revenue minus production "
            "budget, not actual net profit.\n"
        )


def main():
    """Запускает весь анализ."""
    movies = load_data()

    if not movies:
        raise ValueError("В CSV нет данных о фильмах.")

    yearly_groups = group_values(
        movies, "release_year", "vote_average"
    )

    genre_groups = group_values(
        movies, "main_genre", "vote_average"
    )

    yearly_ratings = calculate_averages(yearly_groups)
    genre_ratings = calculate_averages(genre_groups)

    print("\nMOVIE ANALYSIS")
    print("Number of films:", len(movies))
    print("Average rating:", round(average([
        float(movie["vote_average"]) for movie in movies
    ]), 2))

    numpy_part(movies)

    create_charts(movies, yearly_ratings, genre_ratings)
    write_answers(movies, yearly_ratings, genre_ratings)

    print("\nAnalysis completed!")
    print("Results saved to:", RESULTS_FILE)
    print("Charts saved to:", CHARTS_DIR)


if __name__ == "__main__":
    main()