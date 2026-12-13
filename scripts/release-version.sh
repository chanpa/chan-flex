# Shared by publication, polling and manual rollout.
number='(0|[1-9][0-9]*)'
stable="^v$number[.]$number[.]$number$"

# Manual and automatic deployments may observe a release concurrently.
remember() (
    [[ $1 =~ $stable ]]
    mkdir -p .release-images
    exec 7>.release-images/.lock
    flock 7
    file=.release-images/$1
    if [[ -e $file ]]; then
        if [[ $(cat "$file") != "$2" ]]; then
            echo "tag=$1 image=$2 outcome=changed" >&2
            exit 1
        fi
        exit 0
    fi
    echo "$2" > "$file.next"
    mv "$file.next" "$file"
)
