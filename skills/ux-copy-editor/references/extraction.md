# 文言の探し方と、触ってはいけないもの

## まず i18n ファイルを探す

翻訳ファイルがあるプロジェクトでは、文言の実体はそちらにある。ソースではなく翻訳ファイルの値を直す。

| フレームワーク | 主な場所 |
|---|---|
| React / Next.js（i18next・next-intl・react-intl） | `locales/ja/*.json`・`messages/ja.json`・`public/locales/ja/` |
| Vue / Nuxt（vue-i18n・@nuxtjs/i18n） | `locales/ja.json`・`lang/ja.ts`・SFC の `<i18n>` ブロック |
| Flutter | `lib/l10n/app_ja.arb`（`intl_ja.arb`） |
| Swift（iOS / macOS） | `ja.lproj/Localizable.strings`・`Localizable.xcstrings`（String Catalog の `ja` の値） |
| Kotlin（Android） | `res/values-ja/strings.xml`（日本語が既定なら `res/values/strings.xml`） |
| React Native | `i18n/ja.json`・`locales/ja.ts` |

```bash
rg --files | rg -i '(^|/)(ja|ja-JP|ja_JP)(\.|/)|_ja\.arb$|values-ja/|ja\.lproj/|\.xcstrings$'
```

## 直書きの文言

翻訳ファイルが無い、または一部だけ直書きのときは、スクリプトで候補を出す。

```bash
python3 <このスキルのディレクトリ>/scripts/find_ja_strings.py <パス> [--include-tests]
```

既定で `node_modules`・`build`・`dist`・`.next`・`Pods`・`.dart_tool`・テストファイルなどは除外する。

## 対象にするもの・しないもの

| 対象にする | 対象にしない |
|---|---|
| JSX / テンプレートのテキスト、`Text()`・`Text("")`・`Label` | `console.log`・`print`・`Log.d`・`logger.*` の中身 |
| `title`・`label`・`placeholder`・`aria-label`・`alt` の値 | 例外の内部メッセージ（`throw new Error(...)` で画面に出ないもの） |
| `toast`・`alert`・`snackbar`・`showDialog`・`Alert` の文字列 | テストの期待値・フィクスチャ・シードデータ |
| バリデーションのメッセージ（zod・yup・vee-validate・Form validator など） | コメント・ドキュメント |
| `<title>`・`meta description`（ページの見出しとして見えるもの） | API に送る値・DB に保存される区分値・列挙型の値 |
| 通知（push・メール本文テンプレート）※依頼の範囲に含まれるとき | 文字列比較に使われている文字列（`if (status === "完了")` など） |

**画面に出るかどうか判断できないもの**は、提案に「表示箇所を確認できなかった」と書いて、確定案ではなく Option として出す。

## 文字列そのものが値として使われているとき

`status === "完了"` のように、文言がロジックの比較・キー・DB の値を兼ねていることがある。
この文字列を書き換えるとロジックが壊れるので、**変更しない**。表示用のラベルを分けるべきだと考えたら「気になった点」に書く。

```bash
rg -F '"<変えたい文言>"'   # 比較・キーとして使われていないか確かめる
```

## 残さなければいけない部分

文言を書き換えるときも、次は一文字も変えない。

- 補間: `{name}`・`{{count}}`・`${value}`・`%@`・`%d`・`%1$s`・`\(value)`・`$name`・`{count, plural, ...}`
- タグ: `<b>`・`<Trans>` の子要素・`<a href>`・Markdown 記法
- エスケープ: `\n`・`\"`・`&amp;`・`'`（strings.xml の `\'`）
- 複数形・性別の分岐の構造（ICU MessageFormat・`.stringsdict`・`plurals`）

補間の位置を変えたほうが自然な日本語になるときは、補間の名前を保ったまま語順だけを変える
（`"{count} items deleted"` 由来の `"{count}件のアイテムが削除されました"` → `"{count}件を削除しました"`）。
