# Aliases

alias ls="ls --color=auto"
alias ll="ls -alFh"
alias grep="grep --color"
alias docker-compose="docker compose"
alias history='history -t "%F %T"'

alias ghc='stack ghc --'
alias ghci='stack ghci --'
alias runghc='stack runghc --'
alias runhaskell='stack runhaskell --'

# ghq 管理下のリポジトリを fzf で選んで移動する
alias gcd='cd $(ghq root)/$(ghq list | fzf)'
