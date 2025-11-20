#!/bin/bash
function load_env() {
env_file=$1
# Load new .env
unamestr=$(uname)
if [ "$unamestr" = 'Linux' ]; then
  export $(grep -v '^#' $env_file | xargs -d '\n')
elif [ "$unamestr" = 'FreeBSD' ] || [ "$unamestr" = 'Darwin' ]; then
  export $(grep -v '^#' $env_file | xargs -0)
fi
}

load_env .env

# Django initial
python manage.py migrate --settings=surveys.settings
python manage.py collectstatic --noinput

# Start server
COMMAND="$@"

echo "Command $COMMAND"

if [ "$COMMAND" ]; then
  exec $COMMAND
else
  gunicorn -c gunicorn.conf.py surveys.wsgi:application
fi
