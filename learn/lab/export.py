"""Build a teaching artifact offline. Never load an untrusted joblib file."""
import sys
import joblib
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier

version = sys.argv[1] if len(sys.argv) > 1 else "v1"
depth = {"v1": 2, "v2": 1}[version]
data = load_iris()
x, test, y, labels = train_test_split(data.data, data.target, test_size=.2,
                                      stratify=data.target, random_state=42)
model = DecisionTreeClassifier(max_depth=depth, random_state=42).fit(x, y)
print(version, "correct", (model.predict(test)==labels).sum(), "of", len(test))
joblib.dump((version, model, data.target_names.tolist()), "iris.joblib")
