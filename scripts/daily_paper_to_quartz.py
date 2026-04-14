"""
Daily Paper to Quartz 変換スクリプト

このスクリプトは、Papers/DailyPaper にある論文情報を
quartz/content にMarkdown形式で出力し、Quartzリポジトリにコミット・プッシュします。

【使用方法】
1. ルートディレクトリから直接実行
   - 現在の週を処理: python3 scripts/daily_paper_to_quartz.py
   - 特定の週を処理: python3 scripts/daily_paper_to_quartz.py [年] [週番号]
   
   例: python3 scripts/daily_paper_to_quartz.py 2025 28

【実行後の流れ】
1. 指定された週のDaily Paperディレクトリから論文ファイルを検索
2. 見つかった論文を一覧表示（通常5つの論文）
3. 処理したい論文を選択:
   - 1-5: 個別の論文を選択
   - 6: すべての論文を選択
   - 0: キャンセル
4. 選択された論文の内容をサマリーMarkdownとして quartz/content/{年}/W{週番号}/{年月日}.md に出力
5. Quartzディレクトリで git add, commit, push を自動実行
6. Quartzサイトに論文サマリーが公開される

【出力ファイル】
- 場所: quartz/content/{年}/W{週番号}/{年月日}.md
- 内容: 論文の詳細情報、URL、会議名、年、My Notesセクション
- 単一論文選択時: 論文タイトルがメインタイトルになる
- 複数論文選択時: 週次サマリー形式になる

【注意事項】
- ルートディレクトリから実行してください
- quartzディレクトリは別のGitリポジトリとして管理されています
- 実行前にquartzディレクトリがpushできる状態であることを確認してください
- 午前4時までは前日として扱われます（深夜作業時の日付調整）
"""

import os
import datetime
import subprocess
import sys
from pathlib import Path

def get_default_branch() -> str:
    """origin の HEAD branch を取得。失敗時は 'main' を既定とする。"""
    try:
        res = subprocess.run(["git", "remote", "show", "origin"], capture_output=True, text=True, check=True)
        for line in res.stdout.splitlines():
            line_stripped = line.strip()
            if line_stripped.lower().startswith("head branch:"):
                return line_stripped.split(":", 1)[1].strip()
    except Exception:
        pass
    return "main"

def ensure_on_branch(target: str | None = None) -> None:
    """detached HEAD の場合や別ブランチの場合、指定ブランチへ切替えて最新化する。"""
    if target is None:
        target = get_default_branch()
    # 現在のブランチ名を取得（detachedなら 'HEAD'）
    res = subprocess.run(["git", "rev-parse", "--abbrev-ref", "HEAD"], capture_output=True, text=True)
    current = (res.stdout or "").strip()
    if current == target:
        return
    # detached や別ブランチ → 指定ブランチへ
    subprocess.run(["git", "fetch", "origin"], check=True)
    # まずは通常の switch を試みる
    code = subprocess.run(["git", "switch", target]).returncode
    if code != 0:
        # 追従ブランチを新規作成して切替
        subprocess.run(["git", "switch", "-c", target, f"origin/{target}"], check=True)
    subprocess.run(["git", "pull"], check=True)

def get_current_week_info():
    """現在の日付から年、週番号、日付情報を取得（午前4時までは前日として扱う）"""
    import datetime as dt
    now = dt.datetime.now()
    
    # 午前4時前の場合は前日として扱う
    if now.hour < 4:
        target_date = (now - dt.timedelta(days=1)).date()
    else:
        target_date = now.date()
    
    year = target_date.isocalendar().year
    week_number = target_date.isocalendar().week
    month = target_date.strftime("%m")
    day = target_date.strftime("%d")
    return year, week_number, month, day, target_date

def find_paper_files(year, week_number):
    """指定された週の論文ファイルを検索"""
    daily_paper_dir = f"Papers/DailyPaper/{year}-W{week_number:02d}"
    
    if not os.path.exists(daily_paper_dir):
        print(f"警告: {daily_paper_dir} が存在しません。")
        return []
    
    paper_files = []
    for file in os.listdir(daily_paper_dir):
        if file.endswith('.md') and not file.startswith('attachmen'):
            paper_files.append(os.path.join(daily_paper_dir, file))
    
    return paper_files

def select_papers_interactive(paper_files):
    """論文を対話的に選択"""
    if not paper_files:
        print("選択できる論文がありません。")
        return []
    
    print("\n利用可能な論文:")
    for i, file_path in enumerate(paper_files, 1):
        file_name = os.path.basename(file_path)
        paper_title = file_name.replace('.md', '').replace('_', ' ')
        print(f"{i}. {paper_title}")
    
    print(f"{len(paper_files) + 1}. すべての論文")
    print("0. キャンセル")
    
    while True:
        try:
            choice = input(f"\n処理したい論文を選択してください (0-{len(paper_files) + 1}): ").strip()
            
            if choice == "0":
                print("処理をキャンセルします。")
                return []
            elif choice == str(len(paper_files) + 1):
                print("すべての論文を処理します。")
                return paper_files
            else:
                choice_num = int(choice)
                if 1 <= choice_num <= len(paper_files):
                    selected_file = paper_files[choice_num - 1]
                    file_name = os.path.basename(selected_file)
                    paper_title = file_name.replace('.md', '').replace('_', ' ')
                    print(f"選択された論文: {paper_title}")
                    return [selected_file]
                else:
                    print(f"無効な選択です。0から{len(paper_files) + 1}の間で選択してください。")
        except ValueError:
            print("数値を入力してください。")
        except KeyboardInterrupt:
            print("\n処理をキャンセルします。")
            return []

def read_paper_content(file_path):
    """論文ファイルの内容を読み取り、メタデータと本文を分離"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # メタデータ部分と本文部分を分離
        if content.startswith('---'):
            parts = content.split('---', 2)
            if len(parts) >= 3:
                metadata = parts[1].strip()
                main_content = parts[2].strip()
                return metadata, main_content
        
        return "", content
    except Exception as e:
        print(f"エラー: {file_path} の読み取りに失敗しました: {e}")
        return "", ""

def create_summary_markdown(paper_files, year, week_number, month, day):
    """論文ファイルからサマリーMarkdownを作成"""
    if not paper_files:
        return f"""---
title: "Daily Paper Summary - {year}-W{week_number:02d}"
date: "{year}-{month}-{day}"
tags: ["daily-paper", "weekly-summary", "{year}", "W{week_number:02d}"]
---

# Daily Paper Summary - {year}-W{week_number:02d} ({year}-{month}-{day})

この週には処理された論文がありませんでした。

"""

    # 単一論文の場合はその論文のタイトルを使用
    if len(paper_files) == 1:
        metadata, _ = read_paper_content(paper_files[0])
        paper_title = ""
        if metadata:
            for line in metadata.split('\n'):
                if line.startswith('title:'):
                    paper_title = line.split(':', 1)[1].strip().strip('"')
                    break
        
        if not paper_title:
            paper_title = os.path.basename(paper_files[0]).replace('.md', '').replace('_', ' ')
        
        summary_content = f"""---
title: "{paper_title}"
date: "{year}-{month}-{day}"
tags: ["daily-paper", "single-paper", "{year}", "W{week_number:02d}"]
---

# {paper_title}

読んだ論文の詳細まとめ ({year}-{month}-{day})

"""
    else:
        summary_content = f"""---
title: "Daily Paper Summary - {year}-W{week_number:02d} ({len(paper_files)} papers)"
date: "{year}-{month}-{day}"
tags: ["daily-paper", "weekly-summary", "{year}", "W{week_number:02d}"]
---

# Daily Paper Summary - {year}-W{week_number:02d} ({year}-{month}-{day})

この週に読んだ{len(paper_files)}つの論文のまとめです。

"""

    for i, file_path in enumerate(paper_files, 1):
        metadata, main_content = read_paper_content(file_path)
        
        # ファイル名から論文タイトルを取得
        file_name = os.path.basename(file_path)
        paper_title = file_name.replace('.md', '').replace('_', ' ')
        
        # メタデータから情報を抽出
        title_line = ""
        url_line = ""
        conference_line = ""
        year_line = ""
        
        if metadata:
            for line in metadata.split('\n'):
                if line.startswith('title:'):
                    title_line = line.split(':', 1)[1].strip().strip('"')
                elif line.startswith('url:'):
                    url_line = line.split(':', 1)[1].strip().strip('"')
                elif line.startswith('conference:'):
                    conference_line = line.split(':', 1)[1].strip().strip('"')
                elif line.startswith('year:'):
                    year_line = line.split(':', 1)[1].strip().strip('"')
        
        # 論文情報をサマリーに追加（単一論文の場合は番号を付けない）
        if len(paper_files) == 1:
            summary_content += f"\n## 論文情報\n\n"
        else:
            summary_content += f"\n## {i}. {title_line if title_line else paper_title}\n\n"
        
        if url_line:
            summary_content += f"**URL**: {url_line}\n"
        if conference_line:
            summary_content += f"**Conference**: {conference_line}\n"
        if year_line:
            summary_content += f"**Year**: {year_line}\n"
        
        summary_content += "\n"
        
        # My Notes セクションを抽出
        if "## My Notes" in main_content:
            notes_section = main_content.split("## My Notes", 1)[1].strip()
            if notes_section:
                summary_content += f"### Notes\n{notes_section}\n"
        
        summary_content += "\n---\n"

    return summary_content

def create_quartz_output(year, week_number, month, day, summary_content):
    """Quartzディレクトリに出力ファイルを作成"""
    # ディレクトリ作成
    quartz_dir = f"quartz/content/{year}/W{week_number:02d}"
    os.makedirs(quartz_dir, exist_ok=True)
    
    # ファイル名は日付のみ
    output_file = f"{quartz_dir}/{year}{month}{day}.md"
    
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(summary_content)
        print(f"サマリーファイルを作成しました: {output_file}")
        return output_file
    except Exception as e:
        print(f"エラー: {output_file} の作成に失敗しました: {e}")
        return None

def git_commit_and_push(output_file, year, week_number, month, day):
    """Quartzディレクトリでのgit操作を実行"""
    quartz_dir = "quartz"
    
    try:
        # quartzディレクトリに移動してgit操作を実行
        os.chdir(quartz_dir)
        
        # git add
        relative_file = output_file.replace("quartz/", "")
        subprocess.run(["git", "add", relative_file], check=True)
        print(f"git add {relative_file} を実行しました。")
        
        # git commit
        commit_message = f"Add daily paper summary for {year}-W{week_number:02d} ({year}-{month}-{day})"
        subprocess.run(["git", "commit", "-m", commit_message], check=True)
        print(f"git commit を実行しました: {commit_message}")
        
        # git push
        subprocess.run(["git", "push"], check=True)
        print("git push を実行しました。")
        
    except subprocess.CalledProcessError as e:
        print(f"Git操作でエラーが発生しました: {e}")
        return False
    except Exception as e:
        print(f"予期しないエラーが発生しました: {e}")
        return False
    finally:
        # 元のディレクトリに戻る
        os.chdir("..")
    
    return True

def main():
    """メイン処理"""
    print("Daily Paper to Quartz 変換スクリプトを開始します...")
    
    # コマンドライン引数で週を指定可能
    if len(sys.argv) >= 3:
        try:
            year = int(sys.argv[1])
            week_number = int(sys.argv[2])
            # 指定された週の月曜日を計算
            import datetime as dt
            jan_1 = dt.datetime(year, 1, 1)
            week_1_monday = jan_1 - dt.timedelta(days=jan_1.weekday())
            target_monday = week_1_monday + dt.timedelta(weeks=week_number-1)
            month = target_monday.strftime("%m")
            day = target_monday.strftime("%d")
            print(f"手動指定: {year}-W{week_number:02d} ({year}-{month}-{day})")
        except ValueError:
            print("エラー: 年と週番号は数値で指定してください")
            return
    else:
        # 現在の週情報を取得（午前4時までは前日として扱う）
        import datetime as dt
        year, week_number, month, day, target_date = get_current_week_info()
        now = dt.datetime.now()
        if now.hour < 4:
            print(f"処理対象: {year}-W{week_number:02d} ({year}-{month}-{day}) ※午前4時前のため前日として処理")
        else:
            print(f"処理対象: {year}-W{week_number:02d} ({year}-{month}-{day})")
    
    # 論文ファイルを検索
    paper_files = find_paper_files(year, week_number)
    print(f"見つかった論文ファイル数: {len(paper_files)}")
    
    if not paper_files:
        print("処理できる論文がありません。")
        return
    
    # 論文を対話的に選択
    selected_papers = select_papers_interactive(paper_files)
    
    if not selected_papers:
        print("論文が選択されませんでした。処理を終了します。")
        return
    
    print(f"\n処理する論文数: {len(selected_papers)}")
    for file in selected_papers:
        print(f"  - {os.path.basename(file)}")
    
    # Quartz リポジトリを事前にデフォルトブランチへ切替（detached HEAD での消失を防ぐ）
    try:
        cwd_backup = os.getcwd()
        os.chdir("quartz")
        ensure_on_branch(get_default_branch())
    finally:
        os.chdir(cwd_backup)

    # サマリーMarkdownを作成
    summary_content = create_summary_markdown(selected_papers, year, week_number, month, day)
    
    # Quartzディレクトリに出力
    output_file = create_quartz_output(year, week_number, month, day, summary_content)
    
    if output_file:
        # Git操作を実行
        success = git_commit_and_push(output_file, year, week_number, month, day)
        
        if success:
            print("すべての処理が正常に完了しました。")
        else:
            print("Git操作でエラーが発生しましたが、ファイルは作成されました。")
    else:
        print("ファイル作成に失敗したため、処理を終了します。")

if __name__ == "__main__":
    main() 