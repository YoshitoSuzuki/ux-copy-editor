# ux-copy-editor

コードに書かれている日本語の UI 文言（ボタン・ダイアログ・エラー・Toast・プレースホルダーなど）を、
実際の Web サービスやアプリで使われている自然で短い日本語に直す Agent Skill です。

誤字脱字を直すスキルではありません。ユーザーがその画面で何をすればいいか、ひと目で分かる言葉に直すことを目的にしています。
Claude Code で使うことを想定して作っています（Agent Skills に対応したほかのエージェントでも使えます）。

## Before → After

| 部品 | Before | After |
|---|---|---|
| 成功通知 | データの保存処理が正常に完了しました | 保存しました |
| ボタン | 保存処理を実行する | 保存 |
| 確認ダイアログ | 本当に削除処理を実行しますか？ | 削除しますか？ |
| エラー | 処理に失敗しました | 保存できませんでした。もう一度お試しください |
| バリデーション | パスワードの文字数が不足しています | 8文字以上で入力してください |
| プレースホルダー | メールアドレスを入力してください | 例: name@example.com |
| Empty State | データが存在しません | まだプロジェクトがありません |

実際には、1件ごとに次の形で結果を返します。

````markdown
#### 1. 成功通知: 保存の完了

**Before** `src/components/EditForm.tsx:5`

```tsx
toast.success("データの保存処理が正常に完了しました");
```

**After**

```tsx
toast.success("保存しました");
```

**理由**: 「データの」「処理が」「正常に」はどれも情報がない。成功通知は動詞の過去形だけで伝わる。
````

文脈によって答えが変わる文言（確認ダイアログの強さ、対象ユーザーによる言葉の選び方など）は、
推奨案を Option A に置き、Option B・C と並べて出します。

## 特徴

- **ロジックには触れません。** 変えるのはユーザーに見える文字列の中身だけです。キー名・変数名・補間（`{name}`・`%@`・`\(value)` など）・HTML タグはそのまま残します
- **すでに自然な文言は直しません。** 直す理由を1行で言えないものは、好みの問題として提案しません
- **プロジェクトの流儀に合わせます。** 「保存」型か「保存する」型か、です・ます調か常体かを既存の文言から読み取り、多数派にそろえます。プロジェクトの `CLAUDE.md` やスタイルガイドに文言のルールがあれば、そちらを優先します
- **頼まれるまで書き換えません。** まず提案を出し、「反映して」と言われたときだけファイルを直します
- **i18n ファイルにも対応しています。** `ja.json`・`Localizable.strings`・`.xcstrings`・`strings.xml`・`.arb` など

対象のフレームワーク: React / Next.js / Vue / Nuxt / Svelte / Flutter / Swift / Kotlin / React Native など

## インストール

### Claude Code のプラグインとして入れる

Claude Code で次の2行を実行します。

```text
/plugin marketplace add YoshitoSuzuki/ux-copy-editor
/plugin install ux-copy-editor@ux-copy-editor
```

### skills CLI で入れる

```bash
npx skills add YoshitoSuzuki/ux-copy-editor
```

### 手動で入れる

```bash
git clone https://github.com/YoshitoSuzuki/ux-copy-editor.git
cp -R ux-copy-editor/skills/ux-copy-editor ~/.claude/skills/
```

プロジェクトだけで使う場合は、`~/.claude/skills/` の代わりにプロジェクトの `.claude/skills/` にコピーします。

## 使い方

Claude Code に次のように頼むと、スキルが使われます。

```text
src/ 以下の UI の文言を見直して
エラーメッセージを自然な日本語にして
設定画面のラベルをレビューして
```

結果を確認して問題が無ければ、「反映して」と伝えるとファイルを書き換えます。
反映したあとは、型チェック・リンター・テストがあれば実行し、壊していないことを確かめます。

### 文言を一覧にするスクリプト

スキルには、日本語を含む文字列を一覧にするスクリプトが入っています（Python 標準ライブラリだけで動きます）。
スキルの中で自動的に使われますが、単体でも実行できます。

```bash
python3 skills/ux-copy-editor/scripts/find_ja_strings.py src
```

```text
-- 3 件
src/EditForm.tsx:5: [str] データの保存処理が正常に完了しました
src/EditForm.tsx:9: [str] メールアドレスを入力してください
src/EditForm.tsx:10: [text] 保存処理を実行する
```

コメントは除外します。`node_modules`・`build`・`Pods`・テストファイルなども既定で除外します（テストも含めるときは `--include-tests`）。

## できないこと

- 画面に出るかどうかをスクリプトでは判定できません。ログや例外の内部メッセージも一覧に出るため、どれが UI の文言かは Claude がコードを読んで判断します
- 文言では解決できない問題（説明が長すぎる画面、元に戻す手段が無い操作など）は書き換えず、「気になった点」として報告します
- 日本語以外の文言は対象外です

## リポジトリの構成

```text
.claude-plugin/         Claude Code のプラグイン定義
skills/ux-copy-editor/
├── SKILL.md            スキルの手順
├── references/
│   ├── system-prompt.md    役割と判断の軸
│   ├── review-criteria.md  部品ごとの書き方と言い換え表
│   ├── output-template.md  結果の出し方
│   └── extraction.md       文言の探し方、触ってはいけないもの
└── scripts/
    └── find_ja_strings.py  日本語の文字列を一覧にするスクリプト
```

## ライセンス

[MIT](LICENSE)
