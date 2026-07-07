import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
from sklearn.ensemble import RandomForestClassifier
import pickle


# dataset load 
data = pd.read_csv("diabetes.csv", header=None)

# column names set 
data.columns = [
    "Pregnancies", "Glucose", "BloodPressure", "SkinThickness",
    "Insulin", "BMI", "DiabetesPedigreeFunction", "Age", "Outcome"
]

# first 5 rows 
print("First 5 rows:")
print(data.head())

# dataset shape
print("\nDataset shape:")
print(data.shape)

# zero values check
print("\nZero values count:")
print((data == 0).sum())


# 🔥 DATA CLEANING
cols = ["Glucose", "BloodPressure", "SkinThickness", "Insulin", "BMI"]

for col in cols:
    data[col] = data[col].replace(0, data[col].mean())

print("\nAfter cleaning:")
print((data == 0).sum())


print("\nDataset info:")
print(data.describe())


# 🔥 FEATURES & TARGET
X = data.drop("Outcome", axis=1)
y = data["Outcome"]


# 🔥 TRAIN TEST SPLIT
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)


# 🔥 LOGISTIC REGRESSION
lr_model = LogisticRegression(max_iter=1000)
lr_model.fit(X_train, y_train)

y_pred = lr_model.predict(X_test)

lr_accuracy = accuracy_score(y_test, y_pred) * 100

print("\nLogistic Regression Accuracy: {:.2f}%".format(lr_accuracy))


# 🔥 RANDOM FOREST (FINAL MODEL)
rf_model = RandomForestClassifier()
rf_model.fit(X_train, y_train)

rf_pred = rf_model.predict(X_test)

rf_accuracy = accuracy_score(y_test, rf_pred) * 100

print("Random Forest Accuracy: {:.2f}%".format(rf_accuracy))


# 🔥 CHOOSE BEST MODEL (we use Random Forest)
final_accuracy = rf_accuracy

print("\nFinal Model Accuracy (used in project): {:.2f}%".format(final_accuracy))


# 🔥 SAVE MODEL
with open("model.pkl", "wb") as f:
    pickle.dump(rf_model, f)

print("\nModel saved successfully!")


# 🔥 TEST MODEL
with open("model.pkl", "rb") as f:
    loaded_model = pickle.load(f)

sample = [[2, 120, 70, 20, 79, 25.0, 0.5, 30]]
test_pred = loaded_model.predict(sample)

print("\nSample Prediction:", test_pred)