import json
from pathlib import Path

from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings

from database import get_connection

# Configuration

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "seed_data.json"
CHROMA_PATH = BASE_DIR / "Agent_247_KB"

COLLECTION_NAME = "agent247_food_knowledge"

EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

# Load data
def load_seed_data():
    with open(DATA_PATH, "r", encoding = "utf-8") as file:
        return json.load(file)

# Seed SQLite
def seed_sqlite(data):
    with get_connection() as conn:
        
        # Restaurants
        conn.executemany(
            """
            INSERT INTO restaurants
            (restaurant_id, restaurant_name, location)
            VALUES (?, ?, ?)
            ON CONFLICT(restaurant_id) DO UPDATE SET
                restaurant_name = excluded.restaurant_name,
                location = excluded.location
            """,
            [
                (
                    r["restaurant_id"],
                    r["restaurant_name"],
                    r["location"]
                )
                for r in data["restaurants"]
            ]
        )

        # Food items
        conn.executemany(
            """
            INSERT INTO food_items
            (
                food_id, restaurant_id, food_name, description,
                category, dietary_type, price, calories,
                protein, carbohydrates, fat, fibre
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(food_id) DO UPDATE SET
                restaurant_id = excluded.restaurant_id,
                food_name = excluded.food_name,
                description = excluded.description,
                category = excluded.category,
                dietary_type = excluded.dietary_type,
                price = excluded.price,
                calories = excluded.calories,
                protein = excluded.protein,
                carbohydrates = excluded.carbohydrates,
                fat = excluded.fat,
                fibre = excluded.fibre
            """,
            [
                (
                    f["food_id"],
                    f["restaurant_id"],
                    f["food_name"],
                    f["description"],
                    f["category"],
                    f["dietary_type"],
                    f["price"],
                    f["calories"],
                    f["protein"],
                    f["carbohydrates"],
                    f["fat"],
                    f["fibre"]
                )
                for f in data["food_items"]
            ]
        )

        # Food reviews
        conn.executemany(
            """
            INSERT INTO food_reviews
            (review_id, food_id, review_text, rating, source)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT (review_id) DO UPDATE SET
                food_id = excluded.food_id,
                review_text = excluded.review_text,
                rating = excluded.rating,
                source = excluded.source
            """,
            [
                (
                    r["review_id"],
                    r["food_id"],
                    r["review_text"],
                    r["rating"],
                    r["source"]
                )
                for r in data["food_reviews"]
            ]
        )

    print("SQLite seeded successfully!")

# Seed ChromaDB
def seed_chromadb(data, embeddings_model):
    documents = []
    ids = []
    metadatas = []

    food_lookup = {
        f["food_id"]: f for f in data["food_items"]
    }

    restaurant_lookup = {
        r["restaurant_id"]: r for r in data["restaurants"]
    }

    # Food descriptions
    for food in data["food_items"]:
        restaurant = restaurant_lookup[food["restaurant_id"]]

        documents.append(food["description"])
        ids.append(str(food["food_id"]))

        metadata = {
            "food_id": food["food_id"],
            "restaurant_id": food["restaurant_id"],
            "restaurant_name": restaurant["restaurant_name"],
            "document_type": "food_description",
            "category": food["category"],
            "dietary_type": food["dietary_type"]
        }

        metadatas.append(metadata)

    # Customer reviews
    for review in data["food_reviews"]:
        food = food_lookup[review["food_id"]]
        restaurant = restaurant_lookup[food["restaurant_id"]]

        documents.append(review["review_text"])
        ids.append(str(review["review_id"]))

        metadata = {
            "food_id": food["food_id"],
            "review_id": review["review_id"],
            "restaurant_id": food["restaurant_id"],
            "restaurant_name": restaurant["restaurant_name"],
            "document_type": "review",
            "category": food["category"],
            "dietary_type": food["dietary_type"]
        }

        if review["rating"] is not None:
            metadata["rating"] = review["rating"]

        if review["source"] is not None:
            metadata["source"] = review["source"]

        metadatas.append(metadata)

    # Initialize ChromaDB
    vector_db = Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function = embeddings_model,
        persist_directory = str(CHROMA_PATH),
        collection_metadata = {"hnsw:space": "cosine"}
    )

    # Insert or update documents
    vector_db._collection.upsert(
        ids = ids,
        documents = documents,
        metadatas = metadatas
    )

    print(
        f"ChromaDB seeded successfully! "
        f"Documents: {vector_db._collection.count()}"
    )

def main():
    print("\nStarting data seeding...\n")

    data = load_seed_data()

    embeddings_model = HuggingFaceEmbeddings(
        model_name = EMBEDDING_MODEL,
        model_kwargs = {"device": "mps"}
    )

    seed_sqlite(data)
    seed_chromadb(data, embeddings_model)

    print("\nData seeding completed!")

    print(f"Restaurants: {len(data['restaurants'])}")
    print(f"Food items: {len(data['food_items'])}")
    print(f"Food reviews: {len(data['food_reviews'])}")


if __name__ == "__main__":
    main()
