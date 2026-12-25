import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import KFold,cross_val_score
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.tree import DecisionTreeRegressor
from sklearn.metrics import mean_absolute_error,mean_squared_error,root_mean_squared_error,r2_score
import joblib
df = pd.read_csv("food_waste_dataset.csv")

# Display dataset information
print("Dataset Shape:", df.shape)

print("\nFirst 5 Records:")
print(df.head())

print("\nColumn Names:")
print(df.columns.tolist())

print("\nDataset Information:")
print(df.info())

print("\nthe null vaalues:")
print(df.isnull().sum())

print("\nthe duplicate values:")
print(df.duplicated().sum())

print("\nStatistical Summary:")
print(df.describe())

empty_columns = ["Shelf_Life_Days","Storage_Temperature","Daily_Demand"]

for col in empty_columns:
    df[col] = df[col].fillna(df[col].median())

df['Weather'] = df["Weather"].fillna(df["Weather"].mode()[0])

print(df.isnull().sum())


correlation_feature = ["Purchase_Quantity","Units_Sold","Remaining_Stock","Shelf_Life_Days","Storage_Temperature","Daily_Demand","Waste_Quantity"]

correlation_matrix = df[correlation_feature].corr()
print(correlation_matrix)

""" 
plt.figure(figsize=(8,5))
sns.heatmap(correlation_matrix,
            annot=True,
            cmap="RdBu_r",
            fmt=".2f",
            linewidths=3,
            linecolor="white",
            center=0,
            cbar_kws={"label" : "Correlation"},
            #Vmin =1,
            #Vmax =1
            )
ax = plt.gca()
ax.set_facecolor("#111F3D")

plt.title("Correlation heatmap betwenn all numerical sales data columns")
plt.tight_layout()
plt.show() """

#traning the random forest regression model

X = df[[
    "Business_Type",
    "Food_Category",
    "Purchase_Quantity",
    "Units_Sold",
    "Remaining_Stock",
    "Shelf_Life_Days",
    "Storage_Temperature",
    "Daily_Demand",
    "Promotion",
    "Weather" 
]]

y = df["Waste_Quantity"]
print(X.shape)

categorial_column = ["Business_Type","Food_Category","Promotion","Weather"]

numerical_column = [
    "Purchase_Quantity",
    "Units_Sold",
    "Remaining_Stock",
    "Shelf_Life_Days",
    "Storage_Temperature",
    "Daily_Demand",
]

categorial_pipeline = Pipeline([
    ("imputer",SimpleImputer(strategy="most_frequent")),
    ("encoding",OneHotEncoder(handle_unknown="ignore"))
])

numerical_pipeline = Pipeline([
    ("imputer",SimpleImputer(strategy="median"))
])


preprocessor = ColumnTransformer(
    transformers = [
        ("encoding",categorial_pipeline,categorial_column),
        ("numerical",numerical_pipeline,numerical_column)
    ]
)

X_train,X_test,y_train,y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42
)

X_train_encoded = preprocessor.fit_transform(X_train)
X_test_encoded = preprocessor.transform(X_test)

print("X_train:", X_train.shape)
print("X_test:", X_test.shape)
print("y_train:", y_train.shape)
print("y_test:", y_test.shape)

print("X_train_encoded:", X_train_encoded.shape)
print("X_test_encoded:", X_test_encoded.shape)

#model training
model = RandomForestRegressor()

model.fit(X_train_encoded,y_train)

y_pred = model.predict(X_test_encoded)

#Evaluating the models acccuracy,errors to verify the predicted selling price 

#Mean absolute error
mae = mean_absolute_error(y_test,y_pred)
print(f"Mean Absolute error:- {mae:.2f}")

#Mean squared Error
mse = mean_squared_error(y_test,y_pred)
print(f"Mean Squared error:- {mse:.2f}")

#Root mean squared error
rmse = root_mean_squared_error(y_test,y_pred)
print(f"Root Mean Squared error:- {rmse:.2f}")

#r-squared 
r2 = r2_score(y_test,y_pred)
print(f"R2:- {r2:.2f}")

y_train_pred = model.predict(X_train_encoded)
print("Traning R2:-",r2_score(y_train,y_train_pred))
print("Traning R2:-",r2_score(y_test,y_pred))

#testing with other model
dt_model = DecisionTreeRegressor(
    max_depth=10,
    random_state=42
)

dt_model.fit(X_train_encoded, y_train)

dt_pred = dt_model.predict(X_test_encoded)

print("Decision Tree R2:", r2_score(y_test, dt_pred))
print("Decision Tree MAE:", mean_absolute_error(y_test, dt_pred))

#cross validation
cv = KFold(
    n_splits=5,
    shuffle=True,
    random_state=42
)

cv1_model = RandomForestRegressor(random_state=42,max_depth=8)

scores = cross_val_score(
    cv1_model,
    X_train_encoded,
    y_train,
    cv=cv,
    scoring= "r2"
)

print("Accuracy of each fold:- ",scores)
print("Mean of cv:- ",scores.mean())
print("Standaerd deviation:- ",scores.std())
print()
print("-----------------------")

user_input = pd.DataFrame([{
    "Business_Type": "Supermarket",
    "Food_Category": "Dairy",
    "Purchase_Quantity": 200,
    "Units_Sold": 150,
    "Remaining_Stock": 50,
    "Shelf_Life_Days": 5,
    "Storage_Temperature": 4,
    "Daily_Demand": 160,
    "Promotion": "Yes",
    "Weather": "Rainy"
}])

process_input = preprocessor.transform(user_input)

predict_input = model.predict(process_input)

print(predict_input)

joblib.dump(model,"waste_management.pkl")
joblib.dump(preprocessor,"preprocessor.pkl")

print(df.columns)
print(df['Business_Type'].unique())
print(df['Food_Category'].unique())

print(df.groupby("Food_Category")[
    ["Purchase_Quantity", "Units_Sold", "Remaining_Stock"]
].describe())

print(
    df.groupby("Food_Category")[
        ["Purchase_Quantity", "Units_Sold", "Remaining_Stock"]
    ].mean().round(2)
)

print(
    df.groupby("Food_Category")["Waste_Quantity"]
    .describe()
    .round(2)
)

print(df['Weather'].unique())
print(df['Promotion'].unique())
print(df['Promotion'].dtype)