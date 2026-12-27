"""Build a local handoff example. Only load artifacts you trust."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import platform
import joblib
import numpy as np
import sklearn
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier

# Stand-in for the producer. The learner starts with the fitted classifier.
data = load_iris()
X, examples, y, _ = train_test_split(data.data, data.target, stratify=data.target,
                                    test_size=0.2, random_state=42)
model = DecisionTreeClassifier(max_depth=2, random_state=42).fit(X, y)

# Export, reload and compare identical inputs.
reference = model.predict(examples)
with TemporaryDirectory() as work:
    path = Path(work) / "iris.joblib"
    joblib.dump(model, path)
    restored = joblib.load(path)
    np.testing.assert_array_equal(reference, restored.predict(examples))
    swapped = examples[:, [0, 1, 3, 2]]
    changed = np.flatnonzero(restored.predict(swapped) != reference)
    i = changed[0]
    def species(row):
        return str(data.target_names[restored.predict([row])[0]])
    report = dict(task="Classification", artifact="iris.joblib", bytes=path.stat().st_size,
        runtime=dict(python=platform.python_version(), sklearn=sklearn.__version__,
                     numpy=np.__version__, joblib=joblib.__version__),
        fields=data.feature_names, classes=data.target_names.tolist(),
        original=examples[i].tolist(), expected=species(examples[i]),
        swapped=swapped[i].tolist(), result=species(swapped[i]),
        parity=len(reference), changed=len(changed))
    print(json.dumps(report, indent=2))
    Path(__file__).with_name("contract.json").write_text(json.dumps(report,indent=2),encoding="utf8")
