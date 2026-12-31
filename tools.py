from typing import Optional

from langchain_core.tools import tool
from database import get_connection

@tool
def search_food(
    dietary_type: Optional[str] = None,
    category: Optional[str] = None,
    max_price: Optional[float] = None,
    min_protein: Optional[float] = None,
    max_calories: Optional[float] = None,
    max_fat: Optional[float] = None,
    min_fibre: Optional[float] = None
):
    """
    Search for food items in the database using structured 
    filters such as dietary type, category, price, and nutritional values.
    Returns matching food items with their details.
    """  

    query = """
        SELECT fi.food_id, fi.food_name, r.restaurant_name, fi.description,
        fi.category, fi.dietary_type, fi.price, fi.calories, fi.protein, fi.carbohydrates,
        fi.fat, fi.fibre
        FROM food_items fi
        JOIN restaurants r ON fi.restaurant_id = r.restaurant_id
    """

    conditions = []
    params = []

    if dietary_type:
        conditions.append("fi.dietary_type LIKE ?")
        params.append(f"%{dietary_type}%")

    if category:
        conditions.append("fi.category LIKE ?")
        params.append(f"%{category}%")

    if max_price is not None:
        if not 0 < max_price:
            return {"error": "Max price must be greater than 0."}

        conditions.append("fi.price <= ?")
        params.append(max_price)

    if min_protein is not None:
        if not 0 < min_protein:
            return {"error": "Min protein must be greater than 0."}

        conditions.append("fi.protein >= ?")
        params.append(min_protein)

    if max_calories is not None:
        if not 0 < max_calories:
            return {"error": "Max calories must be greater than 0."}

        conditions.append("fi.calories <= ?")
        params.append(max_calories)

    if max_fat is not None:
        if not 0 < max_fat:
            return {"error": "Max fat must be greater than 0."}

        conditions.append("fi.fat <= ?")
        params.append(max_fat)

    if min_fibre is not None:
        if not 0 < min_fibre:
            return {"error": "Min fibre must be greater than 0."}

        conditions.append("fi.fibre >= ?")
        params.append(min_fibre)

    if conditions:
        query += " WHERE " + " AND ".join(conditions)

    query += " ORDER BY fi.price ASC"

    try:
        with get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute(query, params)

            rows = cursor.fetchall()
            columns = [description[0] for description in cursor.description]

            results = [
                dict(zip(columns, row))
                for row in rows
            ]

            return results if results else {
                "message": "No matching food items found."
            }

    except Exception as e:
        return {"error": f"Food search failed: {str(e)}"}
