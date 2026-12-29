# Completion (compinit, terraform, gcloud)

fpath=(~/.zsh/completion $fpath)

autoload -Uz compinit
# Regenerate the dump only when it is missing or older than 24h.
# Glob qualifiers are not expanded inside [[ ]], so expand into an array first.
# compinit reuses an existing dump unless the number of completion files changed,
# so remove a stale dump to force regeneration.
() {
  setopt local_options extended_glob
  local dump=${ZDOTDIR:-$HOME}/.zcompdump
  local -a stale=($dump(#qN.mh+24))
  if (( $#stale )) || [[ ! -e $dump ]]; then
    rm -f $dump
    compinit
  else
    compinit -C
  fi
}

zstyle ':completion:*' matcher-list 'm:{a-z}={A-Z}'

autoload -U +X bashcompinit && bashcompinit

if command -v terraform &>/dev/null; then
  complete -o nospace -C "$(command -v terraform)" terraform
fi

# gcloud completion: #compdef がなく compinit では登録されないため、明示的に source する
for _gcloud_completion in {$HOME,/opt/homebrew/share}/google-cloud-sdk/completion.zsh.inc; do
  if [[ -r $_gcloud_completion ]]; then
    source $_gcloud_completion
    break
  fi
done
unset _gcloud_completion

# cdr (recent directories)
if [[ -n $(echo ${^fpath}/chpwd_recent_dirs(N)) && -n $(echo ${^fpath}/cdr(N)) ]]; then
  autoload -Uz chpwd_recent_dirs cdr add-zsh-hook
  add-zsh-hook chpwd chpwd_recent_dirs
  zstyle ':completion:*' recent-dirs-insert both
  zstyle ':chpwd:*' recent-dirs-default true
  zstyle ':chpwd:*' recent-dirs-max 1000
  zstyle ':chpwd:*' recent-dirs-file "$HOME/.cache/chpwd-recent-dirs"
fi
