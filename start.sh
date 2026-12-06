#!/bin/bash

script_dir=$(dirname "$0")
cd $script_dir

set -ex

# Check if the requisite things exist.
command -v pngquant >/dev/null
command -v gifsicle >/dev/null
command -v cronolog >/dev/null
ls venv/bin/activate >/dev/null

set +ex

# Activate the venv.
source venv/bin/activate

# Set up the log folder.
log_dir="../logs/console"
mkdir -p $log_dir

# Run the Python script, continuously (so it restarts on logout).
# But we also need to ensure we don't have restart loop (one consequence could
# be API spam).

max_retries=10
num_tries=0

while true; do
	# TODO: Use cronolog.
	time python3 bot.py

	if [[ -f ".shutdown" ]]; then
		echo -e "\n\nExplicitly shutdown."
		num_tries=0
		break
	fi

	if [[ -f ".restart" ]]; then
		echo -e "\n\nExplicitly restarting."
		num_tries=0
		continue
	fi

	if [[ $num_tries == $max_retries ]]; then
		echo -e "Max retries hit! Exiting."
		exit 1
	fi

	num_tries=$(( num_tries + 1 ))
done
