import mlflow
import mlflow.sklearn
from sklearn.datasets import load_iris
from sklearn.metrics import accuracy_score, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier

mlflow.set_tracking_uri("http://127.0.0.1:5050")
mlflow.set_experiment("iris-handoff")
X, y = load_iris(as_frame=True, return_X_y=True)
train, valid, train_y, valid_y = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
for depth in [1, 2]:
    with mlflow.start_run(run_name=f"depth-{depth}") as run:
        model = DecisionTreeClassifier(max_depth=depth, random_state=42)
        model.fit(train, train_y)
        pred = model.predict(valid)
        mlflow.log_params({"max_depth": depth, "split_seed": 42})
        mlflow.set_tag("dataset", "sklearn-iris")
        mlflow.log_metric("validation_accuracy", accuracy_score(valid_y, pred))
        matrix = confusion_matrix(valid_y, pred)
        mlflow.log_dict({"counts": matrix.tolist()}, "errors.json")
        info = mlflow.sklearn.log_model(
            model, name="iris", input_example=train.head(2)
        )
        print(run.info.run_id, info.model_uri, matrix.trace())