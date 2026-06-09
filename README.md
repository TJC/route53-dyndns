# Dyn DNS for Route53

This script enables dynamic DNS via Route 53. By running this script on a regular cron job,
it will check the current IP and if it doesn't match the domain name's current DNS value then update the
record(s) in Route53.

## Configuration

See `settings.json` for what you'll need to configure.

Remember that the AWS IAM key will need to have permission to update Route53 records.

## Running

The easiest way to run it is via Docker:

```
docker build -t dyndns .
docker run dyndns
```

It can also be run directly, eg:

```
python3 -m venv $PWD
./bin/pip3 install  -r requirements.txt
./bin/python3 ./route53dyndns.py
```

#### Options

An update can be forced, even if the IP addresses are apparently valid, by passing the `--force` flag.
