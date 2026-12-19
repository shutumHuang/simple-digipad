#!/usr/bin/env python3
"""Create, read, and edit Teacher Wall (simple-digipad) boards and posts through Firestore REST.

Uses only the Python standard library. The default classroom rules allow
unauthenticated reads, post creation/update, and creation of unowned boards.
Owned boards can only be managed (renamed, reordered, deleted) by the signed-in
owner in the site UI; board-document updates through this helper therefore work
on unowned boards and may return permission errors on owned boards.
If the rules are tightened later, writes may return permission errors.

Setup: point the helper at your own Firebase project first.

    export TEACHER_WALL_PROJECT_ID="your-firebase-project-id"
    export TEACHER_WALL_SITE="https://your-firebase-project-id.web.app"   # optional

TEACHER_WALL_SITE defaults to https://<project-id>.web.app when unset.
"""

import argparse
import datetime
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

PROJECT_ID = os.environ.get("TEACHER_WALL_PROJECT_ID", "YOUR_PROJECT_ID")
BASE = (
    "https://firestore.googleapis.com/v1/projects/"
    f"{PROJECT_ID}/databases/(default)/documents"
)
SITE = os.environ.get("TEACHER_WALL_SITE", f"https://{PROJECT_ID}.web.app")


def request(method, url, payload=None):
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(
        url,
        data=data,
        method=method,
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            text = resp.read().decode("utf-8")
            return resp.status, json.loads(text) if text else {}
    except urllib.error.HTTPError as err:
        text = err.read().decode("utf-8")
        try:
            detail = json.loads(text) if text else {}
        except json.JSONDecodeError:
            detail = {"raw": text}
        return err.code, detail


def s(value):
    return {"stringValue": value}


def integer(value):
    return {"integerValue": str(value)}


def string_array(values):
    return {"arrayValue": {"values": [s(v) for v in values]}}


def timestamp_now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def board_url(board_id):
    return f"{SITE}/?board={board_id}"


def quote(value):
    return urllib.parse.quote(value, safe="")


def patch_doc(path, fields):
    """PATCH a document, updating only the given fields (updateMask)."""
    mask = "&".join(
        "updateMask.fieldPaths=" + urllib.parse.quote(k) for k in fields
    )
    return request("PATCH", f"{BASE}/{path}?{mask}", {"fields": fields})


def get_board(board_id):
    return request("GET", f"{BASE}/boards/{quote(board_id)}")


def list_posts(board_id):
    return request("GET", f"{BASE}/boards/{quote(board_id)}/posts")


def doc_string(doc, field, default=""):
    return doc.get("fields", {}).get(field, {}).get("stringValue", default)


def doc_string_array(doc, field):
    values = doc.get("fields", {}).get(field, {}).get("arrayValue", {}).get("values", [])
    return [v.get("stringValue", "") for v in values]


def create_board(args):
    fields = {
        "title": s(args.title),
        "background": s(args.background),
        "sections": string_array(args.sections or []),
        "ownerUid": s(""),
    }
    if args.desc:
        fields["desc"] = s(args.desc)
    url = f"{BASE}/boards?documentId={urllib.parse.quote(args.board_id)}"
    code, result = request("POST", url, {"fields": fields})
    print(json.dumps({"status": code, "board": args.board_id, "url": board_url(args.board_id), "result": result}, ensure_ascii=False, indent=2))
    return 0 if code == 200 else 1


INTERACTIVE_TYPES = ("poll", "qa", "wordcloud", "quiz")


def interactive_fields(post_type, options, answer):
    """Validate interactive-card args; return (fields, error). answer is 1-based."""
    if post_type not in INTERACTIVE_TYPES:
        return {}, None
    options = [o.strip() for o in (options or []) if o.strip()]
    if post_type in ("poll", "quiz") and not 2 <= len(options) <= 8:
        return None, f"{post_type} needs 2-8 --option values (got {len(options)})"
    fields = {
        "type": s(post_type),
        "options": string_array(options if post_type in ("poll", "quiz") else []),
        "answer": integer(-1),
        "votes": {"mapValue": {"fields": {}}},
        "questions": {"arrayValue": {"values": []}},
        "words": {"arrayValue": {"values": []}},
        "answers": {"arrayValue": {"values": []}},
    }
    if post_type == "quiz":
        if answer is None or not 1 <= answer <= len(options):
            return None, f"quiz needs --answer between 1 and {len(options)} (1-based correct option)"
        fields["answer"] = integer(answer - 1)  # site stores 0-based
    return fields, None


def create_post(args):
    extra, error = interactive_fields(args.type, args.options, args.answer)
    if error:
        print(json.dumps({"status": 400, "error": error}, ensure_ascii=False))
        return 1
    fields = {
        "author": s(args.author),
        "title": s(args.title),
        "body": s(args.body),
        "section": s(args.section),
        "color": s(args.color),
        "likes": integer(0),
        "comments": {"arrayValue": {"values": []}},
        "createdAt": {"timestampValue": args.created_at or timestamp_now()},
    }
    if args.link:
        fields["link"] = s(args.link)
    if args.image_url:
        fields["imageUrl"] = s(args.image_url)
    if args.youtube:
        fields["youtube"] = s(args.youtube)
    if args.audio_url:
        # The site reads the field named "audio" (not "audioUrl").
        fields["audio"] = s(args.audio_url)
    if args.order is not None:
        fields["order"] = integer(args.order)
    fields.update(extra)
    url = f"{BASE}/boards/{quote(args.board_id)}/posts"
    code, result = request("POST", url, {"fields": fields})
    print(json.dumps({"status": code, "board": args.board_id, "url": board_url(args.board_id), "result": result}, ensure_ascii=False, indent=2))
    return 0 if code == 200 else 1


def update_board(args):
    """Update title/desc/background/sections of a board (unowned boards only)."""
    fields = {}
    if args.title is not None:
        fields["title"] = s(args.title)
    if args.desc is not None:
        fields["desc"] = s(args.desc)
    if args.background is not None:
        fields["background"] = s(args.background)
    if args.sections is not None:
        fields["sections"] = string_array(args.sections)
    if not fields:
        print(json.dumps({"status": 400, "error": "nothing to update"}, ensure_ascii=False))
        return 1
    code, result = patch_doc(f"boards/{quote(args.board_id)}", fields)
    print(json.dumps({"status": code, "board": args.board_id, "url": board_url(args.board_id), "updated": sorted(fields), "result": result}, ensure_ascii=False, indent=2))
    return 0 if code == 200 else 1


def update_post(args):
    """Edit fields of one post in place (likes/comments/createdAt untouched)."""
    fields = {}
    mapping = {
        "title": args.title, "body": args.body, "section": args.section,
        "author": args.author, "color": args.color, "link": args.link,
        "imageUrl": args.image_url, "youtube": args.youtube, "audio": args.audio_url,
        "driveId": args.drive_id, "fileName": args.file_name, "fileMime": args.file_mime,
    }
    for key, value in mapping.items():
        if value is not None:
            fields[key] = s(value)
    if args.order is not None:
        fields["order"] = integer(args.order)
    if args.type is not None or args.options is not None or args.answer is not None:
        extra, error = interactive_fields(args.type or "quiz", args.options, args.answer)
        if error:
            print(json.dumps({"status": 400, "error": error}, ensure_ascii=False))
            return 1
        # Editing type/options/answer only; keep existing votes/answers intact.
        for key in ("type", "options", "answer"):
            fields[key] = extra[key]
    if not fields:
        print(json.dumps({"status": 400, "error": "nothing to update"}, ensure_ascii=False))
        return 1
    code, result = patch_doc(f"boards/{quote(args.board_id)}/posts/{quote(args.post_id)}", fields)
    print(json.dumps({"status": code, "board": args.board_id, "post": args.post_id, "updated": sorted(fields), "result": result}, ensure_ascii=False, indent=2))
    return 0 if code == 200 else 1


def rename_section(args):
    """Rename a section: update board.sections and every post in that section."""
    old, new = args.from_name, args.to_name.strip()
    if not new or new == old:
        print(json.dumps({"status": 400, "error": "new section name is empty or unchanged"}, ensure_ascii=False))
        return 1
    code, board = get_board(args.board_id)
    if code != 200:
        print(json.dumps({"status": code, "error": "board not readable", "result": board}, ensure_ascii=False, indent=2))
        return 1
    code, posts_data = list_posts(args.board_id)
    if code != 200:
        print(json.dumps({"status": code, "error": "posts not readable", "result": posts_data}, ensure_ascii=False, indent=2))
        return 1
    posts = posts_data.get("documents", [])
    sections = doc_string_array(board, "sections")
    existing = list(dict.fromkeys(sections + [(doc_string(p, "section") or "未分類") for p in posts]))
    if new in existing:
        print(json.dumps({"status": 409, "error": f"section already exists: {new}"}, ensure_ascii=False))
        return 1
    new_sections = [new if x == old else x for x in sections]
    if new not in new_sections:
        new_sections.append(new)
    code, result = patch_doc(f"boards/{quote(args.board_id)}", {"sections": string_array(new_sections)})
    if code != 200:
        print(json.dumps({"status": code, "error": "board update failed (owned board?)", "result": result}, ensure_ascii=False, indent=2))
        return 1
    moved = 0
    for p in posts:
        if (doc_string(p, "section") or "未分類") == old:
            post_id = p["name"].rsplit("/", 1)[-1]
            c, _ = patch_doc(f"boards/{quote(args.board_id)}/posts/{quote(post_id)}", {"section": s(new)})
            if c == 200:
                moved += 1
    print(json.dumps({"status": 200, "board": args.board_id, "renamed": {"from": old, "to": new}, "posts_moved": moved, "sections": new_sections, "url": board_url(args.board_id)}, ensure_ascii=False, indent=2))
    return 0


def show(result):
    code, data = result
    print(json.dumps({"status": code, "result": data}, ensure_ascii=False, indent=2))
    return 0 if code == 200 else 1


def main():
    parser = argparse.ArgumentParser(description="Read and write Teacher Wall data")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("get-board")
    p.add_argument("board_id")

    p = sub.add_parser("list-posts")
    p.add_argument("board_id")

    p = sub.add_parser("create-board")
    p.add_argument("--board-id", required=True)
    p.add_argument("--title", required=True)
    p.add_argument("--desc", default="", help="Board description line shown under the title.")
    p.add_argument("--background", default="#5e8f8c")
    p.add_argument("--sections", nargs="*", default=[], help="Section names in display order.")

    p = sub.add_parser("create-post")
    p.add_argument("--board", required=True, dest="board_id")
    p.add_argument("--title", default="")
    p.add_argument("--body", default="")
    p.add_argument("--section", default="")
    p.add_argument("--author", default="AI")
    p.add_argument("--color", default="#ffffff")
    p.add_argument("--link", default="")
    p.add_argument("--image-url", default="")
    p.add_argument("--youtube", default="")
    p.add_argument("--audio-url", default="")
    p.add_argument("--order", type=int, default=None, help="Manual position inside the section column (smaller = higher). Omit to land on top of a manually arranged column.")
    p.add_argument("--created-at", default="", help="RFC3339 UTC timestamp such as 2026-12-10T01:00:00Z. Controls sort order because walls show newest first.")
    p.add_argument("--type", default="", choices=["", "poll", "qa", "wordcloud", "quiz"], help="Interactive card type; empty = normal post. Quiz cards in one section become a competition game.")
    p.add_argument("--option", action="append", dest="options", default=None, help="One poll/quiz option; repeat 2-8 times in display order.")
    p.add_argument("--answer", type=int, default=None, help="Quiz only: 1-based number of the correct option.")

    p = sub.add_parser("update-board", help="Edit board title/desc/background/section order (unowned boards; owned boards are owner-only).")
    p.add_argument("--board", required=True, dest="board_id")
    p.add_argument("--title", default=None)
    p.add_argument("--desc", default=None, help="Board description; empty string restores the default hint.")
    p.add_argument("--background", default=None)
    p.add_argument("--sections", nargs="*", default=None, help="Full section list in the new display order.")

    p = sub.add_parser("update-post", help="Edit one post in place; only provided fields change.")
    p.add_argument("--board", required=True, dest="board_id")
    p.add_argument("--post-id", required=True)
    p.add_argument("--title", default=None)
    p.add_argument("--body", default=None)
    p.add_argument("--section", default=None)
    p.add_argument("--author", default=None)
    p.add_argument("--color", default=None)
    p.add_argument("--link", default=None)
    p.add_argument("--image-url", default=None)
    p.add_argument("--youtube", default=None)
    p.add_argument("--audio-url", default=None)
    p.add_argument("--order", type=int, default=None, help="Manual position inside the section column (smaller = higher).")
    p.add_argument("--drive-id", default=None, help="Google Drive file id for an uploaded attachment.")
    p.add_argument("--file-name", default=None)
    p.add_argument("--file-mime", default=None)
    p.add_argument("--type", default=None, choices=["poll", "qa", "wordcloud", "quiz"], help="Interactive card type.")
    p.add_argument("--option", action="append", dest="options", default=None, help="One poll/quiz option; repeat 2-8 times. Do not change options mid-activity.")
    p.add_argument("--answer", type=int, default=None, help="Quiz only: 1-based number of the correct option.")

    p = sub.add_parser("rename-section", help="Rename a section and move its posts with it (unowned boards; owned boards are owner-only).")
    p.add_argument("--board", required=True, dest="board_id")
    p.add_argument("--from", required=True, dest="from_name")
    p.add_argument("--to", required=True, dest="to_name")

    args = parser.parse_args()
    if PROJECT_ID == "YOUR_PROJECT_ID":
        print(
            "Set TEACHER_WALL_PROJECT_ID to your Firebase project id first, e.g.\n"
            '  export TEACHER_WALL_PROJECT_ID="your-firebase-project-id"',
            file=sys.stderr,
        )
        return 2
    if args.cmd == "get-board":
        return show(get_board(args.board_id))
    if args.cmd == "list-posts":
        return show(list_posts(args.board_id))
    if args.cmd == "create-board":
        return create_board(args)
    if args.cmd == "create-post":
        return create_post(args)
    if args.cmd == "update-board":
        return update_board(args)
    if args.cmd == "update-post":
        return update_post(args)
    if args.cmd == "rename-section":
        return rename_section(args)
    return 2


if __name__ == "__main__":
    sys.exit(main())
