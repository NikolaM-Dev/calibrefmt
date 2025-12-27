# List avalible recipes
default:
    just --list

# Test the algorithm
dry_run *ARGS:
    uv run ./calibrefmt.py {{ ARGS }} --dry-run

# Install into `$HOME/.local/bin`
install:
    cp ./calibrefmt.py calibrefmt
    chmod u+x calibrefmt
    mv calibrefmt "$HOME/.local/bin"
