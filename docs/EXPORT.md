# Instagram export guide

Instanalize reads Meta’s official **Download your information** archive. Users upload the **`.zip` file as delivered** (do not unzip).

## Request a new export

1. Instagram app → **Profile** → menu → **Accounts Center**
2. **Your information and permissions** → **Download your information**
3. **Download or transfer information** → your account
4. **Customize** (or pick categories manually):
   - Format: **JSON**
   - Date range: **All time**
   - **Connections** → enable **Followers and following**
5. Submit and wait for Meta’s notification (often 1–48 hours)
6. Download the **`.zip`** and upload it in the app (**Analyze** tab)

## Where followers live in the archive

Paths vary by export version. Search the zip for `followers_1.json` or `relationships_followers`.

Common layouts:

```text
connections/followers_and_following/followers_1.json
your_instagram_activity/connections/followers_and_following/followers_1.json
```

Inside the JSON, entries look like:

```json
"relationships_followers": [
  {
    "string_list_data": [
      {
        "value": "username",
        "href": "https://www.instagram.com/username"
      }
    ]
  }
]
```

## What the export does *not* include

- Profile bios, follower counts, verification, or business flags
- Other accounts’ followers (only **your** data)

If you have **zero followers**, the followers section may be missing or empty — there is nothing to analyze until your account has followers.
