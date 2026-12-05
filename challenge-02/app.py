import signal
from dapr.ext.workflow import WorkflowRuntime, when_all

# Each record contains the unit weight in grams and the factory's defect flag.
CATALOGUE = {
    "TRAIN": (1200, False), "DOLL": (450, False), "KITE": (300, False),
    "ROBOT": (2100, False), "DRUM": (950, False), "BLOCKS": (600, False),
    "PUZZLE": (350, False), "YOYO": (80, True),
}


def manufacture(ctx, toy):
    grams, defective = CATALOGUE[toy]
    return {"toy": toy, "grams": grams, "defective": defective}


def assembly_bay_seven(ctx, crate):
    tasks = [ctx.call_activity(manufacture, input=toy) for toy in crate["toys"]]
    results = (yield when_all(tasks)) if tasks else []
    built = [result for result in results if not result["defective"]]
    return {
        "crateId": crate["crateId"],
        "totalToys": len(results),
        "built": len(built),
        "defective": [r["toy"] for r in results if r["defective"]],
        "totalWeightGrams": sum(r["grams"] for r in built),
    }


if __name__ == "__main__":
    runtime = WorkflowRuntime()
    runtime.register_workflow(assembly_bay_seven)
    runtime.register_activity(manufacture)
    runtime.start()
    try:
        signal.pause()
    finally:
        runtime.shutdown()
