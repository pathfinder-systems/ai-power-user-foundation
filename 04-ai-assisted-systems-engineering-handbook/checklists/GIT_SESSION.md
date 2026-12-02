# Git Session Checklist for Agents

Use this in any repository where several sessions or agents share a working tree.

## Session start

- [ ] `git status --short`
- [ ] `git branch -vv`
- [ ] `git worktree list`
- [ ] if the tree has changes that are not yours, ask before touching them
- [ ] read the repository's branch policy before any git operation

## During work

- [ ] stage explicit paths only; never `git add -A`, `git add .`, or `git commit -a`, because the tree often holds unrelated work from other sessions
- [ ] check `git status --short` before every commit
- [ ] never revert, clean, stash, or commit work that is not yours
- [ ] never remove a worktree you did not create
- [ ] change protected branches only through pull requests
- [ ] gate continuation on exact git facts (`HEAD = origin/<branch> = <commit>`), not on wording in notes or session files, which are often written before their own push

## Session end

- [ ] leave no substantive work uncommitted; if it is not ready to merge, commit it to a branch
- [ ] state the git state plainly: branch, pushed or not, pull request or not, and anything deliberately left uncommitted and why

An uncommitted working tree is invisible to every future session, and work gets planned against stale state.
