# Git マルチアカウント設定 — 手動作業の手順書

最終更新: 2026-12-28

**ゴール:** 会社用と個人用の GitHub / GitLab を、置き場所（`~/dev/<ホスト名>/`）だけで使い分けられる。

**現状:** 設定ファイルの編集は完了。会社用も個人用も、同じ手順で鍵の確認と登録を行う。

| 用途 | ホスト名 | SSH 鍵 | GPG キー ID の記載先 |
|---|---|---|---|
| 会社用 | `github.com` | `~/.ssh/id_ed25519` | `~/.gitconfig-work-local` |
| 個人用 | `github.com.hrs`、`gitlab.com` | `~/.ssh/id_ed25519_hrs` | `~/.gitconfig-personal-local` |

- 上から順に進める。すべての鍵にパスフレーズを設定する
- 秘密鍵（`.pub` が付かないファイル）は、どこにも貼り付けない

---

## Step 1: パスフレーズを確認する

4つの鍵を、それぞれのパスフレーズで開けるか確認する。

### 1-1. 会社用

```zsh
# SSH 鍵
ssh-keygen -y -f ~/.ssh/id_ed25519

# GPG キー（1行目は、記憶されたパスフレーズを消すため）
gpgconf --kill gpg-agent
echo test | gpg --clearsign -u "$(git config --file ~/.gitconfig-work-local user.signingkey)"
```

- [x] SSH 鍵: パスフレーズを聞かれ、入力すると `ssh-ed25519 AAAA...` が表示された
- [x] GPG キー: パスフレーズを聞かれ、入力すると `-----BEGIN PGP SIGNATURE-----` が表示された

### 1-2. 個人用

```zsh
# SSH 鍵
ssh-keygen -y -f ~/.ssh/id_ed25519_hrs

# GPG キー（1行目は、記憶されたパスフレーズを消すため）
gpgconf --kill gpg-agent
echo test | gpg --clearsign -u "$(git config --file ~/.gitconfig-personal-local user.signingkey)"
```

- [x] SSH 鍵: パスフレーズを聞かれ、入力すると `ssh-ed25519 AAAA...` が表示された
- [x] GPG キー: パスフレーズを聞かれ、入力すると `-----BEGIN PGP SIGNATURE-----` が表示された

結果ごとの対応:

- **すべて OK**: Step 3 へ進む
- **パスフレーズが違うと言われる、または聞かれない**: その鍵だけ Step 2 で作り直す
- **GPG の入力画面が出ない**: 新しいターミナルで `echo $GPG_TTY` が `/dev/ttys...` になっているか確認し、もう一度試す

## Step 2: 開けない鍵だけ作り直す

パスフレーズは復元できない。Step 1 で OK だった鍵は、作り直さない。
作成時は**必ずパスフレーズを入力し**、パスワードマネージャーに保存する。

### 2-1. 会社用

SSH 鍵を作り直す場合:

```zsh
mv -i ~/.ssh/id_ed25519 ~/.ssh/id_ed25519.old
mv -i ~/.ssh/id_ed25519.pub ~/.ssh/id_ed25519.pub.old
ssh-keygen -t ed25519 -f ~/.ssh/id_ed25519 -C "github.com"
```

GPG キーを作り直す場合（最後まで続けて実行する）:

```zsh
NAME=$(git config --file ~/.gitconfig user.name)
EMAIL=$(git config --file ~/.gitconfig user.email)
gpg --delete-secret-and-public-key "$(git config --file ~/.gitconfig-work-local user.signingkey)"
gpg --quick-generate-key "$NAME <$EMAIL>" ed25519 sign 1y
KEY=$(gpg --list-secret-keys --with-colons "$EMAIL" | awk -F: '$1=="sec"{print $5; exit}')
echo "$KEY"   # 新しい16桁の ID が表示されることを確認してから次へ
git config --file ~/.gitconfig-work-local user.signingkey "$KEY"
```

- [x] 作り直した鍵で Step 1 の 1-1 をやり直し、OK になった

### 2-2. 個人用

SSH 鍵を作り直す場合:

```zsh
mv -i ~/.ssh/id_ed25519_hrs ~/.ssh/id_ed25519_hrs.old
mv -i ~/.ssh/id_ed25519_hrs.pub ~/.ssh/id_ed25519_hrs.pub.old
ssh-keygen -t ed25519 -f ~/.ssh/id_ed25519_hrs -C "github.com.hrs"
```

GPG キーを作り直す場合（最後まで続けて実行する）:

```zsh
NAME=$(git config --file ~/.gitconfig-personal user.name)
EMAIL=$(git config --file ~/.gitconfig-personal user.email)
gpg --delete-secret-and-public-key "$(git config --file ~/.gitconfig-personal-local user.signingkey)"
gpg --quick-generate-key "$NAME <$EMAIL>" ed25519 sign 1y
KEY=$(gpg --list-secret-keys --with-colons "$EMAIL" | awk -F: '$1=="sec"{print $5; exit}')
echo "$KEY"   # 新しい16桁の ID が表示されることを確認してから次へ
git config --file ~/.gitconfig-personal-local user.signingkey "$KEY"
```

- [ ] 作り直した鍵で Step 1 の 1-2 をやり直し、OK になった

古い公開鍵を GitHub / GitLab や他のサーバーに登録していた場合は、新しい鍵に差し替える。GPG キーを削除すると、そのキーで暗号化したデータは復号できなくなる。

## Step 3: GitHub に公開鍵を登録する

### 3-1. 会社用（`t-hiroshi`）

ブラウザで `t-hiroshi` としてログインしていることを確認してから承認する。

```zsh
gh auth login -h github.com -p ssh --skip-ssh-key -w -s admin:public_key,admin:gpg_key
gh auth status
```

- [x] `t-hiroshi` が `Active account: true` になっている（違う場合は、次に進まない）

```zsh
gh ssh-key add ~/.ssh/id_ed25519.pub -t "MacBook"
gpg --armor --export "$(git config --file ~/.gitconfig-work-local user.signingkey)" | gh gpg-key add -
gh ssh-key list
gh gpg-key list
```

- [x] 両方の一覧に鍵が表示された
- [x] <https://github.com/settings/emails> で、会社用メールが確認済みになっている（未確認だと `Verified` にならない）

### 3-2. 個人用（`pyonkichi499`）

ブラウザで `pyonkichi499` としてログインしていることを確認してから承認する。

```zsh
gh auth login -h github.com -p ssh --skip-ssh-key -w -s admin:public_key,admin:gpg_key
gh auth status
```

- [x] `pyonkichi499` が `Active account: true` になっている（違う場合は、次に進まない）

```zsh
gh ssh-key add ~/.ssh/id_ed25519_hrs.pub -t "MacBook"
gpg --armor --export "$(git config --file ~/.gitconfig-personal-local user.signingkey)" | gh gpg-key add -
gh ssh-key list
gh gpg-key list
```

- [x] 両方の一覧に鍵が表示された
- [ ] <https://github.com/settings/emails> で、個人用メールが確認済みになっている（未確認だと `Verified` にならない）

`t-hiroshi` が会社用アカウントかどうかは未確認。違う場合は、会社用アカウントに読み替える。

最後に、普段使うアカウントに切り替える。

```zsh
gh auth switch -u t-hiroshi
```

## Step 4: 個人用 GitLab に公開鍵を登録する

1. SSH 公開鍵をコピーし、<https://gitlab.com/-/user_settings/ssh_keys> で追加する
   ```zsh
   pbcopy < ~/.ssh/id_ed25519_hrs.pub
   ```
2. GPG 公開鍵をコピーし、<https://gitlab.com/-/user_settings/gpg_keys> で追加する
   ```zsh
   gpg --armor --export "$(git config --file ~/.gitconfig-personal-local user.signingkey)" | pbcopy
   ```

- [x] SSH 鍵と GPG 鍵の両方を登録した

## Step 5: 接続を確認する

```zsh
ssh -T git@github.com
ssh -T git@github.com.hrs
ssh -T git@gitlab.com
```

初回にホスト鍵の確認が出たら、公式のフィンガープリントと一致することを確かめてから `yes` と入力する。

- GitHub: <https://docs.github.com/ja/authentication/keeping-your-account-and-data-secure/githubs-ssh-key-fingerprints>
- GitLab: <https://docs.gitlab.com/user/gitlab_com/#ssh-host-keys-fingerprints>

- [x] `github.com`: 会社用のアカウント名が表示された
- [x] `github.com.hrs`: `pyonkichi499` が表示された
- [x] `gitlab.com`: 個人用のアカウント名が表示された

`Permission denied (publickey)` と表示されたら、そのアカウントに公開鍵が登録されているか確認する（GitHub は Step 3、GitLab は Step 4）。

- [ ] Step 2 で SSH 鍵を作り直した場合: 接続できたあとで、`~/.ssh/` の `.old` ファイルを削除した

## Step 6: dotfiles をコミットして push する

`.claude/settings.json` と `.config/ghostty/config` は今回と無関係の変更なので、含めない。

```zsh
cd ~/dotfiles
git add .gitconfig .gitconfig-personal .ssh/config .zsh/20-aliases.zsh docs/git-multi-account-setup.md
git diff --cached
git commit -m "feat(git): 会社用と個人用の Git 設定を分離する"
git log -1 --show-signature
git push origin develop
```

- [ ] `Good signature` が表示された
- [ ] push が成功した

---

## 日常の使い方

```zsh
ghq get git@github.com:<会社の組織>/<リポジトリ>.git   # 会社用
ghq get git@github.com.hrs:pyonkichi499/<リポジトリ>.git   # 個人用 GitHub
ghq get git@gitlab.com:<ユーザー>/<リポジトリ>.git   # 個人用 GitLab
gcd   # リポジトリを選んで移動
```

個人用 GitHub の URL は、`github.com` を `github.com.hrs` に書き換えてから clone する。

## 他の PC に反映するとき

pull したあと、その PC の GPG キー ID で次の2ファイル（どちらも Git 管理外）を作成する。

- `~/.gitconfig-work-local`: 会社用
- `~/.gitconfig-personal-local`: 個人用

```ini
[user]
	signingkey = <その PC のキー ID>
```

キー ID は `gpg --list-secret-keys --keyid-format=long` で確認できる。以前の `.gitconfig-personal` にあった ID は `A9212E851FDF5049`。

## 元に戻すとき

変更前のファイルは `~/.dotfiles-backup-20261228-215259/` にある。

```zsh
B=~/.dotfiles-backup-20261228-215259
cp "$B/.gitconfig" "$B/.gitconfig-personal" ~/dotfiles/
cp "$B/ssh_config" ~/dotfiles/.ssh/config
cp "$B/20-aliases.zsh" ~/dotfiles/.zsh/20-aliases.zsh
cp "$B/dotfiles_git_config" ~/dotfiles/.git/config
```
