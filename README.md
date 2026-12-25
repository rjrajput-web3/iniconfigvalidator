# iniconfigvalidator

Validate an INI config file without printing its values. It reports
section and key counts, duplicate sections, duplicate keys, empty
values, and malformed lines by line number only. Values never appear
in the output, so it is safe to run on a config file that holds
secrets and paste the result into a bug report or CI log.

Stdlib-only Python 3. No dependencies.

## Usage

```bash
python3 iniconfigvalidator.py sample.ini
cat app.ini | python3 iniconfigvalidator.py -
```

## Example

Input (`sample.ini`):

```ini
; sample config, values here are made up
[app]
name = demo
debug = false
notes =

[server]
host = localhost
port = 8080
```

Output:

```text
sections: 2
  [app]
  [server]
keys: 5
empty values: 1
result: clean
```

A file with a repeated section, a repeated key, and a line that is
neither a section nor a key gives:

```text
sections: 1
  [a]
keys: 3
empty values: 1
duplicate section: [a]
duplicate key: a.x
malformed line: 6
result: 3 problem(s) found
```

## Exit codes

- `0` clean
- `1` problems found (duplicates or malformed lines)
- `2` input could not be read

## Notes

- Both `key = value` and `key: value` separators are accepted.
- `;` and `#` comment lines and blank lines are ignored.
- A key before any section header counts as a malformed line.
- Empty values are counted but are not treated as a problem.
