"""The breaks, chosen before check/ was read. id: [(file, old, new), ...], each old must occur exactly once."""
B = {
"1a": [("facts.rs", "let (behind, ahead) = head.as_ref()", "let (ahead, behind) = head.as_ref()")],
"1b": [("facts.rs", "            b'u' => s.changed.push(name(11)),\n", "")],
"2a": [("facts.rs", "if *behind == 0 && at.tree != main_at.tree", "if *behind == 0 || at.tree != main_at.tree")],
"2b": [("git.rs", "if contains(o, l) => vec![o.clone()]", "if contains(o, l) => vec![l.clone()]")],
"3a": [("mainline.rs", "matches!(self, Outcome::Diverged | Outcome::Blocked)", "matches!(self, Outcome::Blocked)")],
"3b": [("mainline.rs", 'let path = repo.path.join(".github/worktrees").join(name);', 'let path = from.join(".github/worktrees").join(name);')],
"5a": [("facts.rs", "(e[0].is_ascii_lowercase() || e[0] == b'S') &&", "e[0].is_ascii_lowercase() &&")],
"5b": [("facts.rs", '["--branches".into(), "--tags".into()]', '["--tags".into(), "--branches".into()]')],
"6a": [("main.rs", ".zip(all).filter(|(_, f)| f.finished)", ".zip(all).filter(|(_, f)| f.finished && f.blockers.is_empty())")],
"6b": [("main.rs", "if facts.blockers.is_empty() && args.yes {", "if facts.blockers.is_empty() || args.yes {")],
"7a": [("main.rs", "if args.size { facts::size(&t.path, || true) }", "if args.size { facts::size(&r.path, || true) }")],
"7b": [("main.rs", "(bytes as f64 / 1024.0, 0)", "(bytes as f64, 0)")],
"10a": [("mainline.rs", '"-p", onto, "-p", tip, "-m"', '"-p", tip, "-p", onto, "-m"')],
"10b": [("mainline.rs", "effects::remove(common, &path, &registered, Mode::Plain)", "effects::remove(common, &path, &registered, Mode::Clean)")],
"11a": [("effects.rs", "!holds(&had, &old)", "!holds(&old, &had)")],
"11b": [("effects.rs",
         "    if let (Some(branch), Some(tip)) = (&note.branch, &note.tip) {\n        let full = format!(\"refs/heads/{branch}\");\n        let file",
         "    if let (Some(branch), Some(tip)) = (&note.branch, &note.head) {\n        let full = format!(\"refs/heads/{branch}\");\n        let file")],
"12a": [("facts.rs", "    let args: Vec<&String> = [head].into_iter().chain(&main.tips).collect();\n", ""),
        ("facts.rs", 'let base = line(git(&repo.dir, &["merge-base"]).args(args)).ok_or(', "let base = main.tips.first().cloned().ok_or(")],
"12b": [("facts.rs", "Some(text(&[known(&form).ok_or(failed)?, new(&form).ok_or(failed)?].concat()))", "Some(text(&known(&form).ok_or(failed)?))")],
"13a": [("main.rs", """    if args.json {
        println!("{}", json!({ "shell": text }))
    } else {
        print!("{text}")
    }
""", """    print!("{text}");
"""), ("main.rs", "fn shell(args: &Args)", "fn shell(_: &Args)")],
"13b": [("main.rs", """        println!("{}", json!({ "path": path, "branch": branch }));
        return Ok(());
""", """        println!("{}", json!({ "path": path, "branch": branch }));
""")],
"17a": [("effects.rs", "if other && (in_bin || attach) {", "if other && in_bin && attach {")],
"17b": [("effects.rs", "if in_bin && to.symlink_metadata().is_ok() {", "if in_bin && to.exists() {")],
"18a": [("mainline.rs", "            Ok(commit.to_string())\n",
         '            let _ = run(&mut effect(&repo.dir, &["push", "--quiet", "origin", &main.name]), None);\n            Ok(commit.to_string())\n')],
"18b": [("mainline.rs", 'Some((own, 0)) => return (Outcome::Ahead, Some(count(own, "commit"))),',
         '''Some((own, 0)) => {
            let _ = run(&mut effect(&repo.dir, &["push", "--quiet", "origin", main]), None);
            return (Outcome::Ahead, Some(count(own, "commit")));
        }''')],
"19a": [("mainline.rs", 'const FETCH: [&str; 5] = ["fetch", "--quiet", "--no-write-fetch-head", "--no-prune", "--no-prune-tags"];',
         'const FETCH: [&str; 4] = ["fetch", "--quiet", "--no-write-fetch-head", "--no-prune-tags"];')],
"19b": [("mainline.rs", '["fetch", "--quiet", "--no-write-fetch-head", "--no-prune", "--no-prune-tags"]',
         '["-c", "fetch.prune=false", "fetch", "--quiet", "--no-write-fetch-head"]')],
"20a": [("mainline.rs", "    if code == 1 {\n", "    if code > 1 {\n")],
"20b": [("mainline.rs", "(Some(tip), _) => Some(merge(&now, &branch, &tip).map_err(|e| no(e.into()))?),",
         """(Some(tip), fetched) => {
            advance(common, String::new(), fetched);
            Some(merge(&now, &branch, &tip).map_err(|e| no(e.into()))?)
        }""")],
}
