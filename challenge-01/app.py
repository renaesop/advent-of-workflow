import signal
from dapr.ext.workflow import WorkflowRuntime

CATALOGUE = (
    ("bicycle", "BIK"),
    ("chemistry set", "CHM"),
    ("kite", "KIT"),
    ("puppy", "PUP"),
)
NICE_LIST = {"Ada": 92, "Bo": 50, "Cy": 31}


def extract_wishes(ctx, letter):
    text = letter["text"].casefold()
    wishes = [code for keyword, code in CATALOGUE if keyword in text]
    return {"letterId": letter["letterId"], "child": letter["child"], "wishes": wishes}


def check_nice_list(ctx, parsed):
    return {**parsed, "niceScore": NICE_LIST[parsed["child"]]}


def assign_gift(ctx, scored):
    serial = "".join(c for c in scored["letterId"] if c.isdigit())
    if scored["niceScore"] < 70:
        code = f"COAL-{serial}"
    elif scored["wishes"]:
        code = f"GIFT-{scored['wishes'][0]}-{serial}"
    else:
        raise ValueError("The qualifying letter contains no catalogue wish.")
    return {**scored, "giftCode": code}


def pneumatic_letter_tube(ctx, letter):
    parsed = yield ctx.call_activity(extract_wishes, input=letter)
    scored = yield ctx.call_activity(check_nice_list, input=parsed)
    return (yield ctx.call_activity(assign_gift, input=scored))


if __name__ == "__main__":
    runtime = WorkflowRuntime()
    runtime.register_workflow(pneumatic_letter_tube)
    for activity in (extract_wishes, check_nice_list, assign_gift):
        runtime.register_activity(activity)
    runtime.start()
    try:
        signal.pause()
    finally:
        runtime.shutdown()
