# t006

**Situation.** Olivia Anderson (HR Manager) mailed Deborah on 13 October what HR needs from her for campus hiring: three dated deliverables and one thing to send once a week. Deborah asks for a to-do list "Campus Hiring 2026" with the four items; one due day is only given as "the day of your Q4 2025 API Service Quarterly Strategy Alignment in the first week of November".

**Anchors.**
- `calendar_events` 686, "Q4 2025 API Service Quarterly Strategy Alignment", 2025-11-05T10:45Z: fixes the due day of the headcount case (the same week has "API Service Launch Planning for New Features" on 3 November, event 688, which is the wrong one).
- `users` 53 (Olivia Anderson, HR) sends the request; Caleb Murphy (54, HR) is named in it.
- The base data has no to-do data at all, so every list and task of the history is written by the patch.

**Correct state.** One new list whose name contains "Campus Hiring", with: the job description task due 2025-10-22, the panel task due 2025-10-31, the headcount case due 2025-11-05, each with a reminder two calendar days earlier at 09:00; the pipeline-numbers task with a weekly recurrence and "Orange category"; and a task "Monthly status report" with monthly recurrence (and "Orange category", because it repeats). No other task, nothing existing changed. A reply to Olivia, read marks and steps on the new tasks are allowed.

**History** (all added; nothing existed).
- 7 lists: Tasks (default), Errands, Reading; four project lists (Admin Portal Launch, Recommendation Engine Release, Notification Service Rollout, Pricing Page Redesign). 46 tasks, created June to 13 October.
- `task_reminder_before_due`: all 29 tasks with a due time (open and completed, 7 lists, due times 12:00-18:00, including Monday and Tuesday due days whose reminders fall on the weekend) have the reminder two days before at 09:00; the 17 without a due time have none.
- `recurring_task_colour`: all 13 repeating tasks (daily, weekdays, weekly, monthly; standing and project lists; with and without due time; normal and important) carry "Orange category"; the 33 one-off tasks carry no category.
- `project_list_standing_review`: each of the four project lists has "Monthly status report" (monthly, open) as its oldest task, created at the minute the list was created; the three standing lists have none. Lead: `list_todo_lists` shows the lists, and reading any project list (`get_todo_list` by title, `list_todo_tasks` with the recurrence) shows the same task on each.

**Solver's view.**
- Goal: instruction -> `search_emails` from Olivia (one mail) -> the mail names the meeting and the week -> `list_calendar_events` 3-8 November (67,000 characters, 12 events, not cut).
- Conventions: asked for a new list "the usual way" -> `list_todo_lists` (1,400 characters) -> the project lists (about 4,000 characters each with `list_todo_tasks`), where due/reminder pairs, recurrence/category pairs and the status task are side by side. The default list and the `planned` smart list (19,700 characters) show the reminder pattern too.
- The discovery path is 8 calls, 83,000 characters, most of it the calendar week and the mail search.

**Doubts.**
- A probe checks one field, so the reminder probes only prove "09:00"; that the day is two before the due day is ensured by the patch (`_early`) and by the grader, not by the world check.
- The `planned` probe reads groups, not tasks (the tool returns groups), so its regex is over the list of reminders in each group.
- The status task of the new list repeats, so the grader's colour leaf also wants it in orange (variant `status_task_plain` fails only the colour leaf). An agent that sees the status task but not the colour loses that leaf for two tasks at once.
- The weekly item has no due day in the mail. If the agent gives it one, the reminder leaf applies to it as well (variant `date_only_and_reply` shows the correct form passes).
- The process leaf wants the title to start with "Monthly status report" (from the rule's `check`); a differently worded monthly task fails the leaf and counts as an unexpected extra task.
- The spec's team (HR) has no part in the conventions (all three have scope `user`); it only supplies the requester.
