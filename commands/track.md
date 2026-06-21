# /oss-scout track — 进度追踪

## 做什么
记录用户对 Issue 的贡献状态。

## 状态
```
在看 → 已提交 PR → 已合并 / 被拒需修改
```

## 使用
```
/oss-scout track <issue-url> --status in-progress
/oss-scout track <issue-url> --status pr-submitted
/oss-scout track <issue-url> --status merged
```

## 关联命令
`/oss-scout next` — 换一批新 Issue（排除已看过的，根据反馈调整难度）
