# Obsidian 研究用ボールト（フル設定版）

論文管理、月報、研究プロジェクト管理、Community Plugins の設定をまとめて再現しやすくした公開版です。実際の研究ノート本文や個人メモは含めず、`.obsidian`、`Templates/`、`scripts/`、空の管理ディレクトリだけを公開しています。

このリポジトリでは Community Plugins をほぼそのまま使えるよう、`.obsidian/plugins/` にプラグイン本体を同梱しています。初回起動時は Obsidian 側でコミュニティプラグインの利用を有効化してください。

## 含めているもの

- `.obsidian/`
  - Community Plugins 一式
  - テーマ、スニペット、プラグイン設定
  - `workspace.json` など端末依存ファイルは除外
- `Templates/`
  - 月報、起動時自動処理、研究プロジェクト、進捗報告資料のテンプレート
- `scripts/`
  - 論文ノート生成や補助スクリプト
- `Papers/`, `Daily_Notes/`, `Research_Projects/`
  - 空の運用ディレクトリと README

## 前提

- Obsidian をインストール済みであること
- Git が使えること
- Python 3 が使えること
- `cursor` コマンドを使うなら Cursor CLI が使えること

## 最初のセットアップ

1. このリポジトリを clone して、フォルダごと Obsidian のボールトとして開く。
2. 初回起動時にセーフモードをオフにし、Community Plugins を有効化する。
3. 必要なら同じボールトのルートに文献リポジトリを clone する。

```bash
cd /path/to/このボールトのルート
git clone https://github.com/naganandy/graph-based-deep-learning-literature.git
```

## Git と obsidian-git の注意

このリポジトリをそのまま `git clone` すると、remote `origin` はこの公開リポジトリを向きます。`obsidian-git` の設定ファイルを共有しても、私の GitHub 認証情報が配布されることはありません。ただし、remote 設定に従って pull / push を試みます。

配布直後に事故が起きないよう、公開版では `obsidian-git` を次の安全寄り設定にしています。

- `disablePush: true`
- `autoPullOnBoot: false`
- `autoPullInterval: 0`
- `autoPushInterval: 0`

自分用の vault として継続運用する場合は、次のどちらかを行ってください。

1. 自分の private repository を新しく作って `origin` を差し替える
2. ZIP 展開やコピーで使い、自分で `git init` する

`obsidian-git` を有効に使う前に、remote と push 権限を自分用に設定してください。

## Shell Commands と Cursor 連携

この vault には `obsidian-shellcommands` と `buttons` の設定を含めています。研究プロジェクトノートでは `project_path` を frontmatter に入れると、次のコマンドを使えます。

- `Open Cursor for project_path`
- `Open Cursor for project_path with research-day-start`
- `Open Cursor for project_path with research-task-breakdown`

前提は次の通りです。

- `cursor` CLI が使えること
- `project_path` が実在するローカルパスであること
- 必要に応じて、その先の `.cursor/commands/` に対応ファイルがあること

前提を満たさない場合は、Shell Commands の内容を自分の環境向けに修正してください。

## 起動時の自動処理

`Templater` の `startup_templates` には `Templates/Startup_Periodic_Notes_Creator.md` を設定しています。vault を開くと次を実行します。

- 可能なら `git pull`
- 当月の月報を `Daily_Notes/YYYY/YYYY-MM_MonthlyReview.md` に作成
- 当月の `Research_Projects/進捗報告資料/YYYY/YYYY-MM/README.md` を作成
- 月報に当日分の見出しを追記
- 必要なら週次進捗管理の見直しを Notice で促す

## 主な運用ファイル

- `Research_Projects/Research_Projects_Hub.md`
  - Dataview と Buttons を使ったプロジェクト一覧
- `Templates/Research_Project_Template.md`
  - 新規研究プロジェクトノート用テンプレート
- `Templates/Research_Project_Today_Block.md`
  - 本日の作業ブロックを追加するテンプレート
- `Templates/Monthly_Note_Template.md`
  - 月報テンプレート
- `Templates/Monthly_Report_Package_Template.md`
  - 月次進捗報告資料 README 用テンプレート

## 同梱している Community Plugins

現在の `.obsidian/community-plugins.json` にある主なプラグインは次の通りです。

- `templater-obsidian`
- `dataview`
- `buttons`
- `quickadd`
- `obsidian-git`
- `obsidian-shellcommands`
- `calendar`
- `file-explorer-plus`
- `dbfolder`
- `obsidian-outliner`
- `obsidian-style-settings`
- `obsidian-hider`
- `obsidian-icon-folder`
- `obsidian-collapse-all-plugin`
- `obsidian-auto-link-title`
- `obsidian-book-search-plugin`
- `obsidian-kindle-plugin`

## クレジット

- 論文メタデータの出典: [naganandy/graph-based-deep-learning-literature](https://github.com/naganandy/graph-based-deep-learning-literature)
- 同梱した各 Community Plugin の著作権とライセンスは、それぞれの upstream project に従います
- このリポジトリ内の独自テンプレート・スクリプト・README のライセンスは [LICENSE](LICENSE) に記載しています
