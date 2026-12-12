# Publish the reviewed local test proposal

The supervising student runs the publish commands after reviewing the candidate. At handoff, the #50 source branch pinned to `8f0866675157b3e8fdce264ba3cd6e65e8e3892f` was still open. Use that branch as the base to show only the three proposal files. If it moves or closes, verify the comparison again before opening a PR.

```sh
cd '/Users/user/Documents/CS5351/Project/PaperTrace-D-answer-panel'
git push -u origin 'codex/d-answer-panel-tests-20261125'
gh pr create --repo 537Lab/PaperTrace --base 'codex/d-malformed-generation-accounting-fix' --head 'codex/d-answer-panel-tests-20261125' --title 'test(D): propose standalone answer panel acceptance' --body-file '/Users/user/Documents/CS5351/Project/个人工作记录/20261125_D_Answer_Panel_OpenCode_Tests/pr-body.en.md'
```

Use the group message only after the PR exists and GitHub displays the expected head `563dcd3bd7cb6c0d34801b03c10689cb585668a4`.
