-- Enable foreign key constraints
PRAGMA foreign_keys = ON;

-- =========================================
-- TABLE 1: RESTAURANTS
-- =========================================
CREATE TABLE IF NOT EXISTS restaurants (
    restaurant_id INTEGER PRIMARY KEY AUTOINCREMENT,
    restaurant_name TEXT NOT NULL,
    location TEXT NOT NULL
);

-- =========================================
-- TABLE 2: FOOD ITEMS
-- =========================================
CREATE TABLE IF NOT EXISTS food_items (
    food_id INTEGER PRIMARY KEY,
    
    restaurant_id INTEGER NOT NULL,
    
    food_name TEXT NOT NULL,
    description TEXT NOT NULL,
    category TEXT NOT NULL,
    dietary_type TEXT NOT NULL,

    price REAL CHECK (price > 0),

    calories REAL CHECK (calories >= 0),
    protein REAL CHECK (protein >= 0),
    carbohydrates REAL CHECK (carbohydrates >= 0),
    fat REAL CHECK (fat >= 0),
    fibre REAL CHECK (fibre >= 0),

    FOREIGN KEY (restaurant_id)
        REFERENCES restaurants (restaurant_id)
        ON DELETE CASCADE
);

-- =========================================
-- TABLE 3: FOOD REVIEWS
-- =========================================
CREATE TABLE IF NOT EXISTS food_reviews (
    review_id INTEGER PRIMARY KEY AUTOINCREMENT,
    food_id INTEGER NOT NULL,

    review_text TEXT NOT NULL,
    rating REAL CHECK (rating >= 0 AND rating <= 5),
    source TEXT,

    FOREIGN KEY (food_id) 
        REFERENCES food_items (food_id)
        ON DELETE CASCADE
);
