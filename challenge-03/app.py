import signal
from datetime import timedelta

from dapr.ext.workflow import WorkflowRuntime, when_any


VERDICT_TIMEOUT = timedelta(seconds=20)


def score_conduct(ctx, deeds):
    return sum(deed["points"] for deed in deeds)


def nice_list_terminal(ctx, child):
    score = yield ctx.call_activity(score_conduct, input=child["deeds"])
    if 40 <= score <= 60:
        band = "grey"
        verdict_event = ctx.wait_for_external_event("verdict")
        timer = ctx.create_timer(VERDICT_TIMEOUT)
        winner = yield when_any([verdict_event, timer])
        if winner is verdict_event:
            verdict = verdict_event.get_result()["verdict"]
            if verdict not in ("nice", "naughty"):
                raise ValueError("The operator verdict must be nice or naughty.")
            decider = "operator"
        else:
            verdict = "nice"
            decider = "timeout"
    else:
        band = "naughty" if score < 40 else "nice"
        verdict = band
        decider = "score"

    return {
        "childId": child["childId"],
        "score": score,
        "band": band,
        "verdict": verdict,
        "decidedBy": decider,
        "giftBudget": 100 if verdict == "nice" else 0,
    }


if __name__ == "__main__":
    runtime = WorkflowRuntime()
    runtime.register_activity(score_conduct)
    runtime.register_workflow(nice_list_terminal)
    runtime.start()
    try:
        signal.pause()
    finally:
        runtime.shutdown()
