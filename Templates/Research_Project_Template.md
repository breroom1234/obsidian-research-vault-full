---
tags:
  - research-project
github_url: ""
chatgpt_url: ""
project_path: ""
project_root: ""
state_file: ""
next_file: ""
thesis_axis: ""
status: "active"
---

```button
name Cursor で開く
type command
action Shell commands: Execute: Open Cursor for project_path
```

```button
name 本日の作業を始める
type append template
action Research_Project_Today_Block
templater true
```

```button
name Cursor で開始方針を出す
type command
action Shell commands: Execute: Open Cursor for project_path with research-day-start
```

```button
name Cursor で今日の作業を分解する
type command
action Shell commands: Execute: Open Cursor for project_path with research-task-breakdown
```

## Cursor で使うもの

- 開始方針: `research-day-start`
- 作業分解: `research-task-breakdown`
