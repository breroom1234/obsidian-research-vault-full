<%*
/**
 * 研究プロジェクトノート用: 本日の作業ブロックをボタン直下に追記する。
 * 見出しは ### YYYY/MM/DD（年またぎでも一意）。前日は暦の前日で、見出しを暦日で照合する。
 * レガシー ### MM/DD も読み取り可能（参照日は「今日」で年を補完）。
 * Buttons の append はボタン直後に挿入するため、新しい日ほど上に来る（新→旧の順）。
 * Buttons 経由では tp.config.target_file が「貼り付け先ノート」、tp.file はテンプレ側になることがある。
 * Buttons 経由の Templater では tp.app が無いことがあるので window.app にフォールバックする。
 */
function getApp() {
  if (typeof tp !== "undefined" && tp.app) return tp.app;
  if (typeof window !== "undefined" && window.app) return window.app;
  return null;
}

function showNotice(msg) {
  try {
    const { Notice } = require("obsidian");
    new Notice(msg);
  } catch (e) {
    console.warn("[Research_Project_Today_Block]", msg);
  }
}

/**
 * Buttons の append で tR が空だと "".split("\\n") が [""] になり、空行が1行入る。
 * ボタン実行直後にスナップショットと一致するよう、余分な空行1行だけ取り除く。
 */
function scheduleRevertEmptyInsert(appRef, noteFile, snapshot) {
  const run = async () => {
    try {
      const cur = await appRef.vault.read(noteFile);
      const a = cur.split("\n");
      const snapLines = snapshot.split("\n");
      if (a.length !== snapLines.length + 1) return;
      for (let i = 0; i < a.length; i++) {
        if (a[i] !== "") continue;
        const trial = [...a.slice(0, i), ...a.slice(i + 1)].join("\n");
        if (trial === snapshot) {
          await appRef.vault.modify(noteFile, snapshot);
          return;
        }
      }
    } catch (e) {
      console.error("[Research_Project_Today_Block] scheduleRevertEmptyInsert", e);
    }
  };
  if (typeof globalThis !== "undefined" && globalThis.setTimeout) {
    globalThis.setTimeout(run, 0);
  } else {
    run();
  }
}

function pad2(n) {
  return String(n).padStart(2, "0");
}

function startOfDayLocal(d) {
  return new Date(d.getFullYear(), d.getMonth(), d.getDate());
}

/**
 * MM/DD だけの見出しを、ref より過去側に倒しうる日付に直す（年末年始など）。
 * @param {Date} ref 通常は「今日」
 */
function dateFromMonthDay(mm, dd, ref) {
  const y = ref.getFullYear();
  let candidate = new Date(y, mm - 1, dd);
  const refSod = startOfDayLocal(ref);
  if (candidate > refSod) candidate = new Date(y - 1, mm - 1, dd);
  return startOfDayLocal(candidate);
}

/**
 * @param {string} line
 * @param {Date} legacyRef レガシー MM/DD の年補完に使う
 * @returns {Date | null}
 */
function parseDailyHeading(line, legacyRef) {
  if (!line || typeof line !== "string") return null;
  const t = line.trim();
  if (!t.startsWith("### ")) return null;
  const rest = t.slice(4).trim();
  const iso = rest.match(/^(\d{4})[\/\-](\d{1,2})[\/\-](\d{1,2})\s*$/);
  if (iso) {
    return startOfDayLocal(new Date(+iso[1], +iso[2] - 1, +iso[3]));
  }
  const md = rest.match(/^(\d{1,2})\/(\d{1,2})\s*$/);
  if (md) {
    return dateFromMonthDay(+md[1], +md[2], legacyRef);
  }
  return null;
}

/** @param {string} body */
function uncheckedTasks(body) {
  if (!body || !body.trim()) return [];
  const out = [];
  for (const line of body.split("\n")) {
    const m = line.match(/^(\s*)[-*]\s+\[(.*?)\]\s*(.*)$/);
    if (!m) continue;
    const mark = (m[2] || "").trim().toLowerCase();
    if (mark === "x" || mark === "-") continue;
    const text = (m[3] || "").trim();
    out.push(text ? `- [ ] ${text}` : `- [ ]`);
  }
  return out;
}

const appRef = getApp();
const noteFile = tp.config?.target_file ?? tp.file;

tR = "";
if (!appRef || !appRef.vault) {
  showNotice("app / vault を取得できません（Buttons 経由でも window.app を確認してください）。");
} else if (!noteFile) {
  showNotice("対象ノートが取得できません（target_file / tp.file）。");
} else {
const text = await appRef.vault.read(noteFile);
const lines = text.split("\n");

const now = new Date();
const todaySod = startOfDayLocal(now);

let duplicate = false;
for (const line of lines) {
  const d = parseDailyHeading(line, now);
  if (d && d.getTime() === todaySod.getTime()) {
    duplicate = true;
    break;
  }
}

const yest = new Date(now);
yest.setDate(yest.getDate() - 1);
const yestSod = startOfDayLocal(yest);

let yesterdayBody = null;
for (let i = 0; i < lines.length; i++) {
  const d = parseDailyHeading(lines[i], now);
  if (d && d.getTime() === yestSod.getTime()) {
    const chunk = [];
    for (let j = i + 1; j < lines.length; j++) {
      if (/^###\s/.test(lines[j])) break;
      chunk.push(lines[j]);
    }
    yesterdayBody = chunk.join("\n");
    break;
  }
}

tR = "";
if (duplicate) {
  showNotice("今日の日付の見出し（###）はすでにあります。");
  scheduleRevertEmptyInsert(appRef, noteFile, text);
} else {
  const carried = yesterdayBody ? uncheckedTasks(yesterdayBody) : [];
  const todoBlock = carried.length > 0 ? carried.join("\n") : "- [ ]";
  const y = now.getFullYear();
  const heading = `### ${y}/${pad2(now.getMonth() + 1)}/${pad2(now.getDate())}`;
  tR = `${heading}\n\n${todoBlock}\n`;
}
}
%>
