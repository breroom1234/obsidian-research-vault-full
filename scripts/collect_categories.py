import os
import re

# --- 設定箇所 ---
# スクリプトが GNN_papers_github/scripts/ にあると仮定
OBSIDIAN_VAULT_BASE_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
REPO_ROOT_PATH = os.path.join(OBSIDIAN_VAULT_BASE_PATH, "graph-based-deep-learning-literature")
# --- 設定箇所ここまで ---

GITHUB_REPO_BASE_URL_ESCAPED = re.escape("https://github.com/naganandy/graph-based-deep-learning-literature/blob/master/")

CONFERENCE_DETAILS_REGEX = re.compile(
    r"^#\s*\[(?P<conf_display_name_full>[^\]]+?)\]\("
    r"(?P<link_github>" + GITHUB_REPO_BASE_URL_ESCAPED +
    r"(?P<intermediate_readme_path>"
    r"conference-publications/folders/years/"
    r"(?P<year_from_path>\d{4})/"
    r"publications_(?P<conf_key_from_path>[a-zA-Z0-9]+?)\d{2,4}/README\.md"
    r"))\)"
)

def read_file_content(file_path):
    """ファイルの内容を読み込む (エラー時はNoneを返す)"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except UnicodeDecodeError:
        try:
            with open(file_path, 'r', encoding='latin-1') as f:
                return f.read()
        except Exception:
            return None # エラー時はNone
    except Exception:
        return None # エラー時はNone

def get_conference_readme_paths(main_conf_readme_path):
    """メインの会議READMEから各会議・年ごとの中間READMEへのパスを抽出"""
    content = read_file_content(main_conf_readme_path)
    if not content:
        return []
    readme_paths = []
    for line in content.splitlines():
        match = CONFERENCE_DETAILS_REGEX.match(line)
        if match:
            readme_paths.append(match.groupdict()['intermediate_readme_path'])
    return readme_paths

def collect_all_categories():
    """リポジトリ内のすべての中間READMEからカテゴリ名を収集する"""
    if not os.path.exists(REPO_ROOT_PATH):
        print(f"[エラー] クローンされたリポジトリが見つかりません: {REPO_ROOT_PATH}")
        return []

    print("カテゴリ収集を開始します...")
    main_conf_readme_file = os.path.join(REPO_ROOT_PATH, "conference-publications", "README.md")
    
    intermediate_readme_repo_paths = get_conference_readme_paths(main_conf_readme_file)
    if not intermediate_readme_repo_paths:
        print("[情報] conference-publications/README.md から処理対象の会議の中間READMEが見つかりませんでした。")
        return []

    all_raw_categories = set()
    processed_files_count = 0

    for repo_readme_path in intermediate_readme_repo_paths:
        local_readme_path = os.path.join(REPO_ROOT_PATH, repo_readme_path)
        # print(f"処理中: {local_readme_path}") # デバッグ用
        content = read_file_content(local_readme_path)
        if not content:
            print(f"[警告] ファイル読み込み失敗または空: {local_readme_path}")
            continue
        
        processed_files_count +=1
        for line in content.splitlines():
            # カテゴリは "# Category Name" または "## Category Name" の形式と仮定
            category_match = re.match(r"^#+\s+(.+)", line)
            if category_match:
                raw_category_name = category_match.group(1).strip()
                # "Publications in ..." や Markdownリンク自体はカテゴリ名としない
                if not (raw_category_name.lower().startswith("publications in") or \
                        raw_category_name.lower().startswith("http") or \
                        re.match(r"^\[.*\]\(.*\)$", raw_category_name) or \
                        raw_category_name.lower() == "contents" or \
                        raw_category_name.lower() == "overview") :
                    all_raw_categories.add(raw_category_name)
        
        if processed_files_count % 20 == 0:
            print(f"... {processed_files_count} 個の中間READMEファイルを処理 ...")

    print(f"\nカテゴリ収集完了。{len(all_raw_categories)} 個のユニークなカテゴリ候補が見つかりました。")
    return sorted(list(all_raw_categories))

if __name__ == "__main__":
    collected_categories = collect_all_categories()
    if collected_categories:
        print("\n--- 未加工のカテゴリ一覧 ---")
        for category in collected_categories:
            print(category)
        print("--- ここまで ---")
        
        # 結果をファイルにも保存 (任意)
        output_file_path = os.path.join(os.path.dirname(__file__), "all_collected_categories.txt")
        try:
            with open(output_file_path, 'w', encoding='utf-8') as f:
                for category in collected_categories:
                    f.write(category + "\n")
            print(f"\nカテゴリ一覧を {output_file_path} に保存しました。")
        except Exception as e:
            print(f"[エラー] カテゴリ一覧のファイル保存中にエラー: {e}") 