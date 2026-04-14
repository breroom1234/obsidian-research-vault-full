import argparse
import json
import logging
import sys
from datetime import datetime
from pathlib import Path

from flask import Flask, jsonify, request

# Add scripts directory to sys.path so we can import process_papers utilities
SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
  sys.path.insert(0, str(SCRIPT_DIR))

try:
  from process_papers import sanitize_filename  # type: ignore
except Exception as exc:
  raise ImportError("process_papers.py から sanitize_filename をインポートできませんでした。") from exc

VAULT_ROOT = SCRIPT_DIR.parent
PAPERS_ROOT = VAULT_ROOT / "Papers"
TEMPLATE_PATH = VAULT_ROOT / "Templates" / "Paper_Template.md"
LOG_PATH = SCRIPT_DIR / "chrome_extension_server.log"

logger = logging.getLogger("obsidian_note_server")
logger.setLevel(logging.INFO)
if not logger.handlers:
  formatter = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")
  stream_handler = logging.StreamHandler()
  stream_handler.setFormatter(formatter)
  file_handler = logging.FileHandler(LOG_PATH, encoding="utf-8")
  file_handler.setFormatter(formatter)
  logger.addHandler(stream_handler)
  logger.addHandler(file_handler)

app = Flask(__name__)


class NoteCreationError(Exception):
  """ノート作成時の想定内エラー"""


def load_template() -> str:
  if not TEMPLATE_PATH.exists():
    raise NoteCreationError(f"テンプレートファイルが見つかりません: {TEMPLATE_PATH}")
  return TEMPLATE_PATH.read_text(encoding="utf-8")


def escape_quotes(value: str) -> str:
  return value.replace('"', '\\"')


def build_note_content(template: str, metadata: dict, notes: str) -> str:
  replacements = {
    "{{title}}": escape_quotes(metadata.get("title", "")),
    "{{conference}}": metadata.get("conference", ""),
    "{{year}}": metadata.get("year", ""),
    "{{category}}": metadata.get("category", "その他"),
    "{{auto_generated_tags}}": metadata.get("auto_generated_tags", ""),
    "{{authors}}": escape_quotes(metadata.get("authors", "")),
    "{{link_to_repo_readme}}": metadata.get("sourceUrl", ""),
    "{{link_to_pdf}}": metadata.get("pdfUrl", ""),
    "{{link_to_acm}}": metadata.get("acmUrl", ""),
    "{{bibtex}}": metadata.get("bibtex", ""),
    "{{date}}": metadata.get("created_date", ""),
    "{{last_updated}}": metadata.get("last_updated", ""),
  }

  content = template
  for placeholder, value in replacements.items():
    content = content.replace(placeholder, value)

  if notes:
    content = content.replace("## メモ\n\n", f"## メモ\n\n{notes}\n\n", 1)

  return content


def ensure_directory(path: Path) -> None:
  path.mkdir(parents=True, exist_ok=True)


def create_note(payload: dict) -> dict:
  for field in ("title", "year", "conference"):
    if not payload.get(field):
      raise NoteCreationError(f"必須項目 '{field}' が不足しています。")

  title = payload["title"].strip()
  year = str(payload["year"]).strip()
  conference = payload["conference"].strip()
  category = (payload.get("category") or "その他").strip() or "その他"
  pdf_url = (payload.get("pdfUrl") or "").strip()
  source_url = (payload.get("sourceUrl") or "").strip()
  notes = (payload.get("notes") or "").strip()

  try:
    datetime.strptime(year, "%Y")
  except ValueError as exc:
    raise NoteCreationError("年は YYYY 形式で入力してください。") from exc

  sanitized_conf = sanitize_filename(conference)
  sanitized_category = sanitize_filename(category)
  sanitized_title = sanitize_filename(title)

  target_dir = PAPERS_ROOT / year / sanitized_conf / sanitized_category
  ensure_directory(target_dir)
  note_path = target_dir / f"{sanitized_title}.md"

  if note_path.exists():
    logger.info("既存ノートを検出: %s", note_path)
    return {
      "status": "skipped",
      "message": "既に同名のノートが存在するためスキップしました。",
    }

  template = load_template()
  today = datetime.now().strftime("%Y-%m-%d")
  tags = [
    "gnn",
    sanitize_filename(conference, for_tag=True),
    f"year-{year}",
    sanitize_filename(category, for_tag=True),
  ]
  unique_tags = [tag for tag in dict.fromkeys(filter(None, tags))]
  metadata = {
    "title": title,
    "conference": conference,
    "year": year,
    "category": category,
    "auto_generated_tags": ", ".join(unique_tags),
    "authors": payload.get("authors", ""),
    "pdfUrl": pdf_url,
    "sourceUrl": source_url,
    "acmUrl": payload.get("acmUrl", ""),
    "bibtex": payload.get("bibtex", ""),
    "created_date": today,
    "last_updated": today,
  }

  note_content = build_note_content(template, metadata, notes)
  note_path.write_text(note_content, encoding="utf-8")
  logger.info("ノートを作成: %s", note_path)

  return {
    "status": "created",
    "message": "ノートを作成しました。",
    "path": str(note_path),
  }


@app.route("/create-note", methods=["POST"])
def create_note_endpoint():
  try:
    payload = request.get_json(force=True, silent=False)
  except Exception:
    logger.exception("JSON の解析に失敗しました。")
    return jsonify({"status": "error", "message": "不正な JSON です。"}), 400

  if not isinstance(payload, dict):
    return jsonify({"status": "error", "message": "リクエストボディが辞書ではありません。"}), 400

  logger.info("リクエスト受信: %s", json.dumps(payload, ensure_ascii=False))

  try:
    result = create_note(payload)
  except NoteCreationError as err:
    logger.warning("入力エラー: %s", err)
    return jsonify({"status": "error", "message": str(err)}), 400
  except Exception as exc:
    logger.exception("ノート作成中に予期せぬエラーが発生しました。")
    return jsonify({"status": "error", "message": "サーバー内部でエラーが発生しました。"}), 500

  return jsonify(result)


def parse_args() -> argparse.Namespace:
  parser = argparse.ArgumentParser(description="Obsidianノート生成サーバー")
  parser.add_argument("--host", default="127.0.0.1", help="バインドするホスト (デフォルト: 127.0.0.1)")
  parser.add_argument("--port", type=int, default=5005, help="ポート番号 (デフォルト: 5005)")
  parser.add_argument("--debug", action="store_true", help="Flask のデバッグモードを有効化")
  return parser.parse_args()


if __name__ == "__main__":
  args = parse_args()
  logger.info("サーバーを開始します: http://%s:%d", args.host, args.port)
  app.run(host=args.host, port=args.port, debug=args.debug)
