import os
import datetime
import json
import re # 正規表現モジュールをインポート

# Daily Paper に関する情報まとめ.md のパス
DAILY_PAPER_INFO_PATH = "Papers/DailyPaper/Daily Paper に関する情報まとめ.md"

def create_daily_paper_notes(year, week_number, papers):
    """
    指定された週の論文情報に基づいて、ディレクトリと各論文のMarkdownノートを生成します。

    Args:
        year (int): 年 (例: 2025)
        week_number (int): 週番号 (例: 25)
        papers (list): 各論文の情報を辞書で持つリスト
    """
    base_dir = "Papers/DailyPaper"
    week_dir_name = f"{year}-W{week_number:02d}"
    target_path = os.path.join(base_dir, week_dir_name)

    os.makedirs(target_path, exist_ok=True)
    print(f"ディレクトリを作成しました: {target_path}")

    for paper in papers:
        title = paper.get("title", "No Title")
        url = paper.get("url", "")
        conference = paper.get("conference", "N/A")
        paper_year = paper.get("year", "N/A")

        safe_title = "".join([c if c.isalnum() or c in " _-" else "_" for c in title])
        if len(safe_title) > 100:
            safe_title = safe_title[:100] + "..."
        file_name = f"{safe_title}.md"
        file_path = os.path.join(target_path, file_name)

        content = f"""---
title: "{title}"
url: "{url}"
conference: "{conference}"
year: "{paper_year}"
tags: [{conference.replace(' ', '_').replace('/', '_')}, {paper_year}]
---

# {title}

**URL**: {url}
**Conference**: {conference}
**Year**: {paper_year}
gemini: 
notebooklm: 

## My Notes

"""

        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"論文ノートを作成しました: {file_path}")

def parse_markdown_papers(markdown_content):
    """
    Markdown形式の論文リストを解析して、論文情報のリストを返します。
    
    Args:
        markdown_content (str): Markdown形式の論文リスト
        
    Returns:
        list: 論文情報の辞書のリスト
    """
    papers = []
    current_paper = {}
    
    # 行ごとに処理
    for line in markdown_content.strip().split('\n'):
        line = line.strip()
        
        # 空行はスキップ
        if not line:
            continue
            
        # 曜日で始まる行（新しい論文の開始）
        if line.startswith(('Monday:', 'Tuesday:', 'Wednesday:', 'Thursday:', 'Friday:')):
            if current_paper:
                papers.append(current_paper)
            current_paper = {'title': line.split(':', 1)[1].strip()}
            
        # URL行
        elif line.startswith('- URL:'):
            url_match = re.search(r'\[(.*?)\]\((.*?)\)', line)
            if url_match:
                current_paper['url'] = url_match.group(2)
                
        # 会議名行
        elif line.startswith('- conf:'):
            current_paper['conference'] = line.split(':', 1)[1].strip()
            
        # 年行
        elif line.startswith('- year:'):
            current_paper['year'] = line.split(':', 1)[1].strip()
    
    # 最後の論文を追加
    if current_paper:
        papers.append(current_paper)
        
    return papers

def extract_papers_from_markdown(markdown_content):
    """
    Markdownコンテンツから<!-- WEEKLY_PAPERS_INPUT_START -->と<!-- WEEKLY_PAPERS_INPUT_END -->
    マーカーで囲まれた論文リストを抽出します。
    """
    match = re.search(r'<!-- WEEKLY_PAPERS_INPUT_START -->\s*(.*?)\s*<!-- WEEKLY_PAPERS_INPUT_END -->', markdown_content, re.DOTALL)
    if match:
        papers_markdown = match.group(1)
        try:
            papers = parse_markdown_papers(papers_markdown)
            return papers
        except Exception as e:
            print(f"エラー: 論文リストの解析に失敗しました: {str(e)}")
            return []
    else:
        print("警告: Daily Paper に関する情報まとめ.md に論文リストの入力セクションが見つかりません。")
        return []

def generate_markdown_output(year, week_number, papers):
    """
    処理された論文リストをDaily Paper に関する情報まとめ.mdに追記するためのMarkdownと、
    入力セクションをクリアするためのMarkdownを生成します。
    """
    # 実績セクションに追加するMarkdown
    実績markdown = f"\n## {year}-W{week_number:02d}\n```\n"
    for paper in papers:
        実績markdown += f"Monday: {paper.get('title', 'No Title')}\n"
        実績markdown += f"- URL: {paper.get('url', '')}\n"
        実績markdown += f"- conf: {paper.get('conference', 'N/A')}\n"
        実績markdown += f"- year: {paper.get('year', 'N/A')}\n\n"
    実績markdown += f"```\n"

    # 入力セクションをクリアするためのMarkdown
    クリアmarkdown = """<!-- WEEKLY_PAPERS_INPUT_START -->
Monday: 論文タイトル
- URL: [タイトル](https://example.com/paper.pdf)
- conf: 会議名
- year: 202X

Tuesday: 論文タイトル
- URL: [タイトル](https://example.com/paper.pdf)
- conf: 会議名
- year: 202X

Wednesday: 論文タイトル
- URL: [タイトル](https://example.com/paper.pdf)
- conf: 会議名
- year: 202X

Thursday: 論文タイトル
- URL: [タイトル](https://example.com/paper.pdf)
- conf: 会議名
- year: 202X

Friday: 論文タイトル
- URL: [タイトル](https://example.com/paper.pdf)
- conf: 会議名
- year: 202X
<!-- WEEKLY_PAPERS_INPUT_END -->"""

    return 実績markdown, クリアmarkdown

if __name__ == "__main__":
    # 現在の日付から年とISO週番号を自動取得
    today = datetime.date.today()
    target_year = today.isocalendar().year
    target_week_number = today.isocalendar().week

    print(f"現在の年: {target_year}, 週番号 (ISO): {target_week_number}")

    # Daily Paper に関する情報まとめ.mdから論文リストを読み込む
    weekly_papers = []
    try:
        with open(DAILY_PAPER_INFO_PATH, "r", encoding="utf-8") as f:
            markdown_content = f.read()
        weekly_papers = extract_papers_from_markdown(markdown_content)

        if not weekly_papers:
            print("処理すべき論文が見つかりませんでした。Daily Paper に関する情報まとめ.md の入力セクションを確認してください。")
            exit() # 論文が見つからない場合はスクリプトを終了

    except FileNotFoundError:
        print(f"エラー: {DAILY_PAPER_INFO_PATH} が見つかりません。")
        exit() # ファイルが見つからない場合はスクリプトを終了

    create_daily_paper_notes(target_year, target_week_number, weekly_papers)

    # 更新用のMarkdownを生成
    実績markdown, クリアmarkdown = generate_markdown_output(target_year, target_week_number, weekly_papers)

    print("\n---\n")
    print("スクリプトの実行が完了しました。")
    print("生成されたファイルを確認してください。")
    print("\n!!!重要!!!: 以下のMarkdownをコピーして、`Papers/DailyPaper/Daily Paper に関する情報まとめ.md` ファイルを更新してください。\n")
    print("--- コピーして「実際の daily paper 実績」の最後に追加 ---\n")
    print(実績markdown)
    print("\n--- コピーして「次週の論文リスト」の入力セクションを置き換え ---\n")
    print(クリアmarkdown)
    print("\n---\n") 