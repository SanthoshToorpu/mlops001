"""KFP v2 classroom comparison. No registry writes or live deployment changes."""
from kfp import compiler, dsl
from kfp.dsl import Input, Output, Model, Metrics

@dsl.component(base_image="python:3.12-slim", packages_to_install=["scikit-learn==1.5.2","numpy==2.2.6"])
def fit(depth: int, candidate: Output[Model]):
    import joblib
    from sklearn.datasets import load_iris
    from sklearn.model_selection import train_test_split
    from sklearn.tree import DecisionTreeClassifier
    x,y = load_iris(return_X_y=True)
    train,_,labels,_ = train_test_split(x,y,test_size=.2,stratify=y,random_state=42)
    model = DecisionTreeClassifier(max_depth=depth,random_state=42).fit(train,labels)
    joblib.dump(model,candidate.path)
    candidate.metadata["depth"] = depth

@dsl.component(base_image="python:3.12-slim", packages_to_install=["scikit-learn==1.5.2","numpy==2.2.6","mlflow-skinny>=3.5,<4"])
def evaluate(baseline: Input[Model], candidate: Input[Model], scores: Output[Metrics],
             tracking_uri: str, release_ref: str) -> str:
    import joblib
    from sklearn.datasets import load_iris
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import accuracy_score, recall_score
    x,y = load_iris(return_X_y=True)
    _,valid,_,labels = train_test_split(x,y,test_size=.2,stratify=y,random_state=42)
    def score(artifact):
        predicted = joblib.load(artifact.path).predict(valid)
        return float(accuracy_score(labels,predicted)), float(recall_score(labels,predicted,labels=[2],average="macro"))
    a,r = score(baseline)
    b,s = score(candidate)
    decision = "eligible for review" if b>=a and s>=r else "keep baseline"
    values = dict(baseline_accuracy=a,baseline_recall=r,candidate_accuracy=b,candidate_recall=s)
    for name,value in values.items():
        scores.log_metric(name,value)
    if tracking_uri:
        import mlflow
        mlflow.set_tracking_uri(tracking_uri)
        mlflow.set_experiment("iris-release-review")
        with mlflow.start_run(run_name=release_ref) as run:
            mlflow.log_params(dict(depth=candidate.metadata["depth"],split_seed=42))
            mlflow.log_metrics(values)
            mlflow.set_tags(dict(decision=decision,kfp_artifact=candidate.uri,release_ref=release_ref))
            print("MLflow run",run.info.run_id)
    print(release_ref,values,decision)
    return decision

@dsl.pipeline(name="iris-release-review")
def pipeline(candidate_depth: int=1,tracking_uri: str="",release_ref: str="iris-review-001"):
    base=fit(depth=2)
    new=fit(depth=candidate_depth)
    review=evaluate(baseline=base.outputs["candidate"],candidate=new.outputs["candidate"],
                    tracking_uri=tracking_uri,release_ref=release_ref)
    review.set_caching_options(False)

if __name__=="__main__":
    compiler.Compiler().compile(pipeline_func=pipeline, package_path="release.yaml")
