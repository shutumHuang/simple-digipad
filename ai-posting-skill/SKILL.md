# Teacher Wall AI Posting

## Use this skill

- Use this skill when the user asks an AI to create a Teacher Wall board, add a post to a board, publish generated classroom content to the wall, or edit board/post/section data (title, description, sections, card order).

- Treat the wall as the user classroom publishing surface and write only content the user asked for or clearly approved.

- Prefer the helper script at `ai-posting-skill/scripts/teacher_wall.py` for reads and writes because it already encodes the Firestore document shape.

## Set up first

- This skill works against your own simple-digipad deployment. Point the helper at your Firebase project before any command:

  ```bash
  export TEACHER_WALL_PROJECT_ID="your-firebase-project-id"
  export TEACHER_WALL_SITE="https://your-firebase-project-id.web.app"   # optional; defaults to https://<project-id>.web.app
  ```

- The helper refuses to run while the project id is still the `YOUR_PROJECT_ID` placeholder.

- Only write to a wall whose owner has authorized you; the default classroom rules allow unauthenticated posting, so authorization is a matter of permission from the teacher, not a technical gate.

## Know the target

- Open the site at https://YOUR_PROJECT_ID.web.app and read a board with the `?board=` query value when the user gives a board link.

- Use Firebase project `YOUR_PROJECT_ID` and the default Firestore database for every request in this skill.

- Read board documents from `boards/{boardId}` and post documents from `boards/{boardId}/posts` in Firestore.

- Expect the current classroom rules to allow public reads, public post creation, and creation of boards whose `ownerUid` is empty.

- Expect owned boards to stay protected because only the signed in owner can manage an owned board or delete its posts.

- Expect board-document edits (title, description, background, section list/order, section rename) through this helper to work only on unowned boards; on owned boards they return permission errors and the owner must use the site UI instead.

- Know what the owner can already do in the site UI, so you do not need REST for it: click the board title to rename, click the description line under the title to edit it, rename sections with the ✎ in each Shelf column header, reorder sections with ◀ ▶, drag cards by the ⠿ grip to reorder or change section, and edit any card with its ✎ button.

## Check before writing

- Read the target board first with `python3 ai-posting-skill/scripts/teacher_wall.py get-board <boardId>` when the board already exists.

- List current posts with `python3 ai-posting-skill/scripts/teacher_wall.py list-posts <boardId>` when duplication or ordering matters.

- Choose a short lowercase board id with letters, digits, and hyphens when the user wants a new board and did not name an id.

- Check that a new board id is free by running `get-board` first and continuing only after a 404 style not found result.

- Keep student facing text short, warm, and easy to scan on a classroom screen.

## Create a board

- Create a board with `python3 ai-posting-skill/scripts/teacher_wall.py create-board --board-id <id> --title <title> --sections <section names>`.

- Add `--desc <text>` when the user wants a board description line under the title (for example the class and weekly topic); without it the site shows a default posting hint.

- List `--sections` in the left-to-right display order the user wants; the owner can reorder later with ◀ ▶ in the site UI.

- Set the default background to `#5e8f8c` unless the user asks for another board color.

- Keep `ownerUid` empty in helper created boards because unauthenticated writes cannot claim a board for the user.

- Tell the user to open the new board and use the claim action after sign in so the board becomes owner managed.

- Add starter posts only when the user asked for a ready to use wall or approved the starter content.

## Create a post

- Create a text post with `python3 ai-posting-skill/scripts/teacher_wall.py create-post --board <boardId> --title <title> --body <body> --section <section> --author <name>`.

- Add `--link <url>` when the post should carry a normal web link.

- Add `--youtube <url>` when the post should embed a YouTube video and keep the original watch or share URL as the value.

- Add `--image-url <url>` when the post should show an image that is already hosted on the web.

- Add `--audio-url <url>` when the post should carry a direct audio file URL. The helper stores it in the `audio` field the site reads.

- Use the post color `#ffffff` for normal posts and `#fef9c3` for announcements or highlighted classroom prompts.

- Write the author as the user requested name or as a clear AI name such as `AI 助教` when the AI generated the content.

- Remember that walls and slideshow mode sort posts by `createdAt` descending, so the newest post appears first by default.

- Publish a sequence of course cards in reverse order when the user wants them to read in a set order from first to last.

- Set a decreasing `--created-at` timestamp on each card with the helper script when reverse publishing is confusing or the order must be exact, and keep the first card on the latest timestamp.

- Check the visible order with `list-posts` after publishing a sequence and fix wrong timestamps before handing the wall back.

- Know that Shelf columns also honor a manual card order: cards the owner dragged carry an `order` number (smaller = higher in the column), and a new post without `order` appears at the top of a manually arranged column.

- Add `--order <number>` only when the user wants the new card at a specific position inside its section; otherwise omit it so the card lands on top like a fresh student post.

## Interactive cards and competition mode

- Create interactive cards with `--type`: `poll` (投票), `qa` (Q&A), `wordcloud` (文字雲), or `quiz` (測驗). Default is a normal text post.

- Poll and quiz need 2-8 options: repeat `--option <text>` once per option, in display order. Quiz also needs `--answer <n>`, the 1-based number of the correct option (for example `--answer 2` means the second option). The helper validates both and stores the answer the way the site expects.

  ```bash
  # Quiz card (also a competition question)
  create-post --board <boardId> --type quiz --title "台灣最高的山是哪一座？" --section "競賽題目" --option "玉山" --option "雪山" --option "阿里山" --option "陽明山" --answer 1

  # Poll / Q&A / word cloud
  create-post --board <boardId> --type poll --title "今天想先上哪一課？" --option "數學" --option "國文"
  create-post --board <boardId> --type qa --title "有問題都可以問"
  create-post --board <boardId> --type wordcloud --title "用一個詞形容今天的心情"
  ```

  (Prefix each command with the helper script path used elsewhere in this skill.)

- **Competition mode （競賽模式）**: the site turns all quiz cards in one section into a live game. To prepare a game, create the quiz cards in a single section (for example `競賽題目`), in reading order (publish in reverse, or set decreasing `--created-at`, so question 1 shows first). Then tell the teacher: open the wall, click 「🏆 競賽」, pick that section and seconds per question; students join by QR code or the 6-digit PIN on the homepage, answer under time pressure, and scoring rewards speed (500-1000 points per correct answer). The host reveals answers, shows the leaderboard, and ends on a podium.

- **Results**: at the end the host can download 「⬇ 匯出成績 CSV」 (rank, nickname, total, correct count, per-question answers and scores). If the wall's Apps Script is set up with mail authorization, results are also emailed automatically to the wall owner as a CSV attachment (toggle at game creation, default on; failed sends can be resent from the results screen). The helper/AI cannot host the game, export, or email results; those are host actions in the site UI.

- **Live demo （即時示範）**: during desktop slideshow the teacher can click 「📱 即時示範」 to float a captured window/tab (for example an iPad shown through QuickTime on a Mac, or a learning-platform tab) beside the slide; page turns do not interrupt it. Nothing to prepare in post data; mention it when the teacher asks about demonstrating an app during a presentation.

- Do not change a quiz card's options or correct answer while students are answering it or while a competition using it is running; existing answers are indexed by option position. Create a fresh card instead.


## Edit existing content

- Edit a board with `python3 ai-posting-skill/scripts/teacher_wall.py update-board --board <boardId>` plus any of `--title`, `--desc`, `--background`, or `--sections <full list in new order>`. Only provided fields change. This works on unowned boards; owned boards return a permission error and the owner edits in the site UI.

- Rename a section with `python3 ai-posting-skill/scripts/teacher_wall.py rename-section --board <boardId> --from <old> --to <new>`; it updates the board section list and every post in that section, and refuses a name that already exists. Same unowned-board limit as `update-board`.

- Edit one post in place with `python3 ai-posting-skill/scripts/teacher_wall.py update-post --board <boardId> --post-id <postId>` plus the fields to change (`--title`, `--body`, `--section`, `--author`, `--color`, `--link`, `--image-url`, `--youtube`, `--audio-url`, `--order`, and for interactive cards `--type`, repeated `--option`, `--answer`). Likes, comments, and `createdAt` are untouched, so position and reactions survive the edit. Get post ids from `list-posts` (the last path segment of each document `name`).

- Only edit content the user asked to change; read the board and posts first so you edit the right target.

## Verify and hand back

- Read the board again after a board creation and confirm the title, background, and sections match the request.

- List posts after publishing when the user needs proof that the content landed on the right board.

- Give the user the full board URL in the form `https://YOUR_PROJECT_ID.web.app/?board=<boardId>`.

- State plainly when a write fails with a permission error because the Firestore rules may have changed after this skill was written.

- Remind the user once that AI created boards start unclaimed and should be claimed before important classroom use.

## Work within limits

- Post generated files through the existing Google Drive upload path first when the user needs a file attachment, then create a post only after a usable file link or Drive id exists.

- Avoid deleting boards or posts through this skill unless the user gives a separate clear instruction and the board is unowned or the user completes owner actions in the site.

- Avoid posting private student information, passwords, verification codes, or personal contact details to any wall.

- Stop after a permission error, a missing board, or an unclear target board and ask the user for the missing direction.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Websites

- [Teacher Wall](https://YOUR_PROJECT_ID.web.app) for the live classroom wall. Carry in the board id from the user link and verify the board title and posts after writing.

- [Firestore REST API](https://firebase.google.com/docs/firestore/reference/rest) for the document request and value format reference. Use it to check field encoding when the helper script needs a new field.
