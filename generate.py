import csv
from collections import Counter
from pathlib import Path

PAIN_KEYWORDS = [
    "エラー", "できない", "わからない", "失敗", "動かない",
    "不具合", "困って", "解決", "問題", "原因"
]

DOCS_DIR = Path("docs")
ARTICLES_DIR = DOCS_DIR / "articles"

def load_data():
    rows = []
    with open("../welldigger/teratail_unsolved.csv", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            tags = [t.strip() for t in row["tags"].split("|") if t.strip()]
            keywords = [kw for kw in PAIN_KEYWORDS if kw in row["title"]]
            rows.append({
                "title": row["title"],
                "url":   row["url"],
                "tags":  tags,
                "keywords": keywords,
            })
    return rows

def get_tag_stats(rows):
    tag_counter = Counter()
    pain_counter = Counter()
    tag_questions = {}

    for row in rows:
        for tag in row["tags"]:
            tag_counter[tag] += 1
            if row["keywords"]:
                pain_counter[tag] += 1
            if tag not in tag_questions:
                tag_questions[tag] = []
            tag_questions[tag].append(row)

    return tag_counter, pain_counter, tag_questions

def render_article(tag, questions, total, pain_count):
    pain_rate = round(pain_count / total * 100) if total else 0
    pain_qs = [q for q in questions if q["keywords"]][:10]

    items_html = ""
    for q in pain_qs:
        kw_badges = " ".join(
            f'<span class="badge">{kw}</span>' for kw in q["keywords"]
        )
        items_html += f"""
        <div class="card">
          <a href="{q['url']}" target="_blank" rel="noopener">{q['title']}</a>
          <div class="badges">{kw_badges}</div>
        </div>
        """

    return f"""<!DOCTYPE html>
<html lang="ja">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{tag}の困りごと事例集 | Welldigger</title>
  <meta name="description" content="{tag}に関する未解決の困りごと{total}件を分析。困りごと率{pain_rate}%。エンジニアがつまずくポイントをまとめました。">
  <link rel="stylesheet" href="../style.css">
</head>
<body>
  <header>
    <a href="../index.html">🛢 Welldigger</a>
  </header>
  <main>
    <h1>{tag} の困りごと事例集</h1>
    <div class="meta">
      質問数: <strong>{total}件</strong> ／
      困りごと率: <strong>{pain_rate}%</strong> ／
      困りごと含む質問: <strong>{pain_count}件</strong>
    </div>
    <h2>困りごとを含む質問一覧</h2>
    {items_html if items_html else '<p>該当する質問が見つかりませんでした。</p>'}
  </main>
  <footer>
    <p>データソース: <a href="https://teratail.com" target="_blank">teratail</a></p>
  </footer>
</body>
</html>"""

def render_index(tag_counter, pain_counter, top_n=20):
    rows_html = ""
    for tag, total in tag_counter.most_common(top_n):
        pain = pain_counter.get(tag, 0)
        rate = round(pain / total * 100) if total else 0
        slug = tag.replace(" ", "_").replace("/", "_").replace("(", "").replace(")", "")
        rows_html += f"""
        <tr>
          <td><a href="articles/{slug}.html">{tag}</a></td>
          <td>{total}</td>
          <td>{pain}</td>
          <td>{rate}%</td>
        </tr>"""

    return f"""<!DOCTYPE html>
<html lang="ja">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Welldigger — エンジニア困りごと需要マップ</title>
  <meta name="description" content="teratailの未解決質問1000件を分析。エンジニアがつまずく技術領域と困りごとパターンを可視化します。">
  <link rel="stylesheet" href="style.css">
</head>
<body>
  <header>
    <a href="index.html">🛢 Welldigger</a>
  </header>
  <main>
    <h1>エンジニア困りごと需要マップ</h1>
    <p>teratail未解決質問 1,000件を分析した結果です。タグをクリックすると詳細を見られます。</p>
    <table>
      <thead>
        <tr>
          <th>技術タグ</th>
          <th>質問数</th>
          <th>困りごと含む</th>
          <th>困りごと率</th>
        </tr>
      </thead>
      <tbody>
        {rows_html}
      </tbody>
    </table>
  </main>
  <footer>
    <p>データソース: <a href="https://teratail.com" target="_blank">teratail</a></p>
  </footer>
</body>
</html>"""

def render_css():
    return """* { box-sizing: border-box; margin: 0; padding: 0; }
body { font-family: 'Helvetica Neue', Arial, sans-serif; color: #222; background: #f9f9f9; }
header { background: #1a1a2e; padding: 1rem 2rem; }
header a { color: #e0e0e0; text-decoration: none; font-size: 1.2rem; font-weight: bold; }
main { max-width: 900px; margin: 2rem auto; padding: 0 1rem; }
h1 { font-size: 1.8rem; margin-bottom: 0.5rem; }
h2 { font-size: 1.2rem; margin: 1.5rem 0 0.8rem; }
.meta { color: #555; margin-bottom: 1.5rem; font-size: 0.95rem; }
table { width: 100%; border-collapse: collapse; margin-top: 1rem; }
th, td { padding: 0.7rem 1rem; text-align: left; border-bottom: 1px solid #ddd; }
th { background: #1a1a2e; color: #fff; }
tr:hover { background: #f0f0f0; }
a { color: #0057b8; }
.card { background: #fff; border: 1px solid #ddd; border-radius: 6px;
        padding: 0.8rem 1rem; margin-bottom: 0.8rem; }
.card a { display: block; margin-bottom: 0.4rem; font-weight: bold; }
.badges { display: flex; gap: 0.4rem; flex-wrap: wrap; }
.badge { background: #e8f0fe; color: #1a56db; padding: 0.2rem 0.5rem;
         border-radius: 4px; font-size: 0.8rem; }
footer { text-align: center; padding: 2rem; color: #888; font-size: 0.85rem; }"""

def main():
    rows = load_data()
    tag_counter, pain_counter, tag_questions = get_tag_stats(rows)

    # CSS
    (DOCS_DIR / "style.css").write_text(render_css(), encoding="utf-8")
    print("style.css 生成")

    # トップページ
    (DOCS_DIR / "index.html").write_text(
        render_index(tag_counter, pain_counter), encoding="utf-8"
    )
    print("index.html 生成")

    # 各タグの記事ページ
    count = 0
    for tag, total in tag_counter.most_common(20):
        pain = pain_counter.get(tag, 0)
        slug = tag.replace(" ", "_").replace("/", "_").replace("(", "").replace(")", "")
        html = render_article(tag, tag_questions[tag], total, pain)
        (ARTICLES_DIR / f"{slug}.html").write_text(html, encoding="utf-8")
        count += 1

    print(f"記事ページ {count}件 生成")
    print("完了")

if __name__ == "__main__":
    main()