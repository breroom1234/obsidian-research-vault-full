---
week_id: "<% tp.date.now('gggg') %>-W<% tp.date.now('ww') %>"
month_id_of_week_start: "<% tp.date.now('YYYY-MM') %>" # Month this week starts in, or primarily belongs to
year_of_week: "<% tp.date.now('gggg') %>" # ISO year this week belongs to
year_for_monthly_link: "<% tp.date.now('YYYY') %>" # Calendar year for linking to the month's review
tags: [weekly, review]
---

# 🗓️ 週次レビュー: <% tp.date.now('gggg') %>-W<% tp.date.now('ww') %>

-> [[Daily_Notes/<% tp.date.now('YYYY') %>/<% tp.date.now('YYYY-MM') %>_MonthlyReview.md|月次レビュー: <% tp.date.now('YYYY-MM') %>]]

---

> [!PIN] **今月の主要目標 (from Monthly Note)**
> ![[Daily_Notes/<% tp.date.now('YYYY') %>/<% tp.date.now('YYYY-MM') %>_MonthlyReview.md#🎯 今月の主要目標]]

---

## 🔍 週間フォーカスエリア
> - [ ]（例: 月次目標Aに関連するタスク群の推進）
> <!-- このセクションは日報から参照されます -->

---

## 📝 この週のデイリーノートとTODO進捗

> [!NOTE] **デイリーノート一覧**
```dataview
LIST file.link
FROM "Daily_Notes"
WHERE file.frontmatter.week_id = this.week_id AND !contains(file.name, "_WeeklyReview")
SORT file.day ASC
```

> [!TASKS] **今週のデイリーTODOから (未完了のみ)**
```dataview
TASK
FROM "Daily_Notes" 
WHERE file.frontmatter.week_id = this.week_id AND !completed
GROUP BY file.link
SORT file.day ASC
```

---

> [!TARGET] **今週のハイライトと達成事項**
> - 

---

> [!QUESTION] **週次目標のレビュー (今週の目標と進捗)**
> - **月次目標・週間フォーカスとの関連:** 
> - 
> - **達成できたこと:**
>   - 
> - **達成できなかったこと/持ち越し:**
>   - 

---

> [!BUG] **直面した課題と解決策**
> - 

---

> [!LIGHTBULB] **学びと気づき**
> - 

---

> [!ARROW_RIGHT] **来週の計画と目標**
> - 

---

## 📝 フリーメモ
- 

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
  
  // 週次IDを取得
  const weekId = tp.date.now('gggg') + '-W' + tp.date.now('ww');
  
  // 可能性のある拡張子なしファイルパスを構築
  const problematicPaths = [
    `Daily_Notes/${tp.date.now('YYYY')}/${weekId}`,
    `Daily_Notes/${tp.date.now('gggg')}/${weekId}`,
    `Daily_Notes/${tp.date.now('YYYY')}/${weekId}_WeeklyReview`,
    `Daily_Notes/${tp.date.now('gggg')}/${weekId}/${weekId}_WeeklyReview`,
    `Daily_Notes/${tp.date.now('gggg')}/${weekId}_WeeklyReview`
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
%>
