"""Print one stable, content-free synthetic E1 report."""

from .fixtures import probes
from .runner import evaluate, synthetic

if __name__ == "__main__":
    cases, rows = probes()
    print(evaluate(cases, synthetic(rows), adapter_id="scripted-v1").model_dump_json())
