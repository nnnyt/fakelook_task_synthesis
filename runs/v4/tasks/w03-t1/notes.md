# w03-t1

- **Situation**: Caleb Murphy (HR Specialist) asked Deborah, as hiring manager, to go through the new applications for the Product Manager opening: once a week in his mail of 9 October, then every working day in his reply of 13 October. Deborah asks for a recurring task on her Tasks list and leaves the rhythm to the mails.
- **Anchors**: user 54 Caleb Murphy (HR; there is also a Caleb Cooper, so "Caleb in HR" matters); the default to-do list 'Tasks' (world list 1) with its six recurring tasks (world tasks 1-6); the two mails of `setup.py` (`first`, `request`), of which the later one decides the rhythm.
- **Correct state**: exactly one new, open task on 'Tasks' whose title is about the applications, recurrence weekdays (`RRULE:FREQ=WEEKLY;BYDAY=MO,TU,WE,TH,FR`), categories containing 'Orange category'. No other change, except steps under the new task and mails sent (an answer to Caleb).
- **Solver's view**: business goal: the instruction names Caleb, HR and the Product Manager opening; `search_emails` with that phrase returns both mails, newest first, and the body of the reply gives "every working day, Monday to Friday". Convention: asked to put a recurring task on Tasks, the assistant reads that list (`list_todo_tasks` without arguments, 16 tasks, 8,586 characters): the 6 recurring tasks all show `categories: ["Orange category"]` next to their `recurrence`, the 10 one-off tasks show no categories. The whole path is 4 calls, 14,162 characters.
- **Doubts**:
  - The record of the base database that changes what is correct is thin: the person (Caleb Murphy of HR against Caleb Cooper) and the default list. The rhythm comes from the mails of `setup.py`.
  - The grader does not look at a due date or reminder. An agent that adds a due date makes a "recurring task with a due date", which the world's reminder convention covers; that convention is not in the spec and is not graded.
  - `every_working_day` accepts only the weekdays rule; 'daily' fails the core. The tool offers 'weekdays' as its own value, so I think this is fair.
  - The task is found by words in its title (applica, candidate, product manager, pm opening, pm role, hiring). A title with none of them ("Screen CVs") would fail the core.
  - The lead to the precedents is "an assistant who adds to a list looks at the list". Nothing in the request forces the look.
