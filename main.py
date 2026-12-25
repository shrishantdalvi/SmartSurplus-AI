# main.py

import joblib
import pandas as pd

from typing import Literal
from fastapi import FastAPI
from pydantic import BaseModel, Field

from recommendation import recommend_waste_management


app = FastAPI()

# Load trained ML files
model = joblib.load("waste_management.pkl")
preprocessor = joblib.load("preprocessor.pkl")


# Common recommendation input
class WasteManagementInput(BaseModel):

    food_type: Literal[
        "Raw Food",
        "Cooked Food",
        "Packaged Food",
        "Dairy Products",
        "Fruits and Vegetables"
    ]

    food_safe: bool

    days_to_expiry: int | None = None

    # Pricing information
    unit: Literal[
        "kg", "grams", "litre", "ml", "per plate", "pack"
    ] | None = None

    cost_per_unit: float | None = Field(default=None, gt=0)

    selling_price_per_unit: float | None = Field(default=None, gt=0)

    # Cooked food safety information
    storage_safe: bool | None = None

    hours_since_preparation: float | None = Field(
        default=None, ge=0
    )

   

# Prediction input
class SmartSurplusInput(BaseModel):

    Business_Type: str
    Food_Category: str
    Purchase_Quantity: float
    Units_Sold: float
    Remaining_Stock: float
    Shelf_Life_Days: float
    Storage_Temperature: float
    Daily_Demand: float
    Promotion: str
    Weather: str


# Common recommendation function
def get_recommendations(data):

    return recommend_waste_management(
        food_type=data.food_type,
        food_safe=data.food_safe,
        days_to_expiry=data.days_to_expiry,
        unit=data.unit,
        cost_per_unit=data.cost_per_unit,
        selling_price_per_unit=data.selling_price_per_unit,
        storage_safe=data.storage_safe,
        hours_since_preparation=data.hours_since_preparation,
        
    )


# OPTION 1: Waste prediction + recommendations
@app.post("/predict")
def predict_waste(data: SmartSurplusInput):

    input_df = pd.DataFrame([{
        "Business_Type": data.Business_Type,
        "Food_Category": data.Food_Category,
        "Purchase_Quantity": data.Purchase_Quantity,
        "Units_Sold": data.Units_Sold,
        "Remaining_Stock": data.Remaining_Stock,
        "Shelf_Life_Days": data.Shelf_Life_Days,
        "Storage_Temperature": data.Storage_Temperature,
        "Daily_Demand": data.Daily_Demand,
        "Promotion": data.Promotion,
        "Weather": data.Weather
    }])

    transformed_data = preprocessor.transform(input_df)

    predicted_waste = model.predict(transformed_data)[0]

    return {
        "predicted_waste": round(float(predicted_waste), 2)
    }

# OPTION 2: Direct waste management
@app.post("/waste-management")
def direct_waste_management(data: WasteManagementInput):

    recommendation_result = get_recommendations(data)

    return {
        "waste_management": recommendation_result
    }