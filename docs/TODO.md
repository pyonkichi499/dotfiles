# 先送りした課題

2026-12-27 に、9 月の引継ぎ書とコミット規約の依頼書から未対応のものを移した。

## 環境・リポジトリの整理

- [ ] git-lfs を入れる。`.gitconfig` の `filter "lfs"` が `required = true` なので、無いと LFS を使うリポジトリの clone や checkout が失敗する（2026-09 の時点で WSL2 に未導入。現状は要確認）

  ```bash
  sudo apt install git-lfs && git lfs install
  ```

- [ ] 古いブランチを整理する（リモートの削除は所有者の承認を得てから。以下は 2026-09 の調査結果なので、削除前に確認し直す）
  - `origin/master`: `develop` に全部含まれている
  - `origin/feature/test/issue#1`: テスト用のコミットが 2 件だけ
  - `main` / `origin/main`: `develop` と共通の祖先がない。削除するか `develop` に揃えるかを決める
- [ ] `.ssh/config` の `id_ed25519_hrs` は WSL2 に無い（2026-09 の時点）。Mac 専用なら分けるかを決める
- [ ] `.customize_environment`（Cloud Shell 用）を今も使っているか確認する

## AI ツールのコミット規約

- [ ] `~/.claude/hooks/block_ai_signature.py` をこのリポジトリで管理し、`dotfilesLink.sh` でリンクする。`.claude/settings.json` から呼んでいるが、ファイルが無い環境では何も表示されずに無効になる
- [ ] git フックでコミット規約を強制するかを決める（2026-09 は見送り。今は `ai/AGENTS.md` の指示とツール側の設定で対応している）

### git フックで強制する場合の設計

- `commit-msg` フックを dotfiles に置き、`~/.gitconfig` の `core.hooksPath` で全リポジトリに適用する
- AI の署名行を削除し、1 行目が Conventional Commits でなければ拒否する。`Merge` / `Revert` / `fixup!` / `squash!` / `amend!` は除外する
- 注意点
  - `core.hooksPath` を全体に設定すると、各リポジトリの `.git/hooks` が使われなくなる。固有のフックを呼び出す中継が必要（場所は `git rev-parse --git-common-dir` 配下の `hooks/`）
  - husky などでリポジトリ側が `core.hooksPath` を設定している場合は、そちらが優先されて共通のフックは動かない
  - `git commit --no-verify` で回避できる
- 確認方法: 一時リポジトリで、不正な形式が拒否されることと、署名の行が消えることを確かめる
