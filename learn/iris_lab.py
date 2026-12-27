"""Run from the extracted course folder with python iris_lab.py."""
import json
from pathlib import Path
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier, export_text
from sklearn.metrics import confusion_matrix

iris = load_iris()
X_train, X_test, y_train, y_test = train_test_split(
    iris.data, iris.target, stratify=iris.target, test_size=0.2, random_state=42
)
runs = []
for depth in (1, 2, 3):
    model = DecisionTreeClassifier(max_depth=depth, random_state=42)
    model.fit(X_train, y_train)
    predictions = model.predict(X_test)
    print("Depth", depth, "correct", (predictions == y_test).sum(), "of", len(y_test))
    print(confusion_matrix(y_test, predictions))
    print(export_text(model, feature_names=iris.feature_names))
    tree = model.tree_
    runs.append(dict(features=tree.feature.tolist(), cuts=tree.threshold.tolist(),
                     left=tree.children_left.tolist(), right=tree.children_right.tolist(),
                     labels=tree.value[:, 0].argmax(axis=1).tolist(), predicted=predictions.tolist()))

payload = dict(runs=runs, rows=X_test.tolist(), truth=y_test.tolist(),
               names=iris.target_names.tolist(), fields=iris.feature_names)
folder = Path(__file__).parent
template = (folder / "study-template.txt").read_text(encoding="utf8")
(folder / "start.html").write_text(template.replace("LAB_DATA", json.dumps(payload)), encoding="utf8")

