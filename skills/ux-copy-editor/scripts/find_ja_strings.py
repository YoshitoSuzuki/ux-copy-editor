#!/usr/bin/env python3
"""日本語を含むUI文言の候補を一覧にする（標準ライブラリのみ）。

使い方: find_ja_strings.py <パス>... [--include-tests]
出力:   ファイル:行: [str|text] 文言
  str  = 文字列リテラル（"..." '...' `...` \"\"\"...\"\"\"）
  text = リテラルの外にある日本語（JSX・Vue テンプレート・XML のテキストなど）
コメントは除外する。ログや例外メッセージも含まれるので、最終判断は人が行う。
"""
import os
import re
import sys

JA = re.compile(r"[぀-ヿ㐀-鿿ｦ-ﾟ]")

EXTS = {
    ".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".vue", ".svelte", ".astro",
    ".html", ".dart", ".swift", ".kt", ".kts", ".java", ".m", ".mm",
    ".json", ".arb", ".strings", ".stringsdict", ".xcstrings", ".xml",
    ".yml", ".yaml", ".py", ".rb", ".php",
}
HASH_COMMENT = {".yml", ".yaml", ".py", ".rb"}
SKIP_DIRS = {
    "node_modules", ".git", "build", "dist", ".next", ".nuxt", ".output", "out",
    "Pods", "Carthage", ".dart_tool", ".gradle", "DerivedData", "vendor",
    "coverage", ".venv", "venv", "__pycache__", ".build", ".svelte-kit",
}
TEST_PAT = re.compile(
    r"(\.test\.|\.spec\.|_test\.|Tests?\.swift$|Test\.kt$|(^|/)(__tests__|tests?|Tests|androidTest|e2e|fixtures?|__mocks__)/)"
)


def scan(text, ext):
    """(行, 種類, 文言) を返す。"""
    out = []
    i, n, line = 0, len(text), 1
    buf, buf_line = [], 1

    def flush():
        s = "".join(buf).strip()
        if s and JA.search(s):
            out.append((buf_line, "text", " ".join(s.split())))
        buf.clear()

    while i < n:
        c = text[i]
        two = text[i:i + 2]
        # コメント
        if ext not in HASH_COMMENT and two == "//" and (i == 0 or text[i - 1] != ":"):
            j = text.find("\n", i)
            i = n if j < 0 else j
            continue
        if ext in HASH_COMMENT and c == "#":
            j = text.find("\n", i)
            i = n if j < 0 else j
            continue
        if two == "/*":
            j = text.find("*/", i + 2)
            j = n if j < 0 else j + 2
            line += text.count("\n", i, j)
            i = j
            continue
        if text.startswith("<!--", i):
            j = text.find("-->", i + 4)
            j = n if j < 0 else j + 3
            line += text.count("\n", i, j)
            i = j
            continue
        # 複数行の文字列（""" と `）
        if text.startswith('"""', i) or c == "`":
            q = '"""' if c == '"' else "`"
            j, start = i + len(q), line
            while j < n and not text.startswith(q, j):
                j += 2 if text[j] == "\\" else 1
            body = text[i + len(q):j]
            if JA.search(body):
                flush()
                out.append((start, "str", " ".join(body.split())))
            line += text.count("\n", i, min(j + len(q), n))
            i = j + len(q)
            continue
        # 1行の文字列（" と '）。同じ行で閉じなければ普通の文字として扱う
        if c in "\"'":
            j = i + 1
            while j < n and text[j] not in (c, "\n"):
                j += 2 if text[j] == "\\" else 1
            if j < n and text[j] == c:
                body = text[i + 1:j]
                if JA.search(body):
                    flush()
                    out.append((line, "str", body))
                i = j + 1
                continue
        # リテラルの外のテキスト（タグや記号で区切る）
        if c in "<>{}\n;":
            flush()
            if c == "\n":
                line += 1
            buf_line = line
            i += 1
            continue
        if not buf:
            buf_line = line
        buf.append(c)
        i += 1
    flush()
    return out


def iter_files(paths, include_tests):
    for p in paths:
        if os.path.isfile(p):
            yield p
            continue
        for root, dirs, files in os.walk(p):
            dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and not d.startswith("."))
            for f in sorted(files):
                path = os.path.join(root, f)
                if os.path.splitext(f)[1] not in EXTS:
                    continue
                if not include_tests and TEST_PAT.search(path):
                    continue
                yield path


def main():
    args = sys.argv[1:]
    include_tests = "--include-tests" in args
    paths = [a for a in args if not a.startswith("--")] or ["."]
    total = 0
    for path in iter_files(paths, include_tests):
        try:
            with open(path, encoding="utf-8") as fh:
                text = fh.read()
        except (UnicodeDecodeError, OSError):
            continue
        for ln, kind, s in scan(text, os.path.splitext(path)[1]):
            if len(s) > 120:
                s = s[:117] + "..."
            print(f"{path}:{ln}: [{kind}] {s}")
            total += 1
    print(f"-- {total} 件", file=sys.stderr)


if __name__ == "__main__":
    main()
