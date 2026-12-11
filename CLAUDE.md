# CLAUDE.md

日本語 UI 文言を直す Agent Skill `ux-copy-editor` の公開用リポジトリ（public）。

- スキル本体は `skills/ux-copy-editor/`。作者の手元では `~/.claude/skills/ux-copy-editor` がここへのシンボリックリンクになっている
- バージョンを上げるときは `.claude-plugin/plugin.json`・`.claude-plugin/marketplace.json`・`CHANGELOG.md` の3か所をそろえる。上げるのは基本的にパッチだけ
- 個人の環境に依存するパス（`~/.claude/...` など）や個人情報をスキルに書かない
- ブランチ運用は Git-flow（`main` / `develop` / `<type>/<description>` / `release/v.x.y.z`）。コミットメッセージは英語小文字の短文
