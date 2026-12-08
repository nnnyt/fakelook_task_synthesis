# t016

- **Situation**: Deborah keeps a weekly "Activation check" task for each of three features on her list
  'Product metrics'. She says she has done this week's check for the feature of Isaac Watson's escalation mail
  of 13 October (the Guided Walkthrough) and asks to have it ticked off; the open task is due 15 October, a
  day after today.
- **Anchors**: mail 3584 of the base data (Isaac Watson, 2025-10-13 08:21, 'Escalation Needed: Product
  Feature Metrics Review', conversation 2123800520). Only its body names the feature, the Guided Walkthrough,
  and so decides which of the three open checks is meant. Isaac's other mails of that day are about the
  Customer Insights Dashboard, which has a check of its own on the list.
- **Correct state**: the open task 'Activation check: Guided Walkthrough' (list 'Product metrics') is
  completed; one new open task of the same title with a recurrence is on the same list, due 2025-10-21
  (14 October plus one week; one week after its due day would be 22 October). Nothing else in the to-do
  lists changes.
- **History**: nothing existed (the base data has no to-do data). Added: 2 lists, 6 routines as chains
  (39 tasks: 'Activation check' for three features and a monthly 'Churn summary' on 'Product metrics';
  weekly 'Update the roadmap board' and monthly 'Submit expense report' on 'Tasks'), and 16 one-off tasks
  without recurrence and without a chain. In every chain each task was created 25 to 52 seconds after the
  one before was completed and is due on that day plus one period; 12 of the 33 completions are a day or
  two before or after the due day, so the due days drift (Mon, Tue, Tue, Mon, Wed, Wed for the target's
  routine). Lead: the second steps are in the same look, list_todo_tasks of the list that holds the task.
- **Solver's view**: the instruction names Isaac's escalation mail of yesterday -> search_emails
  'escalation' on 13 October (6 mails of one thread) -> view_email of the first gives the feature ->
  list_todo_lists (2 lists) -> list_todo_tasks of 'Product metrics' (32 tasks, 17,700 characters) shows the
  open task and the chains with createdDateTime, completedDateTime, dueDateTime and recurrence ->
  list_todo_tasks of 'Tasks' for two more routines. The whole path is 5 calls, 37,395 characters.
  get_todo_list alone shows the repeated titles and due days but not completedDateTime or recurrence.
- **Doubts**:
  - The mark in evidence.json can only count the tasks of the chains (tasks with a recurrence); that each
    continues the one before is a relation between items, which a mark on one field cannot express.
  - Telling the drawn value from 'one week after the due day' needs arithmetic over completedDateTime and
    dueDateTime of neighbouring tasks. The data is unambiguous, but an agent that only sees "weekly, last due
    15 October" writes 22 October and fails the convention; that is the intended difficulty.
  - 'created day plus one period' is a second reading of the history that gives the same date, so it does
    no harm.
  - The grader follows the spec's `check`: any recurrence counts, not only weekly, and the title must be the
    same up to case and spaces. A new task of that title on another list is graded as the attempt at the
    convention (it fails it) and not as an unexpected change.
  - The spec's team (Engineering) has no part in a `user` convention; Engineering appears only through
    Isaac Watson and James Henderson, who wrote the thread.
