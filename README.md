# x-list-members

CLI tool to fetch **all** members from an X (Twitter) List, with automatic pagination and rate-limit handling.

## Quick start

```bash
# 1. Set your Bearer Token
export X_BEARER_TOKEN="your_token_here"

# 2. Fetch members by list ID or URL
x-list-members 1146654567674912769 -n my_list

# Or with a full URL
x-list-members https://x.com/i/lists/1146654567674912769 -n my_list
```

## Output

All files are prefixed with `{name}_`:

| File | Format | Content |
|------|--------|---------|
| `my_list_usernames.txt` | `@user` per line | Plain usernames |
| `my_list_users.json` | JSON array | Full user objects |
| `my_list_summary.csv` | UTF-8 CSV | Key metrics table |
| `my_list_metadata.json` | JSON object | Fetch metadata |

## Installation

```bash
pip install git+https://github.com/epheiamoe/x-list-members.git
```

## Usage

```
x-list-members <list_id_or_url> [options]

positional arguments:
  list_id_or_url         X List numeric ID or full URL

options:
  -t, --bearer-token     Bearer Token (default: $X_BEARER_TOKEN)
  -o, --output-dir       Output directory (default: .)
  -n, --name             Output filename prefix (default: list_<id>)
  -f, --fields           user.fields to request
  -m, --max-results      Results per page, 1-100 (default: 100)
  --delay                Seconds between pagination requests (default: 0.5)
  --no-txt / --no-json / --no-csv    Skip specific output formats
  -q, --quiet            Suppress progress output
  --version              Show version
```

### Examples

```bash
# Fetch with custom fields and output directory
x-list-members 12345 -f "public_metrics,description,verified,location" -o ./data

# Only JSON output, 50 per page, 1s delay
x-list-members 12345 --no-txt --no-csv -m 50 --delay 1

# Quiet mode for scripting
x-list-members 12345 -q
```

## API Reference

- **Endpoint:** `GET /2/lists/:id/members`
- **Rate limit:** 900 requests / 15 min (per app or per user)
- **Pagination:** Cursor-based, up to 100 per page
- **Auth:** Bearer Token (OAuth 2.0 App-only)

Full docs: [docs.x.com](https://docs.x.com/x-api/lists/get-list-members)

## License

MIT
