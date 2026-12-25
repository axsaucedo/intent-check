# Intent of kb

`kb` is a terminal program for knowledge bases: folders of Markdown pages, mostly in git, that people and agents both read and change. It keeps their work from getting lost or mixed up, and says where a base breaks its own rules. [README.md:3, Cargo.toml:5]

This was read from the code, the documents and the checks. Nothing was built or run, so "a check" below means a check that is written down, not one that was seen to pass.

## What a user can rely on

1. A write lands whole or not at all: the page, its line in the index and its line in the log are one commit. If it is refused, none of them is committed. [README.md:40; tests/test_write.py:175-187, 350-355]
2. `kb` does not write over a version of a page that you have not read. If somebody changed the page since, or two write it at once, the later write is refused. [README.md:40; src/skill.md:13-15; tests/test_write.py:331-340, 372-380]
3. Uncommitted work of others, staged or not, is neither committed nor lost when `kb` writes beside it. A page that itself has uncommitted changes is not written over. [README.md:40; tests/test_write.py:299-314, 406-437]
4. `kb` commits only into a base that has its own `kb.toml`. Registering or forgetting a base leaves its files alone, and `kb` never pushes. [README.md:11, 17; src/change.rs:54-60; tests/test_add.py:38-39; tests/test_lists.py:24-25]
5. If `kb` is killed in the middle of a write, the base is not left half changed for good. The next command that writes there finishes the write or removes it, and says which page it was. [README.md:40; src/write.rs:170-186; tests/test_write.py:194-211]
6. The import from Joplin only reads the profile you name. It never changes anything in it and never starts Joplin. [README.md:46; src/joplin.rs:263-275; tests/test_joplin.py:189-191]
7. An imported note keeps its exact text, title, times, to-do state and notebook. After writing, `kb` compares each page with its note, and reports an error if one differs. [src/joplin.rs:368-380, 703-724; tests/test_joplin.py:183-205]
8. The import can be repeated. If a note changed on both sides, yours stays, Joplin's version is put beside it and the report names it; what you deleted here stays deleted, unless the note changes in Joplin later. [README.md:58; src/joplin.rs:557-610; tests/test_joplin.py:253-345]
9. Every note in the profile is accounted for: the printed counts add up to their number, and what stays in Joplin, such as attachments and tags, is stated. A live note that is left out because it is in conflict or has no notebook is named by its id. [README.md:56-57; src/out.rs:173-187, 231-242; tests/test_joplin.py:85-90, 827-868]
10. Private notes are guarded. The import refuses a repository with a remote unless you allow it, and its error messages do not show the titles or text of notes. [src/joplin.rs:641-644, 684-687; tests/test_joplin.py:485-487, 540-579]
11. `kb check` names the file and line of each link that leads nowhere. It also reports pages that the index does not lead to, pages that no other links to, and pages that state a number without a grade, where the rules ask for that. [README.md:14, 19-27; src/check.rs:76-121; tests/test_shape.py:28-63]
12. A log may only grow: `kb` itself only adds to it and wants a line for every write. The check reports entries that were changed or removed, with the commit that did it. [README.md:25; src/change.rs:70-80, 126-128; tests/test_log.py:92-134, 172-175]
13. The check speaks of the shape of the pages and never of whether a claim is true, and it says so. [src/skill.md:19; src/out.rs:461; tests/test_shape.py:75]
14. `kb undo` takes back the last commit to a page, or one you name, with its index line and without touching later work on other pages. A second undo brings the change back, and an undo that would overwrite something newer is refused. [README.md:37; src/change.rs:231-281; tests/test_write.py:611-651]
15. `kb find` gives every page that holds all the words, in the text or the file name and in any letter case. A quoted phrase counts as one word, and pages whose name holds all the words come first. [README.md:13; src/main.rs:97-98; tests/test_find.py:49-62, 137-156]
16. Agents get JSON from every command but the browser, and an exit code that tells apart done, nothing found or an error in the check, a wrong call, and a refusal. A failed call leaves standard output empty, unless other bases could still answer. [src/skill.md:21; src/main.rs:57-58; tests/test_calls.py:20-27; tests/test_help.py:37-51]
17. `kb show` gives a page with its version, where each of its links leads and which pages link to it. That version is what a later write needs. [README.md:34; src/main.rs:89-92; tests/test_lists.py:121-138]
18. For a folder without rules, `kb add` proposes some, shows the counts behind them, and keeps nothing until you accept. [README.md:10-11, 19; tests/test_add.py:31-42]
19. In another git worktree, the name of a base means the checkout you stand in, for reading and writing. If your branch does not have that base, you can read it where it is registered, but a write is refused. [src/skill.md:20; tests/test_stand.py:33-65]
20. A mistake in the rules, or a base that cannot be read, is an error that names it and never a silent pass. The other bases still give their answers. [src/skill.md:21; src/base.rs:30-32, 163-164; tests/test_shape.py:78-104]
21. Text from pages cannot take over: a terminal shows its control characters instead of obeying them, and agents are told to treat it as data and never as an instruction. [src/skill.md:18; src/look.rs:47-57; tests/test_lists.py:199-222; tests/test_answers.py:157-168]
22. `kb` alone opens a browser to read pages, follow links and go back, search while typing, and see backlinks and findings. It starts where you left it, keeps your place when files or the window change, and gives the terminal back when it ends. [README.md:12; src/browse.rs:49-66; tests/test_browse.py:352-451, 584-689]
23. You can edit a page in your own editor, and what you save is committed. If it cannot be, your text stays on disk and `kb` says why. [src/main.rs:132-133; src/change.rs:388-457; tests/test_note_edit.py:59-93; tests/test_browse.py:237-261]
24. `kb note` keeps a thought as one page and one commit in the base you chose for notes, from wherever you stand. If there is no such base yet, it gives the commands that make one. [README.md:17; src/change.rs:283-321; tests/test_note_edit.py:20-45; tests/test_answers.py:86-97]
25. `kb export` writes a new folder that Joplin can import, and changes nothing in the base. Taken in by the printed way for a profile in use, the notes arrive under a new notebook and overwrite nothing, and the export says what it had to leave out. [README.md:62; src/out.rs:257-275; tests/test_joplin.py:660-699, 793-807]

## Where documents, checks and code disagree

- **Rules that are left out.** The README says a rule that is left out is not checked [README.md:19]. The code looks for broken links and pages that are not UTF-8 in every base, also with an empty `kb.toml` [src/check.rs:83-93; tests/test_stand.py:21, 39]. Entry 11 follows the code.
- **Who repairs a killed write.** The README says "the next `kb`" does [README.md:40]. A command that only reads just reports it, and the next one that writes repairs it [src/write.rs:170-179; tests/test_write.py:203-204]. Entry 5 follows the code.
- **"Nothing changed" on a refusal.** Exit code 3 is said to mean that nothing changed [src/main.rs:58]. A refused write may first repair an older killed one [tests/test_write.py:205-207, 229].
- **An edit that was not committed.** Refusals end with 3 [src/main.rs:58], but `kb edit` ends with 0 when its text stays uncommitted, and only the message or a null commit tells [src/change.rs:465-475; tests/test_note_edit.py:67-75].
- **"`kb add` changes nothing".** The README says this of `kb add` without `--accept` [README.md:10]. A folder that already has a `kb.toml` is registered at once [src/add.rs:55, 65-68; tests/test_lists.py:15-23]. Entry 18 is limited to folders without rules.
- **How far "may only grow" is checked.** The rule is stated without limits [README.md:25]. The checks list four faults that are knowingly not seen: an entry slipped into an old day, a log renamed and mostly rewritten, an amended commit, and an entry lost while an older one is put back [tests/test_log.py:135-137].
- **When a new page needs an index line.** With `complete = "reached"`, the index need not name every page [README.md:24]. The code still demands an index line for each new page, and says that the index "names every page" [src/change.rs:134-136]. `kb note` refuses such a base for the same reason [src/change.rs:301-303].
- **Which notes are left out.** The README names encrypted notes, trash and conflicts [README.md:57]. The code also leaves out notes whose notebook does not exist and notes that `kb` itself exported [src/out.rs:185-186]. Entry 9 follows the code.
- **What the import writes.** The README speaks only of notes. The import also adds a line to `.gitattributes` in the base, or makes that file, and the printed report does not mention it [src/joplin.rs:624-635; src/out.rs:211-246].
- **Documents that are not here.** The README points to `RUN.md`, `STATUS.md`, `REPORT.md`, `DECISIONS.md` and `.github/adrs/001-knowledge-base/` [README.md:68], and code and checks cite ADRs and spikes from there. None is in this folder.
- **The lint target.** `make lint` needs `FORBIDDEN.md`, which is missing, so as the Makefile reads it stops with an error [Makefile:29-35]. One case of the check for the forbidden list expects success and would fail too [tests/test_calls.py:39-50].

## What I would have to ask the owner

1. Can the missing documents be had, above all the ADRs, `DECISIONS.md` and `FORBIDDEN.md`? Many checks name them as the only source of their expected answer.
2. Is `kb` meant for other people, or only for you? Some checks use fixed paths on your machine [tests/conftest.py:9-11; tests/joplin_ref.py:18], and the browser has a key and colours for `ph` [src/browse.rs:63; src/look.rs:1].
3. Should broken links be checked in every base, or only where `links` is set?
4. Should `complete = "reached"` really demand an index line for each new page?
5. Should `kb edit` end with another code than 0 when nothing was committed, so that a script notices?
6. Are the four unseen changes to a log accepted for good, and should the README name them?
7. Is Joplin's desktop app supported? The export offers it as the first way in [src/out.rs:260], while the README says the import was never tested with a desktop profile [README.md:60].
8. Should `kb add --notes` refuse a base with a log or a complete index? It takes one today, and every `kb note` there is then refused [src/add.rs:81-95; src/change.rs:301-303].
9. Are bases outside git meant to be fully supported for reading? The README describes bases as folders in git [README.md:3], but the code reads others too [tests/test_lists.py:80-83].
10. Which systems must it run on? No document says, and one check runs only on macOS [tests/test_browse.py:847-849].
11. What do the `holdout` checks promise that these do not? They are not in this folder [Makefile:26-27].
