from pathlib import Path


def main():
    """Legacy DB generator is intentionally disabled."""
    vault_root = Path(__file__).resolve().parent.parent
    legacy_hub_dir = vault_root / "GNN_Papers_Hub"

    print("setup_database_pages.py は廃止済みです。")
    print("現在は Papers 配下を直接使う運用のため、GNN_Papers_Hub は再生成しません。")
    if legacy_hub_dir.exists():
        print(f"参考: 旧ハブディレクトリが残っています: {legacy_hub_dir}")
    print("必要なら任意のノートに Dataview を書いて Papers を直接参照してください。")


if __name__ == "__main__":
    main()