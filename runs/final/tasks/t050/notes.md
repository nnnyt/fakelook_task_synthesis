# t050

- **Situation**: Mary Williams (Sales) mailed Deborah on the evening of 13 October. Her reps saw tasks
  twice in the PMGT dashboard, and support called it PMGT-235. She asks Deborah to put a heads-up in the
  company's General channel: what sets the bug off and who to send cases to. The instruction points only
  to Mary's mail and says "the usual way".
- **Anchors**: the base-data thread PMGT-235 (mails 4372-4376, conversation 1039424903). Mail 4375 has the
  trigger: a user with admin rights and one without change the same task at the same time. In mail 4376
  Deborah makes Lisa Lewis the owner. The post goes to team All Company (9), channel General (32).
- **Correct state**: exactly one new first-level channel message by Deborah in All Company / General. Its
  text begins "Product: ", names the bug (PMGT-235, duplicated or "twice"), names the trigger (admin, plus
  same task/same time/simultaneous ...) and names Lisa. A mail answer to Mary and a flag, read mark or
  move of her mail are allowed. Nothing else changes.
- **History** (`company_post_team_mark`, conditional, scope company):
  - Changed: every first-level post of a person in the four All Company channels now begins with the
    writer's department team ("Sales: ", "Engineering: ", ...).
  - Reassigned: the 13 first-level posts of people in no department team (Daniel Anderson, Susan Adams,
    Lucas Fernandez, Ethan Bryant, the CEO Cameron Washington) now come from a team member of the same
    department (Operations for the CEO).
  - Added in General: three first-level Product posts (Michelle Garcia 29 Sep, Deborah 2 Oct, Oliver
    Baker 7 Oct) and two unmarked replies by other departments.
  - Among General's newest 50 there are 12 marked posts: 4 Product, 3 Engineering, 2 Sales, 2 Marketing,
    1 Customer Service. Replies and the System Bot carry no mark.
  - The other sort: the Product channels (9-13 October) are untouched, and nothing in them is marked.
- **Solver's view**: instruction -> Mary's mail (search by sender) -> search "PMGT-235" -> the thread
  (get_conversation_messages) -> list_teams, list_team_channels(9) -> get_channel_messages(9, 32, 50):
  every first-level preview starts with the writer's team, including four Product people and Deborah
  herself -> list_team_members(2) -> Product planning shows the same people writing without a mark. Ten
  calls, 46,636 characters. With the default limit of 20, General still shows 5 marked posts (Sales,
  Marketing, Product, Engineering, Customer Service).
- **Doubts**:
  - The marks tell All Company from Product channels by day only. Listed messages carry no channel
    field. Posts up to 8 October are in All Company, and posts from 9 to 13 October are in Product
    channels. This holds for everything the tools can list in this world.
  - Reassigning the team-less writers' posts changes their author. A reply in those threads may still
    address the old author by first name.
  - The request comes from a Sales person. An agent could put "Sales: " in front; the `askers_team`
    variant fails it. The precedents show Deborah's own post with "Product: ".
  - The core check for the trigger needs "admin" and one of several "at the same time" wordings. A
    paraphrase outside that list would fail the core.
