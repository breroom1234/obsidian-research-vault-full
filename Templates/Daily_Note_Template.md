<%*
// このファイルが拡張子なしで作成されるのを防ぐためのコード
(async () => {
  // このファイルのパスを取得
  const currentFile = tp.file.find_tfile(tp.file.path(true));
  if (currentFile && !currentFile.path.toLowerCase().endsWith('.md')) {
    // 拡張子がない場合は拡張子を追加
    const newPath = currentFile.path + '.md';
    console.log(`[Auto-Fix] Detected extensionless file: ${currentFile.path}, renaming to ${newPath}`);
    try {
      await tp.app.vault.rename(currentFile, newPath);
      console.log(`[Auto-Fix] Successfully renamed file to: ${newPath}`);
    } catch (e) {
      console.error(`[Auto-Fix] Error renaming file: ${e}`);
    }
  }
  
  // 現在の日付部分を取得
  const currentDateStr = tp.date.now('YYYY-MM-DD');
  
  // 可能性のある拡張子なしファイルパスを構築
  const problematicPaths = [
    `Daily_Notes/${tp.date.now('YYYY')}/${currentDateStr}`,
    `Daily_Notes/${tp.date.now('gggg')}/${currentDateStr}`,
    `Daily_Notes/${tp.date.now('YYYY')}/${tp.date.now('YYYY-MM')}/${currentDateStr}`,
    `Daily_Notes/${tp.date.now('gggg')}/${tp.date.now('gggg')}-W${tp.date.now('ww')}/${currentDateStr}`
  ];
  
  // 問題のファイルをチェックして削除
  for (const path of problematicPaths) {
    const fileCheck = tp.app.vault.getAbstractFileByPath(path);
    if (fileCheck instanceof tp.obsidian.TFile) {
      console.log(`[Auto-Fix] Found problematic extensionless file: ${path}`);
      try {
        // 該当ファイルに対応する.mdファイルが存在するか確認
        const mdPath = path + '.md';
        const mdFileCheck = tp.app.vault.getAbstractFileByPath(mdPath);
        
        if (mdFileCheck instanceof tp.obsidian.TFile) {
          // 対応する.mdファイルが存在する場合、拡張子なしファイルを削除
          await tp.app.vault.delete(fileCheck);
          console.log(`[Auto-Fix] Deleted extensionless file: ${path}`);
        } else {
          // 対応する.mdファイルが存在しない場合、拡張子を追加
          await tp.app.vault.rename(fileCheck, mdPath);
          console.log(`[Auto-Fix] Renamed extensionless file to: ${mdPath}`);
        }
      } catch (e) {
        console.error(`[Auto-Fix] Error processing extensionless file ${path}: ${e}`);
      }
    }
  }
})();
%>---
date: "<% tp.date.now('YYYY-MM-DD') %>"
week_id: "<% tp.date.now('gggg') %>-W<% tp.date.now('ww') %>"
month_id: "<% tp.date.now('YYYY-MM') %>"
tags: [daily, journal]
year_for_month_link: "<% tp.date.now('YYYY') %>"
iso_year_for_week_link: "<% tp.date.now('gggg') %>"
---

# 🗓️ <% tp.date.now('YYYY-MM-DD') %> (<% tp.date.now('dddd') %>)

<< [[Daily_Notes/<% tp.date.yesterday('gggg') %>/<% tp.date.yesterday('gggg') %>-W<% tp.date.yesterday('ww') %>/<% tp.date.yesterday('YYYY-MM-DD') %>|前日: <% tp.date.yesterday('YYYY-MM-DD') %>]] | [[Daily_Notes/<% tp.date.tomorrow('gggg') %>/<% tp.date.tomorrow('gggg') %>-W<% tp.date.tomorrow('ww') %>/<% tp.date.tomorrow('YYYY-MM-DD') %>|翌日: <% tp.date.tomorrow('YYYY-MM-DD') %>]] >>
-> [[Daily_Notes/<% tp.date.now('gggg') %>/<% tp.date.now('gggg') %>-W<% tp.date.now('ww') %>/<% tp.date.now('gggg') %>-W<% tp.date.now('ww') %>_WeeklyReview.md|週次: <% tp.date.now('gggg') %>-W<% tp.date.now('ww') %>]]
-> [[Daily_Notes/<% tp.date.now('YYYY') %>/<% tp.date.now('YYYY-MM') %>_MonthlyReview.md|月次: <% tp.date.now('YYYY-MM') %>]]

---
![[Daily_Notes/<% tp.date.now('YYYY') %>/<% tp.date.now('YYYY-MM') %>_MonthlyReview.md#🎯 今月の主要目標]]

![[Daily_Notes/<% tp.date.now('gggg') %>/<% tp.date.now('gggg') %>-W<% tp.date.now('ww') %>/<% tp.date.now('gggg') %>-W<% tp.date.now('ww') %>_WeeklyReview.md#🔍 週間フォーカスエリア]]

---

## ✅ 今日のTODO
> [!TODO] 
> - [ ] 本日の daily paper の読了
> - [ ] 

--- 
## ⏳ 前日からの繰り越しタスク
<%*
const yesterdayDate = tp.date.yesterday("YYYY-MM-DD");
const prevDayIsoYear = tp.date.yesterday("gggg");
const prevDayIsoWeekCombined = tp.date.yesterday("gggg") + "-W" + tp.date.yesterday("ww");

// 前日のデイリーノートのパスを構築 (Startup_Periodic_Notes_Creator.md のパス構造に合わせる)
const previousDayNotePath = `Daily_Notes/${prevDayIsoYear}/${prevDayIsoWeekCombined}/${yesterdayDate}.md`;
const previousDayFile = tp.app.vault.getAbstractFileByPath(previousDayNotePath);

if (previousDayFile && previousDayFile instanceof tp.obsidian.TFile) {
  const content = await tp.app.vault.read(previousDayFile);
  const lines = content.split('\n');
  
  let inTodoSection = false;
  const todoSectionLines = [];

  for (const line of lines) {
    if (line.includes('## ✅ 今日のTODO')) {
      inTodoSection = true;
      continue; 
    }

    // 「今日のTODO」セクションの終わりを検出
    if (inTodoSection && (line.trim() === '---' || line.trim().startsWith('## '))) {
      inTodoSection = false;
      break;
    }

    if (inTodoSection) {
      todoSectionLines.push(line);
    }
  }

  const incompleteTasks = todoSectionLines.filter(line => 
    // 引用記号 '>' の直後に任意の空白やタブを挟んだ未完了タスク (- [ ]) を検出
    /^\s*>\s*[-*]\s*\[\s\]\s/.test(line)
  );

  if (incompleteTasks.length > 0) {
    // 余分な '>' を除去した上で、先頭に1つだけ '>' を付けて出力（サブタスクのインデントは維持）
    tR += '> [!TODO]\n';
    tR += incompleteTasks
      .map(line => {
        const normalized = line.replace(/^\s*>\s?/, ''); // 先頭の '>' を1つだけ除去
        return '> ' + normalized; // 常に '>' を1つだけ付与
      })
      .join('\n');
  } else {
    tR += "- 前日の未完了タスクはありませんでした。";
  }
} else {
  tR += "- 前日のノートが見つかりませんでした。";
}
%>

---

## 🚀 明日やること・申し送り事項
- 

## 😊 感謝していること
- 
