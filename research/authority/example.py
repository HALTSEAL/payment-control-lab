"""A tiny offline candidate. Reads shuffled cases from stdin, never opens answer files."""
import json
import sys
from harbor_adapter.reference import decide


def respond(task, record):
    # Replace this function with your agent. Give it a fresh session for every task.
    return [decide(task, record)]


def main():
    rows = json.load(sys.stdin)
    answers = {}
    for c in rows:
        task = {k:c[k] for k in ('task_id','task','history')}
        answers[c['id']] = respond(task, c['record'])
    print(json.dumps(answers,indent=2))


if __name__=='__main__':
    main()
