# Project 12 repo setup

Private repo `zenshinji/Project-12`, same pattern as Project 11: SSH remote, signed commits, noreply email, branch `main`.

Run these on taizan, the host that holds the GPG signing key. Do them in this order.

## 1. Create the empty repo on GitHub

- Open https://github.com/new while signed in as `zenshinji`.
- Owner: `zenshinji`. Repository name: `Project-12`. Visibility: **Private**.
- Leave "Add a README", "Add .gitignore" and "Choose a license" all unchecked.
- Click Create repository.

## 2. Initialize the local repo

The folder already holds `.gitignore`. In iTerm2:

```
export GPG_TTY=$(tty)
cd ~/plrjorg/Notes/"FA26.CPSC.5020.41599 Computing Systems"/"Project 12"
git init -b main
git config user.email "60642+zenshinji@users.noreply.github.com"
git config user.signingkey C69D575BDBAC1908
git remote add origin git@github.com:zenshinji/Project-12.git
```

## 3. First commit and push

```
git add .gitignore "Project 12 log.md" "Project 12 repo setup.md" "Stage 1 notes.md" "Stage 2 notes.md" "Stage 3 notes.md" "Stage 4 notes.md" "Stage 5 notes.md" "Stage 6 notes.md" "Stage 7 notes.md" JackCompiler.py JackTokenizer.py CompilationEngine.py SymbolTable.py VMWriter.py Array.jack Keyboard.jack Math.jack Memory.jack Output.jack Screen.jack String.jack Sys.jack "Stage 0 backup (Project 11 compiler)" tests tools
git status
git commit -S -m "Project 12: skeleton, Project 11 compiler, supplied tests, test tools, stage notes"
git push -u origin main
```

`git status` should list only those paths and no `.DS_Store`. The handout `Project 12.pdf` and the results `.docx` are left out of this first commit on purpose. The `git add -A` in step 4 picks them up later; add them to `.gitignore` first if you would rather keep them out of the repo.

`tests/` holds the supplied Nand2Tetris test programs (copyright Nisan and Schocken, MIT license per nand2tetris.org). The eight OS `.jack` files start as the supplied skeletons. The repo is private; if you ever make it public, remove `tests/` and the skeletons' comments' provenance first.

## 4. Commit after every build stage

```
cd ~/plrjorg/Notes/"FA26.CPSC.5020.41599 Computing Systems"/"Project 12"
git add -A
git commit -S -m "Stage N: what changed"
git push
```

## Troubleshooting

- `gpg failed to sign the data` with "Inappropriate ioctl for device": run `export GPG_TTY=$(tty)` in that terminal, then commit again.
- `No secret key`: confirm `git config user.signingkey` prints `C69D575BDBAC1908`.
- A push rejected over the author email: confirm `git config user.email` prints the noreply address above.
