from kfp import compiler, dsl

@dsl.component(base_image="python:3.11-slim")
def clean(name: str) -> str:
    if name.strip() == "FAIL":
        raise ValueError("Deliberate workshop failure")
    return name.strip()

@dsl.component(base_image="python:3.11-slim")
def greet(name: str) -> str:
    result = f"Hello, {name}!"
    print(result)
    return result

@dsl.pipeline(name="iris-greeting")
def pipeline(name: str = "  Iris  "):
    first = clean(name=name)
    greet(name=first.output)

if __name__ == "__main__":
    compiler.Compiler().compile(pipeline_func=pipeline, package_path="greeting.yaml")
