import mlflow
import mlflow.sklearn
from mlflow import MlflowClient
from sklearn.datasets import load_iris

mlflow.set_tracking_uri("http://127.0.0.1:5050")
client = MlflowClient()
name = "iris-classifier"
version = client.get_model_version_by_alias(name, "candidate")
uri = f"models:/{name}/{version.version}"
model = mlflow.sklearn.load_model(uri)
iris = load_iris(as_frame=True)
row = iris.data.iloc[[0]]
label = int(model.predict(row)[0])
print(uri, version.run_id, iris.target_names[label])