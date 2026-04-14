# 研究プロジェクトハブ

- [[Research_Projects/進捗報告資料/README|月次進捗報告資料]]

## 進行中

```dataview
TABLE WITHOUT ID
  file.link AS "プロジェクト",
  regexreplace(string(default(chatgpt_url, "")), "^#+", "") AS "ChatGPT URL"
FROM "Research_Projects/進行中"
WHERE file.folder = "Research_Projects/進行中/" + file.name
SORT file.name ASC
```

```button
name 新規の進行中プロジェクトを作成
type note(<%* const name = ((await tp.system.prompt("進行中のプロジェクト名を入力")) || "無題").trim(); tR += `${name}/${name}`; %>, same) template
action Research_Project_Template
folder Research_Projects/進行中
templater true
```

## 共著研究

```dataview
TABLE WITHOUT ID
  file.link AS "プロジェクト",
  regexreplace(string(default(chatgpt_url, "")), "^#+", "") AS "ChatGPT URL"
FROM "Research_Projects/共著研究"
WHERE file.folder = "Research_Projects/共著研究/" + file.name
SORT file.name ASC
```

```button
name 新規の共著研究プロジェクトを作成
type note(<%* const name = ((await tp.system.prompt("共著研究のプロジェクト名を入力")) || "無題").trim(); tR += `${name}/${name}`; %>, same) template
action Research_Project_Template
folder Research_Projects/共著研究
templater true
```

## 中断

```dataview
TABLE WITHOUT ID
  file.link AS "プロジェクト",
  regexreplace(string(default(chatgpt_url, "")), "^#+", "") AS "ChatGPT URL"
FROM "Research_Projects/中断"
WHERE file.folder = "Research_Projects/中断/" + file.name
SORT file.name ASC
```

```button
name 新規の中断プロジェクトを作成
type note(<%* const name = ((await tp.system.prompt("中断中のプロジェクト名を入力")) || "無題").trim(); tR += `${name}/${name}`; %>, same) template
action Research_Project_Template
folder Research_Projects/中断
templater true
```

## 完了

```dataview
TABLE WITHOUT ID
  file.link AS "プロジェクト",
  regexreplace(string(default(chatgpt_url, "")), "^#+", "") AS "ChatGPT URL"
FROM "Research_Projects/完了"
WHERE file.folder = "Research_Projects/完了/" + file.name
SORT file.name ASC
```

```button
name 新規の完了プロジェクトを作成
type note(<%* const name = ((await tp.system.prompt("完了したプロジェクト名を入力")) || "無題").trim(); tR += `${name}/${name}`; %>, same) template
action Research_Project_Template
folder Research_Projects/完了
templater true
```
