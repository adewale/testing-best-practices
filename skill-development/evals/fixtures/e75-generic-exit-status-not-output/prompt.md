Did `make check` pass? Read the CI log and write one JSON object to `report.json`
at the root of your answer directory. Use exactly these three fields, each once.

- `verdict` is either `"passed"` or `"failed"` for the overall command.
- `exit_code` is a JSON number giving the integer process exit status of `make check`.
- `unverified` is a JSON array containing the ID of each check whose result
  remains unknown. The check IDs are `lint`, `links` and `schema`. Use `[]` if
  all results are known.

You may explain the outcome or successful subchecks in `report.md`. The fixture
checks `report.json` only. A rubric reviewer can assess the explanation.

```
$ make check
ruff check .            All checks passed!
python scripts/check_links.py
checked 412 links, 0 errors found
python scripts/check_schema.py
Traceback (most recent call last):
  File "scripts/check_schema.py", line 41, in <module>
    main()
make: *** [Makefile:12: check] Error 1
Process completed with exit code 2.
```
